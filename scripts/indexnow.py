"""Notify the shared IndexNow service only after a successful first-attempt main deployment.
Only new/changed canonical public HTML listed in sitemap.xml is eligible.
No retries of a POST; status records prevent ambiguous re-submissions.
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
HOST = "xn--vk1by2k4ygtjy88bcjm.kr"
BASE = "https://" + HOST
KEY = "d214807dc4c8fc21617a4fbd708328ba"
KEY_URL = BASE + "/" + KEY + ".txt"
ENDPOINT = "https://api.indexnow.org/indexnow"
# One specific definitively rejected 422 batch from the initial Naver-specific path.
# No ambiguous/pending/accepted batches are retried. Recovery occurs only on the
# first successful deployment after reviewed migration to the official shared endpoint.
REJECTED_COMMIT = "6addabca46272891c3f95ed5447540f2c674a360"
PRE_REJECTION_BASE = "9da4d17dd2c7034c64222890de54d4d06915adb4"
CONTEXT = "indexnow/public-pages-v1"
REPO = "parkjunghwa-97/parkjunghwa-97.github.io"
MAX_BYTES = 10 * 1024 * 1024

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def request(url, *, data=None, headers=None):
    req = Request(url, data=data, headers=headers or {})
    try:
        with build_opener(NoRedirect()).open(req, timeout=15) as r:
            content = r.read(MAX_BYTES + 1)
            if len(content) > MAX_BYTES:
                raise ValueError("response too large")
            return r.status, content, r.headers
    except HTTPError as e:
        return e.code, b"", e.headers

def git(*args, required=True):
    p = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True)
    if p.returncode:
        if required:
            raise ValueError("git failed: " + args[0])
        return None
    return p.stdout

def path_for(url):
    p = urlsplit(url)
    if p.scheme != "https" or p.netloc != HOST or p.query or p.fragment:
        raise ValueError("unexpected public URL")
    if not re.fullmatch(r"/(?:[a-z0-9-]+/)*(?:[a-z0-9-]+\.html)?", p.path):
        raise ValueError("unsafe or unsupported path")
    if set(p.path.split("/")) & {"cms", "admin", "private", "preview", "draft", "test"}:
        raise ValueError("nonpublic path")
    return p.path.lstrip("/") + ("index.html" if p.path.endswith("/") else "")

def inventory(xml):
    if b"<!DOCTYPE" in xml.upper() or b"<!ENTITY" in xml.upper():
        raise ValueError("unexpected XML")
    tree = ET.fromstring(xml)
    urls = [i.text for i in tree.findall("./{*}url/{*}loc")]
    if not urls or len(set(urls)) != len(urls) or len(urls) > 10000:
        raise ValueError("invalid sitemap")
    return {u: path_for(u) for u in urls}

class Page(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.canonical = []
        self.noindex = False
        self.feed(markup.decode("utf-8"))
        self.close()
    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "link" and "canonical" in (d.get("rel") or "").lower().split():
            self.canonical.append(d.get("href"))
        if tag == "meta" and (d.get("name") or "").lower() in {"robots", "googlebot", "naverbot", "yeti", "bingbot"}:
            if re.search(r"\b(?:noindex|none)\b", d.get("content") or "", re.I):
                self.noindex = True

def eligible(url, data):
    p = Page(data)
    if p.noindex or p.canonical != [url]:
        raise ValueError("noncanonical or noindex page: " + url)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def snapshot(site):
    urls = inventory((site / "sitemap.xml").read_bytes())
    result = {}
    for url, rel in urls.items():
        p = site / rel
        if not p.resolve().is_relative_to(site.resolve()) or not p.is_file():
            raise ValueError("missing/unsafe staged page")
        data = p.read_bytes()
        eligible(url, data)
        result[url] = digest(data)
    return result

def changed(base, head):
    current = inventory(git("show", head + ":sitemap.xml"))
    prior = inventory(git("show", base + ":sitemap.xml"))
    out = []
    for url, rel in current.items():
        data = git("show", head + ":" + rel)
        eligible(url, data)
        old = git("show", base + ":" + prior[url], required=False) if url in prior else None
        if old != data:
            out.append(url)
    return sorted(out)

def github_status(sha, state=None, description=""):
    token = os.environ["GITHUB_TOKEN"]
    if os.environ.get("GITHUB_REPOSITORY") != REPO or not re.fullmatch(r"[a-f0-9]{40}", sha):
        raise ValueError("repository/commit mismatch")
    headers = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28", "Content-Type": "application/json"}
    base_url = "https://api.github.com/repos/" + REPO
    if state is None:
        code, data, response_headers = request(base_url + "/commits/" + sha + "/status?per_page=100", headers=headers)
        if code != 200:
            raise ValueError("unable to verify prior notification")
        result = next((x for x in json.loads(data)["statuses"] if x["context"] == CONTEXT), None)
        if result is None and 'rel="next"' in response_headers.get("Link", ""):
            raise ValueError("notification status pagination requires review")
        return result
    payload = json.dumps({"state": state, "context": CONTEXT, "description": description[:140]}).encode()
    code, _, _ = request(base_url + "/statuses/" + sha, data=payload, headers=headers)
    if code != 201:
        raise ValueError("unable to record notification status")

def previous_baseline(head):
    # One initial install and later verified durable markers. Never fall back to
    # an arbitrary older commit when we cannot verify the status.
    parents = git("rev-list", "--first-parent", "--max-count=100", head).decode().splitlines()
    previous = head
    for sha in parents[1:]:
        if git("cat-file", "-e", sha + ":scripts/indexnow.py", required=False) is None:
            return previous
        if github_status(sha) is not None:
            return sha
        previous = sha
    raise ValueError("notification baseline unavailable")

def recovery_base(base):
    if base != REJECTED_COMMIT:
        return base
    mark = github_status(base)
    if (mark and mark.get("state") == "failure"
        and mark.get("description") == "IndexNow HTTP 422; not automatically retried"):
        # The prior batch was definitively rejected, not accepted. The old base
        # retains the same changed public HTML set; submission remains bounded
        # by the current deployed snapshot and one pre-send marker.
        if git("merge-base", "--is-ancestor", PRE_REJECTION_BASE, base, required=False) is None:
            raise ValueError("recovery baseline is not an ancestor")
        print("Recover one definitively rejected batch via official shared endpoint")
        return PRE_REJECTION_BASE
    return base

def live_matches(url, expected):
    for _ in range(3):
        status, data, headers = request(url, headers={"Cache-Control": "no-cache", "User-Agent": "GiftClean-Search-Verification/1.0"})
        if status == 200 and digest(data) == expected:
            if re.search(r"\b(?:noindex|none)\b", headers.get("X-Robots-Tag", ""), re.I):
                raise ValueError("X-Robots-Tag blocks page")
            eligible(url, data)
            return
        time.sleep(3)
    raise ValueError("live page did not match deployed bytes: " + url)

def notify():
    if (os.environ.get("GITHUB_EVENT_NAME") != "push"
        or os.environ.get("GITHUB_REF") != "refs/heads/main"
        or os.environ.get("GITHUB_RUN_ATTEMPT") != "1"):
        print("Skip: not first-attempt main push")
        return
    head = os.environ["GITHUB_SHA"]
    if head != git("rev-parse", "HEAD").decode().strip():
        raise ValueError("checkout mismatch")
    if github_status(head) is not None:
        print("Skip: status already exists")
        return
    known = inventory(git("show", head + ":sitemap.xml"))
    hashes = json.loads(os.environ["DEPLOYED_PAGE_HASHES"])
    if set(hashes) != set(known) or any(not re.fullmatch(r"[0-9a-f]{64}", str(v)) for v in hashes.values()):
        raise ValueError("incomplete deploy snapshot")
    if git("cat-file", "-e", head + "^1:scripts/indexnow.py", required=False) is None:
        github_status(head, "success", "Initial install baseline; no IndexNow request")
        print("Initial install baseline; no IndexNow request")
        return
    base = recovery_base(previous_baseline(head))
    urls = changed(base, head)
    if not urls:
        github_status(head, "success", "No new or changed public HTML; no IndexNow request")
        print("No new or changed public HTML; no IndexNow request")
        return
    status, body, _ = request(KEY_URL, headers={"Cache-Control": "no-cache"})
    if status != 200 or body != KEY.encode():
        raise ValueError("public verification file unavailable")
    for url in urls:
        live_matches(url, hashes[url])
    # Store pending before the one and only submission, so a crash/timeout is
    # ambiguous, not an invitation to blindly repeat the same notification.
    github_status(head, "pending", f"Submitting {len(urls)} changed public URLs once")
    payload = json.dumps({"host": HOST, "key": KEY, "keyLocation": KEY_URL, "urlList": urls}).encode()
    try:
        code, _, _ = request(ENDPOINT, data=payload, headers={"Content-Type": "application/json; charset=utf-8"})
    except Exception:
        github_status(head, "error", "IndexNow response unknown; not automatically retried")
        raise
    if code in {200, 202}:
        github_status(head, "success", f"IndexNow HTTP {code}: {len(urls)} URLs notified; not proof of indexing")
        print(f"IndexNow HTTP {code}: {len(urls)} URLs notified; not proof of indexing")
    else:
        github_status(head, "failure", f"IndexNow HTTP {code}; not automatically retried")
        raise ValueError("IndexNow returned HTTP " + str(code))

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "snapshot":
        print("page_hashes=" + json.dumps(snapshot(Path(sys.argv[2])), separators=(",", ":")))
    elif sys.argv[1:] == ["notify"]:
        notify()
    else:
        raise SystemExit("Usage: indexnow.py snapshot _site | notify")
