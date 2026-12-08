import unittest,struct,tempfile,threading
from pathlib import Path
from unittest.mock import patch
from unity_object_research import parse,fields,Reader
from unity_texture_research import preview
import bgm_public_cover_research as research
class ResearchTests(unittest.TestCase):
    def test_reader_bounds(self):
        with self.assertRaises(ValueError):Reader(b'1').take(2)
    def test_bad_header(self):
        with self.assertRaises(ValueError):parse(b'\0'*64)
    def test_exact_pptr(self):
        def n(t,name,size,kids=[]):return dict(type=t,name=name,size=size,align=False,children=kids)
        root=n('Base','Base',12,[n('PPtr<Texture2D>','m_Texture',12,[n('int','m_FileID',4),n('SInt64','m_PathID',8)])]);obj=dict(offset=0,size=12)
        _,r=fields(struct.pack('<iq',0,-123),obj,root);self.assertEqual(r[0]['path_id'],'-123');self.assertEqual(r[0]['field'],'m_Texture')
        with self.assertRaises(ValueError):fields(b'\0'*13,dict(offset=0,size=13),root)
    def test_preview_rgba_orientation(self):
        raw=bytes([255,0,0,255,0,255,0,255]);obj=dict(values={'m_Width':1,'m_Height':2,'m_TextureFormat':4,'m_MipCount':1,'m_StreamData.path':'a.resS','m_StreamData.offset':0,'m_StreamData.size':8});im,_=preview(obj,[({'name':'a.resS'},raw)]);self.assertEqual(im.getpixel((0,0)),(0,255,0,255))
        with self.assertRaises(ValueError):preview(obj,[({'name':'a.resS'},raw[:-1])])
    def test_preview_bc7(self):
        obj=dict(values={'m_Width':4,'m_Height':4,'m_TextureFormat':25,'m_MipCount':1,'m_StreamData.path':'a.resS','m_StreamData.offset':0,'m_StreamData.size':16});im,_=preview(obj,[({'name':'a.resS'},bytes([64])+b'\0'*15)]);self.assertEqual(im.size,(4,4))
    def test_priority(self):
        rows=[dict(entry=dict(type=t,name=t)) for t in ('png','spriteatlas','prefab')];self.assertEqual([r['entry']['type'] for r in sorted(rows,key=research.priority)],['prefab','spriteatlas','png'])
    def test_continue_size_failure_stop_network(self):
        entries=[dict(entry=dict(type='prefab',name=str(i),file=str(i),size=10)) for i in range(4)];calls=[]
        def execute(q,*a,**k):
            e=q['rows'][0]['entry'];i=int(e['name']);calls.append(i)
            error={0:'文件大小不符',2:'HTTP 429，停止该资源'}.get(i)
            status='failed' if error else 'downloaded';row=dict(name=e['name'],file=e['file'],status=status,error=error)
            return dict(downloaded=int(not error),results=[row],errors=[row] if error else [])
        with tempfile.TemporaryDirectory() as tmp,patch.object(research,'state',return_value='missing'):
            r=research.acquire(dict(rows=entries),Path(tmp)/'samples',[],lambda _:None,threading.Event(),execute=execute)
        self.assertEqual(calls,[0,1,2]);self.assertEqual((r['downloaded'],r['failed'],r['remaining']),(1,2,1));self.assertEqual(r['stop_reason'],'network_or_other_failure')
    def test_history_roots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'b'/'samples'/'D').mkdir(parents=True);(root/'a'/'samples'/'D').mkdir(parents=True);(root/'c').mkdir();self.assertEqual(research.history_roots(root),[root/'b'/'samples',root/'a'/'samples'])
    def test_preflight(self):research.preflight()
