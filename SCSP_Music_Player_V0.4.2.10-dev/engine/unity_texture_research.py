"""Read-only previews of observed streamed Unity RGBA32/BC7 single-mip textures.
No sprite cropping, no automatic cover association. Unsupported formats are reported.
"""
import io, struct, hashlib
from PIL import Image

def preview(obj,nodes):
    v=obj['values'];w,h=v['m_Width'],v['m_Height'];fmt=v['m_TextureFormat'];n=v.get('m_MipCount')
    if not (0<w<=4096 and 0<h<=4096 and w*h<=16_000_000 and n==1):raise ValueError('unsupported texture dimensions/mip count')
    path=v['m_StreamData.path'].rsplit('/',1)[-1];offset=v['m_StreamData.offset'];size=v['m_StreamData.size']
    matches=[b for node,b in nodes if node['name']==path]
    if len(matches)!=1 or offset<0 or size<=0 or offset+size>len(matches[0]):raise ValueError('texture stream bounds/identity')
    raw=matches[0][offset:offset+size]
    if fmt==4 and size==w*h*4:
        im=Image.frombytes('RGBA',(w,h),raw)
    elif fmt==25 and size==((w+3)//4)*((h+3)//4)*16:
        # DDS DX10, BC7_UNORM 98. Single 2D texture, no mip chain.
        dds=b'DDS '+struct.pack('<7I',124,0x81007,h,w,size,0,1)+b'\0'*44+struct.pack('<II4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+struct.pack('<5I',98,3,0,1,0)
        with Image.open(io.BytesIO(dds+raw)) as src:im=src.convert('RGBA')
    else:raise ValueError('unsupported texture format or byte count '+str(fmt))
    return im.transpose(Image.Transpose.FLIP_TOP_BOTTOM),hashlib.sha256(raw).hexdigest()
