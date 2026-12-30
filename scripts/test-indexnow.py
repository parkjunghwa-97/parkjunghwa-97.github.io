"""No-network tests for IndexNow release guard and selection."""
import os, sys, unittest, json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parent))
import indexnow as m
U = m.BASE + "/guide/example/"
V = m.BASE + "/guide/other/"
def page(u, content="text", noindex=False):
    return (f'<html><head><link rel="canonical" href="{u}">' +
            ('<meta name="robots" content="noindex">' if noindex else '') +
            '</head><body>'+content+'</body></html>').encode()
def sitemap(*urls):
    return ('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+
            ''.join('<url><loc>'+u+'</loc></url>' for u in urls)+'</urlset>').encode()
HEAD = 'a'*40
ENV = {"GITHUB_EVENT_NAME":"push","GITHUB_REF":"refs/heads/main","GITHUB_RUN_ATTEMPT":"1","GITHUB_SHA":HEAD,
       "DEPLOYED_PAGE_HASHES":json.dumps({U:m.digest(page(U))})}
class IndexNowTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(m.inventory(sitemap(U)),{U:'guide/example/index.html'})
        for u in [m.BASE+'/cms/',m.BASE+'/guide/?x=y','https://unrelated.example/',m.BASE+'/../',m.BASE+'/guide/#section']:
            with self.assertRaises(ValueError): m.inventory(sitemap(u))
    def test_canonical_noindex(self):
        for p in [page(V),page(U,noindex=True)]:
            with self.assertRaises(ValueError):m.eligible(U,p)
    def test_added_modified_deleted(self):
        docs={'old:sitemap.xml':sitemap(U,V),'new:sitemap.xml':sitemap(U),
              'old:guide/example/index.html':page(U,'before'),'new:guide/example/index.html':page(U,'after')}
        with patch.object(m,'git',side_effect=lambda *a,**kw:docs[a[1]]):
            self.assertEqual(m.changed('old','new'),[U])
        docs['old:guide/example/index.html']=docs['new:guide/example/index.html']
        with patch.object(m,'git',side_effect=lambda *a,**kw:docs[a[1]]):
            self.assertEqual(m.changed('old','new'),[])
        docs['old:sitemap.xml']=sitemap(V)
        with patch.object(m,'git',side_effect=lambda *a,**kw:docs[a[1]]):
            self.assertEqual(m.changed('old','new'),[U])
    def test_triggers_skip(self):
        for k,v in [('GITHUB_EVENT_NAME','schedule'),('GITHUB_EVENT_NAME','workflow_dispatch'),('GITHUB_REF','refs/heads/test'),('GITHUB_RUN_ATTEMPT','2')]:
            with patch.dict(os.environ,dict(ENV,**{k:v})),patch.object(m,'request') as r,patch.object(m,'github_status') as s:
                m.notify(); r.assert_not_called();s.assert_not_called()
    def run_notify(self, *, urls=(U,), code=200, key=None, existing=None, fail_pending=False, bad_hash=False, error=False, initial=False):
        calls=[]
        if key is None:key=m.KEY.encode()
        def status(sha,state=None,desc=''):
            calls.append(('status',state))
            if state=='pending' and fail_pending:raise ValueError('pending failed')
            if state is None:return existing
        def req(url,**kwargs):
            calls.append(('request',url))
            if url==m.KEY_URL:return 200,key,{}
            if url==m.ENDPOINT:
                self.assertEqual(json.loads(kwargs['data'])['urlList'],list(urls))
                if error:raise TimeoutError()
                return code,b'',{}
            raise AssertionError(url)
        env=dict(ENV)
        if bad_hash:env['DEPLOYED_PAGE_HASHES']='{}'
        with patch.dict(os.environ,env),patch.object(m,'git',side_effect=lambda *a,**kw:HEAD.encode() if a[0]=='rev-parse' else (None if initial else b'') if a[0]=='cat-file' else sitemap(U)),patch.object(m,'previous_baseline',return_value='base'),patch.object(m,'changed',return_value=list(urls)),patch.object(m,'github_status',side_effect=status),patch.object(m,'request',side_effect=req),patch.object(m,'live_matches') as match:
            try:m.notify()
            except (ValueError,TimeoutError):calls.append(('error',None))
            if urls and not existing and not bad_hash and not initial and key==m.KEY.encode():match.assert_called_once()
        return calls
    def test_initial_no_urls(self):
        a=self.run_notify(urls=())
        self.assertNotIn(('request',m.ENDPOINT),a)
        self.assertIn(('status','success'),a)
    def test_first_install_even_with_added_html(self):
        a=self.run_notify(initial=True)
        self.assertNotIn(("request",m.ENDPOINT),a)
        self.assertIn(("status","success"),a)
    def test_recovery_only_specific_definite_rejection(self):
        status={"state":"failure","description":"IndexNow HTTP 422; not automatically retried"}
        with patch.object(m,"github_status",return_value=status),patch.object(m,"git",return_value=b""):
            self.assertEqual(m.recovery_base(m.REJECTED_COMMIT),m.PRE_REJECTION_BASE)
            self.assertEqual(m.recovery_base("b"*40),"b"*40)
        for mark in [None,{"state":"success","description":"accepted"},{"state":"pending"},{"state":"error"},{"state":"failure","description":"IndexNow HTTP 500; not automatically retried"}]:
            with patch.object(m,"github_status",return_value=mark):
                self.assertEqual(m.recovery_base(m.REJECTED_COMMIT),m.REJECTED_COMMIT)
    def test_duplicate(self):
        self.assertNotIn(('request',m.ENDPOINT),self.run_notify(existing={'state':'pending'}))
    def test_accepted(self):
        for c in [200,202]:
            a=self.run_notify(code=c)
            self.assertEqual(a.count(('request',m.ENDPOINT)),1)
            self.assertLess(a.index(('status','pending')),a.index(('request',m.ENDPOINT)))
            self.assertIn(('status','success'),a)
    def test_key_and_snapshot_fail(self):
        for a in [self.run_notify(key=b'wrong'),self.run_notify(bad_hash=True),self.run_notify(fail_pending=True)]:
            self.assertNotIn(('request',m.ENDPOINT),a)
    def test_no_repeat_on_errors(self):
        for c in [400,403,422,429,500]:
            a=self.run_notify(code=c)
            self.assertEqual(a.count(('request',m.ENDPOINT)),1)
            self.assertIn(('status','failure'),a)
        a=self.run_notify(error=True)
        self.assertEqual(a.count(('request',m.ENDPOINT)),1)
        self.assertIn(('status','error'),a)
    def test_live_bytes_and_robots(self):
        for data,headers in [(b'wrong',{}),(page(U),{'X-Robots-Tag':'noindex'})]:
            with patch.object(m,'request',return_value=(200,data,headers)),patch.object(m.time,'sleep'):
                with self.assertRaises(ValueError):m.live_matches(U,m.digest(page(U)))
if __name__ == '__main__':unittest.main()
