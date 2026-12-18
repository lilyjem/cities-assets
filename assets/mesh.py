"""从自制的龙柱网格生成游戏用的近景与远景版本。在 Blender 后台执行。"""
from pathlib import Path
import bpy,struct,math
from mathutils import Vector
root=Path(__file__).resolve().parent
if not bpy.app.background: raise RuntimeError('请用后台模式')
bpy.ops.wm.read_factory_settings(use_empty=True)
with open(root.parent/'model/Pier.bin','rb') as source:
    def read(fmt):
        return struct.unpack(fmt,source.read(struct.calcsize(fmt)))
    parts=[]
    for part in range(read('<i')[0]):
        n,t=read('<ii')
        pos=[read('<fff') for i in range(n)]
        faces=[read('<BHHH') for i in range(t)]
        mesh=bpy.data.meshes.new('纹饰' if part else '柱身')
        mesh.from_pydata(pos,[],[face[1:] for face in faces])
        for i in range(4):mesh.materials.append(bpy.data.materials.new(str(i)))
        mesh.polygons.foreach_set('material_index',[face[0] for face in faces])
        obj=bpy.data.objects.new(mesh.name,mesh)
        bpy.context.scene.collection.objects.link(obj)
        parts.append(obj)

for lod in (False,True):
    vertices=[]
    indices=[]
    for i,obj in enumerate(parts[:1] if lod else parts):
        op=obj.modifiers.new('简化','DECIMATE')
        op.ratio=.055 if lod else (.35 if i==0 else .15)
        op.use_collapse_triangulate=True
        dg=bpy.context.evaluated_depsgraph_get()
        mesh=obj.evaluated_get(dg).data
        mesh.calc_loop_triangles()
        lookup={}
        for tri in mesh.loop_triangles:
            if tri.area<1e-9:continue
            for idx in tri.vertices:
                key=(idx,tri.material_index)
                if key not in lookup:
                    v=mesh.vertices[idx]
                    n=v.normal.normalized()
                    if n.length<.9:n=tri.normal
                    tangent=n.orthogonal().normalized()
                    lookup[key]=len(vertices)
                    vertices.append((*v.co,*n,*tangent,tri.material_index))
                indices.append(lookup[key])
        obj.modifiers.remove(op)
    assert 0<len(vertices)<(4062 if lod else 65535)
    with open(root/('lod.bin' if lod else 'pier.bin'),'wb') as out:
        out.write(struct.pack('<ii',len(vertices),len(indices)))
        for v in vertices:out.write(struct.pack('<9fB',*v))
        for i in indices:out.write(struct.pack('<H',i))
    print('远景' if lod else '近景',len(vertices),len(indices)//3)

# 四列分别对应钢材、铜纹、混凝土、深色细部，远近网格共用同一组调色板。
def palette(name,colors):
    image=bpy.data.images.new(name,width=64,height=64,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels=[v/255 for _ in range(64) for color in colors for _ in range(16) for v in (*color,255)]
    image.filepath_raw=str(root/(name+'.png'))
    image.file_format='PNG'
    image.save()
# 游戏导入器反转 XYS 蓝通道与 ACI 红绿通道：XYS.B=255-反光，ACI=(255-不透明度, 255-改色遮罩, 自发光)。
palette('diffuse',[(179,190,199),(240,170,57),(176,174,168),(42,48,52)])
palette('surface',[(128,128,255-s) for s in (95,160,24,38)])
palette('mask',[(0,255,0)]*4)
