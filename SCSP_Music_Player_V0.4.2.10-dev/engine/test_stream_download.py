"""Production streaming path tests with fake HTTP responses (no external traffic)."""
import hashlib, io, json, tempfile, threading, unittest
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.error import HTTPError
import target_download as d
import scsp_download as core

class Response(io.BytesIO):
    def getcode(self):return 200
    def read1(self,n):
        if not 0<n<=128*1024:raise AssertionError('unbounded read')
        return super().read(n)

class StreamingTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/'data';self.root.mkdir()
        self.payload=b'@UTF'+b'a'*700000
        self.e=dict(name='001_demo.acb',file='A'*26,type='acb',resource_type=64,size=len(self.payload),sha256=hashlib.sha256(self.payload).hexdigest())
        self.cancel=threading.Event();self.events=[];self.retry=[];self.opener=Mock()
        self.opener.open.return_value=Response(self.payload)
    def stream(self):
        d.stream_publish(self.root,self.e,self.opener,lambda n,b:self.events.append((n,b)),self.retry.append,self.cancel)
    def assert_clean(self):self.assertFalse(list(self.root.rglob('*.part')))
    def test_stream_success(self):
        self.stream();self.assertEqual(d.dest_path(self.root,self.e).read_bytes(),self.payload)
        self.assertGreater(len(self.events),4);self.assertEqual(sum(b for n,b in self.events),len(self.payload));self.assert_clean()
        self.opener.open.assert_called_once_with(core.CDN+'/AA/'+'A'*26,timeout=20)
    def test_invalid_payloads(self):
        for data in (self.payload[:-1],self.payload+b'x',b'FAIL'+self.payload[4:],self.payload[:-1]+b'b'):
            self.opener.open.return_value=Response(data)
            with self.assertRaises(ValueError):self.stream()
            self.assertFalse(d.dest_path(self.root,self.e).exists());self.assert_clean()
    def test_no_sha_header_check(self):
        del self.e['sha256'];self.stream();self.assertEqual(d.state(self.root,self.e),'existing')
    def test_cancel_during_stream(self):
        def on_chunk(n,b):self.cancel.set()
        with self.assertRaises(d.Cancelled):d.stream_publish(self.root,self.e,self.opener,on_chunk,self.retry.append,self.cancel)
        self.assertFalse(d.dest_path(self.root,self.e).exists());self.assert_clean()
    def test_no_clobber(self):
        p=d.dest_path(self.root,self.e);p.parent.mkdir(parents=True);p.write_bytes(b'keep')
        with self.assertRaises(FileExistsError):self.stream()
        self.assertEqual(p.read_bytes(),b'keep');self.assert_clean()
    def test_retry_and_denied(self):
        self.opener.open.side_effect=[HTTPError('url',503,'busy',{},None),Response(self.payload)]
        with patch.object(self.cancel,'wait',return_value=False):self.stream()
        self.assertEqual(self.opener.open.call_count,2);self.assertEqual(len(self.retry),1);self.assert_clean()
        d.dest_path(self.root,self.e).unlink();self.opener.reset_mock();self.opener.open.side_effect=HTTPError('url',403,'denied',{},None)
        with self.assertRaisesRegex(ValueError,'HTTP 403'):self.stream()
        self.assertEqual(self.opener.open.call_count,1);self.assert_clean()
    def test_retry_after_no_hammer(self):
        self.opener.open.side_effect=HTTPError('url',429,'busy',{'Retry-After':'120'},None)
        with self.assertRaisesRegex(ValueError,'429'):self.stream()
        self.assertEqual(self.opener.open.call_count,1);self.assert_clean()
    def test_execute_progress_and_skip(self):
        p=dict(conflict=0,missing=1,existing=0,bytes=self.e['size'],total_bytes=self.e['size'],files=1,rows=[dict(entry=self.e,state='missing')])
        lines=[]
        with patch.object(d,'create_transport',return_value=self.opener) as build:
            res=d.execute(p,self.root,lines.append)
        self.assertEqual(res['downloaded'],1);build.assert_called_once();self.assert_clean()
        frames=[json.loads(s[9:]) for s in lines if s.startswith('DOWNLOAD ')]
        self.assertEqual(frames[-1]['done'],1);self.assertEqual(frames[-1]['verified'],self.e['size']);self.assertEqual(frames[-1]['bytes'],self.e['size']);self.assertEqual(frames[-1]['network'],self.e['size']);self.assertTrue(all(0<=x['bytes']<=x['total'] for x in frames))
        self.assertTrue(any(x.startswith('FILE ') and json.loads(x[5:])['status']=='downloaded' for x in lines))
        self.assertEqual(d.state(self.root,self.e),'existing')
    def test_cancel_file(self):
        p=self.root/'cancel';c=d.FileCancellation(p);self.assertFalse(c.is_set());p.touch();self.assertTrue(c.wait(0));self.assertRaises(d.Cancelled,d.check_cancel,c)
    def test_metrics_retry_rollback(self):
        lines=[];s=d.DownloadStats(dict(bytes=100,missing=1),lines.append)
        s.emit('a',50,50,True);s.emit('a',0,force=True);s.emit('a',100,100,True)
        x=[json.loads(a[9:]) for a in lines];self.assertEqual([a['bytes'] for a in x],[50,0,100]);self.assertEqual(x[-1]['network'],150)
