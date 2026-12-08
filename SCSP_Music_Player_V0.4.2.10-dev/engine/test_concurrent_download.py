"""Loopback HTTP/1.1 transport and bounded worker tests; never contact the CDN."""
import hashlib, http.client, io, json, tempfile, threading, time, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
import download_transport as transport
import target_download as d

class Server(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self):
        self.lock=threading.Lock();self.active=0;self.peak=0;self.requests=[];self.clients=set();self.mode='normal';self.payload=b'@UTF'+b'x'*270000
        super().__init__(('127.0.0.1',0),Handler)
class Handler(BaseHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(self,*args):pass
    def do_GET(self):
        s=self.server
        with s.lock:
            s.active+=1;s.peak=max(s.peak,s.active);s.requests.append(self.path);s.clients.add(self.client_address)
        try:
            if s.mode=='redirect':
                self.send_response(302);self.send_header('Location','/wrong');self.send_header('Content-Length','0');self.end_headers();return
            if s.mode=='limited':
                self.send_response(429);self.send_header('Retry-After','120');self.send_header('Content-Length','0');self.end_headers();return
            if s.mode=='denied':
                self.send_response(403);self.send_header('Content-Length','0');self.end_headers();return
            data=s.payload
            self.send_response(200);self.send_header('Content-Length',str(len(data)));self.end_headers()
            for i in range(0,len(data),32768):
                self.wfile.write(data[i:i+32768]);self.wfile.flush();time.sleep(.012)
        except (BrokenPipeError,ConnectionResetError):pass
        finally:
            with s.lock:s.active-=1

class ConcurrentTests(unittest.TestCase):
    def setUp(self):
        self.server=Server();self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.addCleanup(self.server.server_close);self.addCleanup(self.server.shutdown)
        t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name)/'resources';self.lines=[]
        self.base=f'https://127.0.0.1:{self.server.server_port}/r'
    def factory(self,_):return transport.DirectTransport(self.base,connection_factory=http.client.HTTPConnection)
    def plan(self,n=8):
        rows=[]
        for i in range(n):
            e=dict(name=f'{i:03d}_demo.acb',file=f'{i:026d}',size=len(self.server.payload),type='acb',resource_type=64,sha256=hashlib.sha256(self.server.payload).hexdigest())
            rows.append(dict(entry=e,state='missing'))
        return dict(rows=rows,conflict=0,missing=n,existing=0,files=n,bytes=n*len(self.server.payload),total_bytes=n*len(self.server.payload))
    def run_download(self,workers,cancel=None,progress=None):
        with patch.object(d.core,'CDN',self.base),patch.object(d,'create_transport',self.factory):
            return d.execute(self.plan(),self.root,progress or self.lines.append,cancel=cancel,workers=workers)
    def test_serial_reuses_socket(self):
        result=self.run_download(1)
        self.assertEqual(result['downloaded'],8);self.assertEqual(len(self.server.clients),1);self.assertEqual(self.server.peak,1)
    def test_two_workers(self):
        result=self.run_download(2);self.assertEqual(result['downloaded'],8);self.assertEqual(self.server.peak,2);self.assertEqual(len(self.server.clients),2)
    def test_four_workers_and_progress(self):
        result=self.run_download(4);self.assertEqual(result['downloaded'],8);self.assertEqual(self.server.peak,4);self.assertEqual(len(self.server.clients),4)
        frames=[json.loads(s[9:]) for s in self.lines if s.startswith('DOWNLOAD ')]
        self.assertTrue(all(0<=f['active']<=4 and 0<=f['bytes']<=f['total'] for f in frames));self.assertEqual(frames[-1]['bytes'],self.plan()['bytes']);self.assertEqual(frames[-1]['network'],self.plan()['bytes']);self.assertEqual(frames[-1]['done'],8)
        self.assertEqual(len(result['results']),8);self.assertFalse(list(self.root.rglob('*.part')))
    def test_redirect_not_followed(self):
        self.server.mode='redirect';r=self.run_download(1);self.assertEqual(r['downloaded'],0);self.assertEqual(r['failed'],1);self.assertEqual(len(self.server.requests),1);self.assertFalse(list(self.root.rglob('*.part')))
    def test_429_stops_batch(self):
        self.server.mode='limited';r=self.run_download(4);self.assertEqual(r['downloaded'],0);self.assertGreaterEqual(r['failed'],1);self.assertLessEqual(len(self.server.requests),4);self.assertFalse(list(self.root.rglob('*.part')))
    def test_403_stops_batch(self):
        self.server.mode='denied';r=self.run_download(4);self.assertEqual(r['downloaded'],0);self.assertLessEqual(len(self.server.requests),4);self.assertTrue(any('403' in x['error'] for x in r['errors']))
    def test_cancel_cleans_all_parts(self):
        stop=threading.Event()
        def progress(s):
            self.lines.append(s)
            if s.startswith('DOWNLOAD ') and json.loads(s[9:])['bytes']>0:stop.set()
        with self.assertRaises(d.Cancelled):self.run_download(4,stop,progress)
        self.assertFalse(list(self.root.rglob('*.part')))
        for path in (self.root/'D').rglob('*'):
            if path.is_file():self.assertEqual(path.read_bytes(),self.server.payload)
    def test_global_cooldown(self):
        control=d.TaskControl(threading.Event());control.defer(.12);start=time.monotonic();control.before_request();self.assertGreaterEqual(time.monotonic()-start,.10)
    def test_proxy_fallback(self):
        with patch.object(transport.urllib.request,'getproxies',return_value={'https':'http://proxy:1234'}):
            t=transport.create_transport('https://example.com/r');self.assertIsInstance(t,transport.ProxyTransport);t.close()
        with patch.object(transport.urllib.request,'getproxies',return_value={}):
            t=transport.create_transport('https://example.com/r');self.assertIsInstance(t,transport.DirectTransport);t.close()
    def test_wrong_host_rejected(self):
        t=self.factory(None)
        with self.assertRaises(ValueError):t.open('https://example.com/r/test')
        self.assertFalse(self.server.requests)
    def test_invalid_worker_count(self):
        with self.assertRaises(ValueError):self.run_download(8)
    def test_concurrent_retry_rollback(self):
        st=d.DownloadStats(dict(bytes=200,missing=2),self.lines.append)
        st.emit('a',50,50,True);st.emit('b',70,70,True);st.emit('a',0,force=True)
        f=json.loads(self.lines[-1][9:]);self.assertEqual(f['bytes'],70);self.assertEqual(f['network'],120)
if __name__=='__main__':unittest.main()
