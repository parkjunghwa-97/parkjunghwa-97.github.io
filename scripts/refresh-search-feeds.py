"""Offline refresh of public RSS descriptions and verifiable sitemap lastmod.
Usage: python3 scripts/refresh-search-feeds.py --site _site
Reads only explicitly listed RSS items and sitemap URLs. Does not invent feeds or dates.
"""
import argparse, datetime as dt, html, json, re, subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, urljoin, unquote
import xml.etree.ElementTree as ET
BASE="https://xn--vk1by2k4ygtjy88bcjm.kr/"
SITEHOSTS={"xn--vk1by2k4ygtjy88bcjm.kr","대한청소만세.kr"}
NS="http://www.sitemaps.org/schemas/sitemap/0.9"
ATOM="http://www.w3.org/2005/Atom"
VOID=set("area base br col embed hr img input link meta param source track wbr".split())
BLOCK=set("script style noscript iframe object embed svg picture img figure figcaption audio video form input select textarea button nav footer".split())
SKIP_CLASS=set("trail breadcrumb crumb gc-label kicker gc-actions gc-mobile-cta gc-bottom case-cta case-actions cta btns apply section-label buttons".split())
ALLOWED=set("h1 h2 h3 h4 h5 h6 p ul ol li dl dt dd table thead tbody tfoot tr th td caption strong b em i blockquote br hr a pre code".split())
PUBLIC_SOURCE={"carcare.samsungfire.com","www.15990903.or.kr","www.epa.gov"}
KST=dt.timezone(dt.timedelta(hours=9))
class Node:
 def __init__(self,tag,attrs=()):
  self.tag=tag; self.a=dict(attrs); self.c=[]
 def nodes(self,tag):
  for x in self.c:
   if isinstance(x,Node):
    if x.tag==tag:yield x
    yield from x.nodes(tag)
class Tree(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=True);self.root=Node("document");self.stack=[self.root];self.feed(s);self.close()
 def handle_starttag(self,t,a):
  n=Node(t,a);self.stack[-1].c.append(n)
  if t not in VOID:self.stack.append(n)
 def handle_startendtag(self,t,a):
  self.handle_starttag(t,a)
  if t not in VOID:self.handle_endtag(t)
 def handle_endtag(self,t):
  for i in range(len(self.stack)-1,0,-1):
   if self.stack[i].tag==t:self.stack=self.stack[:i];break
 def handle_data(self,s):self.stack[-1].c.append(s)
def norm(s):return " ".join(s.split())
def plain(n):return "".join(plain(x) if isinstance(x,Node) else x for x in n.c)
def safe_link(raw,link):
 u=urlsplit(urljoin(link,raw or ""))
 if u.scheme!="https" or u.username or u.password:return None
 if u.hostname in SITEHOSTS:
  if u.query or u.fragment=="contact" or re.search(r"/(?:cms|admin|private|preview)(?:/|$)",u.path,re.I):return None
  return BASE.rstrip("/")+u.path+("#"+u.fragment if u.fragment else "")
 if u.hostname and (u.hostname.endswith(".go.kr") or (u.hostname=="gov.kr" or u.hostname.endswith(".gov.kr")) or u.hostname in PUBLIC_SOURCE):
  # Official source URLs are the original published references, not fetched or embedded.
  if re.search(r"(?:utm_|gclid|fbclid)",u.query,re.I):return None
  return u.geturl()
 return None
def strip_sensitive(s):
 s=re.sub(r"(?<!\d)01[016789][\s.-]?\d{3,4}[\s.-]?\d{4}(?!\d)","[연락처 생략]",s)
 return re.sub(r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b","[이메일 생략]",s)
def render(n,link):
 if not isinstance(n,Node):return html.escape(strip_sensitive(n),quote=False)
 classes=set((n.a.get("class") or "").split())
 if n.tag in BLOCK or classes & SKIP_CLASS or "hidden" in n.a or n.a.get("aria-hidden")=="true":return ""
 if n.tag=="a":
  raw=n.a.get("href") or ""
  dest=safe_link(raw,link)
  txt="".join(render(x,link) for x in n.c)
  if dest:return '<a href="'+html.escape(dest,quote=True)+'">'+txt+"</a>"
  # Non-approved or action links, incl. external customer media, not republished.
  return txt if raw.startswith(("tel:","mailto:")) and not re.search(r"상담|연락|전화",plain(n)) else ""
 txt="".join(render(x,link) for x in n.c)
 if n.tag=="summary":return "<h3>"+txt+"</h3>"
 if n.tag not in ALLOWED:return txt
 if n.tag in {"br","hr"}:return "<"+n.tag+"/>"
 if not norm(re.sub("<[^>]*>","",txt)) and n.tag not in {"table","thead","tbody","tfoot","tr"}:return ""
 return "<"+n.tag+">"+txt+"</"+n.tag+">"
def mapped(root,url):
 u=urlsplit(url)
 if u.scheme!="https" or u.hostname not in SITEHOSTS or u.query or u.fragment:raise ValueError("noncanonical URL "+url)
 rel=unquote(u.path).lstrip("/")
 if ".." in Path(rel).parts:raise ValueError("invalid path")
 if not rel or rel.endswith("/"):rel+="index.html"
 path=root/rel
 if not path.is_file() or not path.resolve().is_relative_to(root.resolve()):raise ValueError("missing or unsafe "+rel)
 return rel,path
def xml_read(p):
 b=p.read_bytes()
 if b"<!DOCTYPE" in b.upper() or b"<!ENTITY" in b.upper():raise ValueError("unsafe XML")
 return ET.fromstring(b)
def xml_bytes(tree,ns):
 ET.register_namespace("",ns) if ns else ET.register_namespace("atom",ATOM)
 ET.indent(tree,space="  ")
 return ET.tostring(tree,encoding="utf-8",xml_declaration=True)+b"\n"
def meta(tree,key):
 for m in tree.nodes("meta"):
  if (m.a.get("name") or "").lower()==key:return m.a.get("content") or ""
 return ""
def extract(path,url):
 text=path.read_text(); tree=Tree(text).root
 if "noindex" in meta(tree,"robots").lower():raise ValueError("nonpublic "+url)
 can=[a.a.get("href") for a in tree.nodes("link") if a.a.get("rel")=="canonical"]
 if can!=[url]:raise ValueError("noncanonical source "+url)
 mains=list(tree.nodes("main"))
 if len(mains)!=1:raise ValueError("review content scope "+url)
 main=mains[0]
 # All current public editorial structures only. New layouts fail closed for review.
 if not set((main.a.get("class") or "").split())&{"folio","gc-guide","gc-case","wrap"}:raise ValueError("review new layout "+url)
 result=render(main,url).strip()
 if len(norm(re.sub("<[^>]*>","",result)))<100:raise ValueError("body unexpectedly short "+url)
 if re.search(r"<(?:img|script|form|iframe|style|input)\b|(?:utm_|gclid|fbclid)|(?:01[016789][- .]?\d{3,4}[- .]?\d{4})",html.unescape(result),re.I):raise ValueError("unsafe RSS body "+url)
 return result
def refresh_rss(site,sitemap_urls):
 t=xml_read(site/"rss.xml")
 items=t.findall("./channel/item"); seen=set()
 for i in items:
  url=i.findtext("link")
  if url in seen or url not in sitemap_urls:raise ValueError("RSS URL not uniquely public")
  seen.add(url)
  rel,p=mapped(site,url)
  # Only explicit editorial inventory (author adds a new item via existing publication workflow).
  if not re.fullmatch(r"(?:guide|cases|areas)/(?:[a-z0-9-]+/)+index\.html",rel):raise ValueError("review RSS scope "+rel)
  for tag in ("guid","title","description"):
   if i.find(tag) is None or not i.findtext(tag):raise ValueError("missing RSS "+tag)
  i.find("description").text=extract(p,url)
 return t
def git(root,*args,check=True):
 return subprocess.run(["git","-C",str(root),*args],capture_output=True,check=check)
def show(root,revision,path):
 r=git(root,"show",revision+":"+path,check=False)
 return r.stdout.decode("utf-8",errors="replace") if r.returncode==0 else None
def signature(markup):
 if markup is None:return None
 # Strip rotating blog content and UI-only externals from historical page, retain meaningful
 # primary text, editorial hrefs, title/description and structured data.
 markup=re.sub(r"<!--posts-->.*?<!--/posts-->","",markup,flags=re.S)
 t=Tree(markup).root
 titles=[norm(plain(n)) for n in t.nodes("title")]
 desc=meta(t,"description")
 structured=[]
 for n in t.nodes("script"):
  if n.a.get("type")=="application/ld+json":
   try:structured.append(json.dumps(json.loads(plain(n)),sort_keys=True,ensure_ascii=False))
   except (ValueError,TypeError):structured.append(norm(plain(n)))
 editorial=list(t.nodes("main")) or list(t.nodes("body")) or [t]
 def tokens(n):
  if not isinstance(n,Node):return norm(n)
  if n.tag in BLOCK|{"header"} and n.tag!="header":return ""
  if n.tag=="header" and (n.a.get("class") or "") not in {"gc-heading"}:return ""
  if "hidden" in n.a:return ""
  if set((n.a.get("class") or "").split())&SKIP_CLASS:return ""
  extra= ""
  if n.tag=="a":
   u=n.a.get("href") or ""
   if not u.startswith(("tel:","mailto:","javascript:")):extra=" "+u
  if n.tag=="img":extra=" "+(n.a.get("alt") or "")
  return norm(" ".join(tokens(x) for x in n.c)+extra)
 return (titles,desc,structured,[tokens(n) for n in editorial])
def lastmod(root,rel,shallow):
 # Compare first-parent deployment history snapshots, rather than trusting file mtime or
 # a commit that only touched CSS, script tags, metrics, or line endings.
 commits=git(root,"log","--first-parent","--full-history","--format=%H%x09%cI%x09%P","--",rel).stdout.decode().splitlines()
 for line in commits:
  sha,date,parents=line.split("\t")
  parent=parents.split()[0] if parents else None
  cur=show(root,sha,rel)
  if cur is None:continue
  if parent and git(root,"cat-file","-e",parent+"^{commit}",check=False).returncode!=0:return None
  if not parent and shallow:return None
  old=show(root,parent,rel) if parent else None
  if signature(cur)!=signature(old):
   return dt.datetime.fromisoformat(date).astimezone(KST).date().isoformat(),sha
 return None
def refresh_sitemap(root,site,t):
 shallow=git(root,"rev-parse","--is-shallow-repository").stdout.strip()==b"true"
 evidence={}
 for u in t.findall("{"+NS+"}url"):
  url=u.findtext("{"+NS+"}loc"); rel,_=mapped(site,url)
  result=lastmod(root,rel,shallow)
  if result:
   day,sha=result; field=u.find("{"+NS+"}lastmod")
   if field is None:
    field=ET.Element("{"+NS+"}lastmod"); u.insert(1,field)
   field.text=day;evidence[url]={"lastmod":day,"commit":sha}
  else:
   # Existing dates remain intact; unknown absent dates are not invented.
   evidence[url]={"lastmod":u.findtext("{"+NS+"}lastmod"),"commit":None}
 return evidence
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--site",type=Path,required=True);ap.add_argument("--root",type=Path,default=Path(__file__).resolve().parents[1]);ap.add_argument("--evidence",type=Path);ap.add_argument("--check",action="store_true");a=ap.parse_args()
 site=a.site.resolve();root=a.root.resolve()
 s=xml_read(site/"sitemap.xml");urls=[x.text for x in s.findall(".//{"+NS+"}loc")]
 if len(urls)!=len(set(urls)) or not urls:raise ValueError("duplicate or empty sitemap")
 rss=refresh_rss(site,set(urls)); ev=refresh_sitemap(root,site,s)
 if a.evidence:a.evidence.write_text(json.dumps(ev,ensure_ascii=False,indent=2)+"\n")
 if not a.check:
  (site/"rss.xml").write_bytes(xml_bytes(rss,None));(site/"sitemap.xml").write_bytes(xml_bytes(s,NS))
 print(f"RSS {len(rss.findall('./channel/item'))}; sitemap {len(urls)}; git-evidenced dates {sum(bool(v['commit']) for v in ev.values())}")
if __name__=="__main__": main()
