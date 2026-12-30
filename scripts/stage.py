from pathlib import Path
import shutil,xml.etree.ElementTree as ET
import re
root=Path(__file__).resolve().parents[1]
out=root/'_site'
if out.exists():raise SystemExit('Use fresh checkout or move old _site first')
# Fail before producing a deployable directory if an approved source drifts.
import json, hashlib
reviewed=json.loads((root/'scripts/metrics-pages.json').read_text())
for name, digest in reviewed.items():
 source=root/name
 if not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest()!=digest:
  raise ValueError('Approved metrics source mismatch; review and explicitly update hash: '+name)
out.mkdir()
for p in root.iterdir():
 if p.name in {'images','css','js','data','fonts','cases','cms','areas','services','terms','guide','careers','regions','incheon-trash-cleaning','fire-restoration'}:shutil.copytree(p,out/p.name)
 elif p.is_file() and (p.suffix in {'.html','.txt','.svg','.jpg','.png','.xml'} or p.name in {'CNAME','.nojekyll','favicon.ico'}):shutil.copy(p,out)
for f in out.rglob('*.html'):
 s=f.read_text()
 if any(x in s for x in ['mock.js','mock-only','price-review','모의 접수','id="sim"']):raise ValueError(f)
for loc in ET.parse(out/'sitemap.xml').iterfind('.//{*}loc'):
 path=loc.text.removeprefix('https://xn--vk1by2k4ygtjy88bcjm.kr/')
 page=out/path
 if page.is_dir():page/='index.html'
 if 'noindex' in page.read_text() or 'href="'+loc.text+'"' not in page.read_text():raise ValueError(path)
 # Explicit single square icon URL for eligible public pages; /favicon.ico is fallback.
 markup=page.read_text()
 if page == out/'index.html':
  if markup.count('/js/atelier.js?v=contact-spam-01')!=1:raise ValueError('atelier cache version drift')
  markup=markup.replace('/js/atelier.js?v=contact-spam-01','/js/atelier.js?v=quote-retry-02')
 if markup.count('</head>') != 1:raise ValueError(path)
 # Preserve search metadata and JSON-LD; correct only generic social-preview logo tags.
 # Standard fallback referrer policy is explicit; no restrictive CSP or DNS changes here.
 share="https://xn--vk1by2k4ygtjy88bcjm.kr/images/brand/share-1200x630.jpg"
 for attr,key in [('property','og:image'),('name','twitter:image')]:
  pattern=r'(<meta\s+'+attr+r'="'+re.escape(key)+r'"[^>]*?content=")[^"]*logo\.png(?:\?[^"]*)?(")'
  markup=re.sub(pattern,lambda m:m.group(1)+share+m.group(2),markup,flags=re.I)
 if 'property="og:image"' in markup and share in markup:
  for key in ('og:image:width','og:image:height','og:image:alt'):
   markup=re.sub(r'<meta\s+property="'+re.escape(key)+r'"[^>]*>','',markup,flags=re.I)
  markup=markup.replace('</head>','<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="특수청소·공간복구 전문기업 기프트클린 브랜드 안내"></head>')
 if not re.search(r'<meta\s+name="referrer"',markup,flags=re.I):
  markup=markup.replace('</head>','<meta name="referrer" content="strict-origin-when-cross-origin"></head>')
 def blank_rel(m):
  tag=m.group(0)
  found=re.search(r'\brel="([^"]*)"',tag)
  if found:
   rel=found.group(1).split()
   if 'noopener' not in rel: rel.append('noopener')
   return tag[:found.start(1)]+' '.join(rel)+tag[found.end(1):]
  return tag[:-1]+' rel="noopener noreferrer">'
 markup=re.sub(r'<a\b[^>]*\btarget="_blank"[^>]*>',blank_rel,markup,flags=re.I)
 page.write_text(markup.replace('</head>','<link rel="icon" type="image/png" sizes="192x192" href="/favicon.png"></head>'))

# Reviewed public documents only. Changes require fresh privacy review.
for name in reviewed:
 target=out/name
 markup=target.read_text()
 if markup.count('</body>')!=1 or '/js/public-metrics.js' in markup or '/js/traffic-aggregate.js' in markup:
  raise ValueError('Invalid analytics insertion target: '+name)
 target.write_text(markup.replace('</body>','<script defer src="/js/public-metrics.js?v=profile-metrics-01"></script><script defer src="/js/traffic-aggregate.js?v=profile-metrics-01"></script></body>'))

