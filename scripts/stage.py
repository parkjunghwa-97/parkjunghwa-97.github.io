from pathlib import Path
import shutil,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
out=root/'_site'
if out.exists():raise SystemExit('Use fresh checkout or move old _site first')
out.mkdir()
for p in root.iterdir():
 if p.name in {'images','css','js','data','fonts','cases','cms','services','terms','guide','careers','regions','incheon-trash-cleaning','fire-restoration'}:shutil.copytree(p,out/p.name)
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
 if markup.count('</head>') != 1:raise ValueError(path)
 page.write_text(markup.replace('</head>','<link rel="icon" type="image/png" sizes="192x192" href="/favicon.png"></head>'))
