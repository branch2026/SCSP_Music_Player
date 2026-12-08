"""Bounded Unity 6000 SerializedFile v22 object/type-tree research; no runtime claims.
Read-only, fail closed on unsupported layouts. References are serialized PPtrs, not runtime values.
"""
import struct, collections

# Stable common string offsets used by the observed v22 files. Unknown offsets retain their identity.
COMMON={49:'Array',55:'Base',76:'bool',81:'char',106:'data',117:'double',155:'first',161:'float',222:'int',231:'long long',241:'map',263:'MonoBehaviour',277:'MonoScript',307:'m_EditorClassIdentifier',349:'m_Enabled',374:'m_GameObject',427:'m_Name',490:'m_Script',543:'pair',548:'PPtr<Component>',564:'PPtr<GameObject>',581:'PPtr<Material>',596:'PPtr<MonoBehaviour>',616:'PPtr<MonoScript>',633:'PPtr<Object>',659:'PPtr<Sprite>',672:'PPtr<TextAsset>',688:'PPtr<Texture>',702:'PPtr<Texture2D>',718:'PPtr<Transform>',778:'second',789:'short',795:'size',800:'SInt16',807:'SInt32',814:'SInt64',821:'SInt8',840:'string',894:'TypelessData',907:'UInt16',914:'UInt32',921:'UInt64',928:'UInt8',934:'unsigned int',947:'unsigned long long',966:'unsigned short',981:'vector',1152:'FileSize'}
NUM={'bool':'B','char':'B','UInt8':'B','SInt8':'b','short':'h','SInt16':'h','UInt16':'H','unsigned short':'H','int':'i','SInt32':'i','UInt32':'I','unsigned int':'I','SInt64':'q','long long':'q','UInt64':'Q','unsigned long long':'Q','FileSize':'Q','float':'f','double':'d'}
LIMIT=128*1024*1024
class Reader:
    def __init__(self,b,p=0,end=None):self.b=b;self.p=p;self.end=len(b) if end is None else end
    def take(self,n):
        if n<0 or self.p+n>self.end:raise ValueError('serialized bounds')
        v=self.b[self.p:self.p+n];self.p+=n;return v
    def read(self,f):return struct.unpack('<'+f,self.take(struct.calcsize('<'+f)))
    def i(self):return self.read('i')[0]
    def count(self,limit=100000):
        n=self.i()
        if not 0<=n<=limit:raise ValueError('serialized count limit')
        return n
    def cstr(self):
        j=self.b.find(b'\0',self.p,min(self.end,self.p+8192))
        if j<0:raise ValueError('unterminated metadata string')
        return self.take(j-self.p+1)[:-1].decode('utf-8')
    def align(self):self.take((-self.p)%4)

def parse(b):
    if len(b)<48 or len(b)>LIMIT or struct.unpack_from('>I',b,8)[0]!=22 or b[16]!=0:raise ValueError('only little endian SerializedFile v22 supported')
    meta,total,off,unknown=struct.unpack_from('>IQQQ',b,20)
    if total!=len(b) or not 48<=48+meta<=off<=len(b):raise ValueError('serialized header bounds')
    r=Reader(b,48,48+meta);version=r.cstr();platform,tree=r.read('iB')
    if tree!=1:raise ValueError('type tree absent')
    types=[]
    for _ in range(r.count(1024)):
        cl,strip,script=r.read('iBh')
        if cl==114:r.take(16)
        r.take(16);n=r.count(20000);s=r.count(4*1024*1024);raw=r.take(n*32);strings=r.take(s)
        def name(x):
            if x&0x80000000:return COMMON.get(x&0x7fffffff,'common:'+str(x&0x7fffffff))
            if x>=len(strings):raise ValueError('type tree string offset')
            end=strings.find(b'\0',x)
            if end<0:raise ValueError('type tree string termination')
            return strings[x:end].decode('utf-8')
        nodes=[]
        for v,level,flags,t,nm,size,idx,meta_flag,ref in struct.iter_unpack('<HBBIIiiiQ',raw):
            node=dict(type=name(t),name=name(nm),size=size,align=bool(meta_flag&0x4000),children=[])
            if not nodes and level!=0 or nodes and not 0<level<=len(stack):raise ValueError('type tree depth')
            if not nodes:root=node;stack=[node]
            else:
                stack=stack[:level];stack[-1]['children'].append(node);stack.append(node)
            nodes.append(node)
        if not nodes:raise ValueError('empty type tree')
        deps=r.count(100000);r.take(deps*4);types.append((cl,root))
    objects=[];seen=set()
    for _ in range(r.count()):
        r.align();pid,start,size,tid=r.read('qQIi');start+=off
        if pid in seen or not 0<=tid<len(types) or start<off or start+size>len(b):raise ValueError('object bounds/identity')
        seen.add(pid);objects.append(dict(path_id=str(pid),offset=start,size=size,type_id=tid,class_id=types[tid][0]))
    spans=sorted((o['offset'],o['offset']+o['size']) for o in objects)
    if any(a[1]>b[0] for a,b in zip(spans,spans[1:])):raise ValueError('overlapping objects')
    # External file table; ref types and user metadata beyond this are not required for local refs.
    for _ in range(r.count()):r.take(4);r.align();r.take(8)
    externals=[]
    for _ in range(r.count()):
        asset=r.cstr();guid=r.take(16).hex();kind=r.i();path=r.cstr();externals.append(dict(asset=asset,guid=guid,type=kind,path=path))
    return version,types,objects,externals

def fields(b,obj,root):
    r=Reader(b,obj['offset'],obj['offset']+obj['size']); refs=[];values={};steps=0
    def walk(n,path,depth=0):
        nonlocal steps
        steps+=1
        if steps>200000 or depth>64:raise ValueError('field traversal limit')
        t=n['type'];kids=n['children'];pos=r.p
        if t.startswith('PPtr<') and len(kids)==2 and [k['name'] for k in kids]==['m_FileID','m_PathID'] and [k['size'] for k in kids]==[4,8]:
            file_id,pid=r.read('iq');refs.append(dict(field=path,file_id=file_id,path_id=str(pid),offset=pos-obj['offset'],target_type=t));v=None
        elif t=='string':
            v=r.take(r.count(LIMIT)).decode('utf-8');r.align()
            if len(v)<=4096:values[path]=v
        elif t=='TypelessData':r.take(r.count(LIMIT));v=None
        elif t=='Array':
            if len(kids)!=2:raise ValueError('unsupported array tree')
            count=r.count(2_000_000);child=kids[1]
            if child['type'] in ('char','UInt8','SInt8') and not child['children']:r.take(count)
            else:
                if count>100000:raise ValueError('array item limit')
                for i in range(count):walk(child,path+'['+str(i)+']',depth+1)
            v=None
        elif not kids and t in NUM:
            v=r.read(NUM[t])[0]
            if n['name'] in ('m_Width','m_Height','m_TextureFormat','m_CompleteImageSize','m_MipCount') or path in ('m_StreamData.offset','m_StreamData.size'):values[path]=v
        elif kids:
            for child in kids:walk(child,path+'.'+child['name'] if path else child['name'],depth+1)
            v=None
        elif n['size']>=0:r.take(n['size']);v=None
        else:raise ValueError('unknown variable field '+t)
        if n['align']:r.align()
        return v
    walk(root,'')
    if r.p!=r.end:raise ValueError(f'object size mismatch {r.p-obj["offset"]}/{obj["size"]}')
    return values,refs

def inspect(b):
    version,types,objects,external=parse(b);records=[]
    for o in objects:
        rec=dict(o);records.append(rec)
        try:
            values,refs=fields(b,o,types[o['type_id']][1]);rec.update(status='parsed_exact_size',name=values.get('m_Name'),values=values,references=refs)
        except (ValueError,UnicodeError,struct.error) as e:rec.update(status='unsupported_fields',error=str(e))
    local={o['path_id']:o for o in records}
    for o in records:
        for ref in o.get('references',[]):
            if ref['path_id']=='0':ref['resolution']='null'
            elif ref['file_id']==0:
                target=local.get(ref['path_id']);ref['resolution']='local' if target else 'unresolved_local'
                if target:ref.update(target_class=target['class_id'],target_name=target.get('name'))
            elif 0<ref['file_id']<=len(external):ref.update(resolution='external_file',external_path=external[ref['file_id']-1]['path'])
            else:ref['resolution']='unresolved_external'
    return dict(unity_version=version,objects=records,external_files=external,classes=dict(collections.Counter(str(o['class_id']) for o in objects)),status_counts=dict(collections.Counter(o['status'] for o in records)),scope='serialized object fields and PPtrs; no runtime bindings or texture rendering')
