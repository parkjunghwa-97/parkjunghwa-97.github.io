import sys,re,json,os,html,subprocess,datetime as dt,xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from pathlib import Path
feeds={'n':'https://rss.blog.naver.com/krcleangod.xml','g':'https://giftclean.blogspot.com/feeds/posts/default?alt=rss'}
hosts={'n':r'https://blog\.naver\.com/krcleangod/[0-9]+','g':r'https://giftclean\.blogspot\.com/[0-9]{4}/[0-9]{2}/[a-zA-Z0-9_-]+\.html'}
K=dt.timezone(dt.timedelta(hours=9))
# Reject discontinued-service terms in imported public blog previews, including cached fallback rows.
EXCLUDED=re.compile(r'배관\s*세척|보일러\s*배관|해충\s*(?:방역|방제)|정기\s*(?:청소|관리)|예초|비둘기\s*망|방조망|유입\s*차단|비둘기\s*퇴치',re.I)
def eligible(row):
 return len(row)==4 and not EXCLUDED.search(str(row[2])+' '+str(row[3]))

def clean(x):
 return ' '.join(re.sub('<[^>]*>',' ',html.unescape(x or '')).split())
def parse(k,b):
 if len(b)>3000000 or b'<!DOCTYPE' in b.upper() or b'<!ENTITY' in b.upper():raise ValueError('unsafe XML')
 rows={}
 for i in ET.fromstring(b).findall('./channel/item'):
  u=(i.findtext('link') or '').split('?')[0].split('#')[0].rstrip('/')
  if not re.fullmatch(hosts[k],u):continue
  try:t=parsedate_to_datetime(i.findtext('pubDate')).astimezone(K)
  except (TypeError,ValueError,OverflowError,AttributeError):continue
  if t>dt.datetime.now(K)+dt.timedelta(minutes=10):continue
  a=clean(i.findtext('title'))
  if not a or EXCLUDED.search(a) or re.search(r'[0-9][0-9,.]* *만? *원|01[016789][- ]?\d{3,4}[- ]?\d{4}',a):continue
  s=clean(i.findtext('description'))
  lines=re.split(r'(?<=[.!?])\s+',s)
  s=next((x for x in lines if 22<=len(x)<=100 and not EXCLUDED.search(x) and not re.search('안녕하세요|걱정이|사례|현장입니다|기프트클린|[0-9@]|https|연락|정기|예초|유입|보장|최저',x)), '현장과 작업 범위에 관한 자세한 내용은 공식 블로그에서 확인하세요.')
  if u not in rows or rows[u][0]<t.isoformat():rows[u]=[t.isoformat(),u,a[:110],s]
 if not rows:raise ValueError('empty')
 return sorted(rows.values(),reverse=True)[:3]
def update(k,cache,fetch):
 f=cache/(k+'.json')
 old=[row for row in json.loads(f.read_text()) if eligible(row)] if f.exists() else []
 try:
  new=parse(k,fetch())
  if old and new[0][0]<old[0][0]:raise ValueError('stale')
  if old and len(new)<len(old) and new[0][0]==old[0][0]:raise ValueError('partial')
  tmp=f.with_suffix('.tmp');tmp.write_text(json.dumps(new,ensure_ascii=False,indent=2));tmp.replace(f)
  return new
 except Exception as e:
  if not f.exists():raise
  print(k,'fallback',type(e).__name__,str(e)[:70]);return old
def render(k,rows):
 name={'n':'네이버 블로그','g':'구글 블로그'}[k]
 out=''
 for t,u,a,s in [row for row in rows if eligible(row)][:2]:
  if not re.fullmatch(hosts[k],u):raise ValueError('bad cache')
  d=dt.datetime.fromisoformat(t).date().isoformat()
  out+=f'<a href="{u}" rel="noopener noreferrer"><small>{name}　<time datetime="{d}">{d}</time></small><strong>{html.escape(a)}</strong><span>{html.escape(s)}</span></a>'
 return out
def main(site,cache,local=None):
 cache.mkdir(exist_ok=True,parents=True)
 data={k:update(k,cache,lambda:(local/(k+'.xml')).read_bytes() if local else subprocess.check_output(['curl','-fsS','--max-time','20','--retry','1','--max-filesize','3000000',url])) for k,url in feeds.items()}
 block=''.join(render(k,data[k][j:j+1]) for j in range(2) for k in feeds)
 for f in [site/'index.html',site/'cases/index.html']:
  a,sep,b=f.read_text().partition('<!--posts-->')
  assert sep and '<!--/posts-->' in b
  f.write_text(a+sep+block+'<!--/posts-->'+b.split('<!--/posts-->',1)[1])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
