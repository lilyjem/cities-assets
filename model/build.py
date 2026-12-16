"""Blender 后台生成实尺场景。用 -b --factory-startup 运行，避免更改已打开的工程。"""
import bpy, bmesh, math, sys, random, os
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import layout, surface
if not bpy.app.background:
    raise RuntimeError('请使用独立后台进程生成场景')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
random.seed(109)
def folder(name):
    group=bpy.data.collections.new(name)
    scene.collection.children.link(group)
    return group

def mat(name,hexcode,metal=0,rough=.64):
    m=bpy.data.materials.new(name)
    m.diffuse_color=tuple((int(hexcode[i:i+2],16)/255)**2.2 for i in [0,2,4])+(1,)
    shader=m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Metallic'].default_value=metal
    shader.inputs['Roughness'].default_value=rough
    return m

asphalt=mat('沥青','414852')
ground=mat('地面道路','606469')
cement=mat('预应力混凝土','b9b8b0')
edge=mat('浅灰防撞墙','d6d6cb')
paint=mat('热熔标线','f8f5e8')
gold=mat('黄铜','ffbc4d',.58,.28)
steel=mat('拉丝钢','b5bfc6',.62,.33)
dark=mat('深色基座','343f47')
blue=mat('蓝色饰条','2968a8',.2)
grass=mat('草坪','76885a')
soil=mat('绿地','607749')
trees=[mat('常绿乔木'+str(j),c) for j,c in enumerate(('274a38','395e42','4d6d44','637c47','849251'))]
groups=[folder(t) for t in ('01 地面道路','02 延安高架','03 南北转延安','04 延安转南北','05 南北高架','结构 · 独柱墩','PM109 · 盘龙柱','绿化与环境','镜头')]

class Mesh:
    def __init__(self):
        self.v,self.f,self.m,self.idx=[],[],[],[]
    def face(self,f,material):
        if material not in self.m:self.m.append(material)
        self.f.append(f)
        self.idx.append(self.m.index(material))
    def band(self,rings,material,cap=True):
        n=len(rings[0])
        start=len(self.v)
        for r,ring in enumerate(rings):
            off=len(self.v)
            self.v.extend(ring)
            if r:
                for i in range(n):
                    a,b=off+i,off+(i+1)%n
                    self.face((a-n,b-n,b,a),material)
        if cap:
            self.face(tuple(reversed(range(start,start+n))),material)
            self.face(tuple(range(off,off+n)),material)
    def col(self,x,y,levels,m,n=12):
        self.band([[(x+r*cos(i*2*pi/n),y+r*sin(i*2*pi/n),z) for i in range(n)] for z,r in levels],m)
    def tube(self,points,radius,m,n=7):
        rings=[]
        for i,p in enumerate(points):
            tangent=(points[min(len(points)-1,i+1)]-points[max(0,i-1)]).normalized()
            up=Vector((0,0,1)) if abs(tangent.z)<.94 else Vector((1,0,0))
            if i:up=normal
            side=tangent.cross(up).normalized()
            normal=side.cross(tangent).normalized()
            r=radius(i/(len(points)-1)) if callable(radius) else radius
            rings.append([p+r*(cos(2*pi*j/n)*normal+sin(2*pi*j/n)*side) for j in range(n)])
        self.band(rings,m)
    def save(self,name,group):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(self.v,[],self.f)
        for m in self.m:mesh.materials.append(m)
        mesh.polygons.foreach_set('material_index',self.idx)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        obj=bpy.data.objects.new(name,mesh)
        groups[group].objects.link(obj)
        return obj

roads=surface.paths()
def road(k,pts):
    m=Mesh()
    width=surface.width(k)
    w=width/2
    surface_road=k.startswith('G')
    group=0 if surface_road else (1 if k in ('WE','EW') or (k[0] in 'WE' and k[1:] in ('in','out')) else
        4 if k in ('NS','SN') or k[1:] in ('in','out') else 2 if max(z for x,y,z in pts)<=20 else 3)
    normals=[]
    lengths=[0]
    for i,p in enumerate(pts):
        a,b=pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]
        d=math.dist(a[:2],b[:2])
        normals.append(((b[1]-a[1])/d,(a[0]-b[0])/d))
        if i:lengths.append(lengths[-1]+math.dist(pts[i-1],p))
    def strip(profile,material,lo=0,hi=None):
        hi=len(pts) if hi is None else hi
        if hi-lo<2:return
        # 右侧为横断面正方向。
        rings=[]
        for (x,y,z),(dx,dy) in zip(pts[lo:hi],normals[lo:hi]):
            rings.append([(x+u*dx,y+u*dy,z+h) for u,h in profile])
        m.band(rings,material)
    def stripe(a,b,h,t,material,lo=0,hi=None):
        strip([(a,h),(b,h),(b,h+t),(a,h+t)],material,lo,hi)
    # 分支桥面微调顶面，避免重合面闪烁。
    dz=.0012*(1+sorted(roads).index(k))
    stripe(-w,w,-.22,.22+dz,ground if surface_road else asphalt)
    if not surface_road:
        strip([(-w+.2,-.2),(-w+.35,-.48),(-w*.6,-.75),(-w*.52,-1.9),(w*.52,-1.9),
               (w*.6,-.75),(w-.35,-.48),(w-.2,-.2)][::-1],cement)
    lo=next((i for i,d in enumerate(lengths) if d>13),0)
    hi=len(pts)-next((i for i,d in enumerate(reversed(lengths)) if lengths[-1]-d>13),0)
    for side in [-1,1]:
        a=side*(w-.2)
        if not surface_road:
            stripe(a-.2,a+.2,0,.92,edge,lo,hi)
            stripe(a-.22,a+.22,.71,.105,blue,lo,hi)
        a=side*(w-.7)
        stripe(a-.085,a+.085,dz+.012,.015,paint,lo,hi)
    lanes=3 if width>10 else 2
    for j in range(1,lanes):
        a=(2*j/lanes-1)*(w-.66)
        for i,d in enumerate(lengths[:-1]):
            if i>=lo and i<hi-1 and d%9<4.6:
                stripe(a-.085,a+.085,dz+.012,.016,paint,i,i+2)
    return m.save(k,group)
for k,line in roads.items():road(k,line)

m=Mesh()
for x,y,z in surface.piers(roads):
    m.col(x,y,[(-.2,1.25),(.65,1.25),(.9,1.05),(z-4,1.05),(z-2.15,2.05),(z-1.98,2.05)],cement,16)
    m.col(x,y,[(z-1.99,1.5),(z-1.84,1.5)],dark)
m.save('独柱墩与支座',5)

m=Mesh()
m.col(0,0,[(-.15,3.35),(.7,3.35),(1.05,2.65),(1.3,2.5),(28.5,2.5),(30,4.4),(30.15,4.4)],steel,96)
for z in (1.1,1.34,28.18,28.43):
    m.col(0,0,[(z,2.63),(z+.085,2.63)],gold,96)
for z in [8,16,24,32]:
    m.col(0,0,[(z-3.6,2.46),(z-2,5.1),(z-1.86,5.1)],cement,48)
    # 十字盖梁承接双幅桥面。
    angle={8:.426,16:-.25,24:1.43,32:2.30}[z]
    v=Vector((cos(angle),sin(angle),0))
    u=Vector((-v.y,v.x,0))
    m.band([[a*v+b*u+Vector((0,0,z+h)) for a,b in [(-1.6,-r),(1.6,-r),(1.6,r),(-1.6,r)]] for h,r in [(-3.05,5),(-2.19,10),(-1.94,10)]],cement)
m.save('PM109 · 银钢柱与四层盖梁',6)

# 九条分组升腾的浮雕，依曲面布置脊鳞、角、须与爪。
def polar(t,h,r=2.622):return Vector((r*cos(t),r*sin(t),h))
for j in range(9):
    m=Mesh()
    base=1.5+(j//3)*8.15
    angle=j*2*pi/3+(j//3)*.55+.6
    def spine(t):
        return angle+t*2.85+.30*sin(t*3.6*pi),base+2.22*t
    m.tube([polar(*spine(i/100)) for i in range(101)],lambda t:.045+.115*min(1,t*3),gold,10)
    for i in range(12,99,3):
        a,h=spine(i/100)
        m.tube([polar(a-.035,h+.07,2.68),polar(a,h+.135,2.78),polar(a+.038,h+.035,2.68)],.032,gold)
    a,h=spine(1)
    m.tube([polar(a,h),polar(a+.05,h+.24,2.7),polar(a+.17,h+.26,2.76),polar(a+.26,h+.38,2.73)],lambda t:.26-.11*t,gold,10)
    for side in (-1,1):
        # 鼻吻两侧和鹿角的分叉
        s=side*.11
        m.tube([polar(a+.08,h+.315+s,2.85),polar(a+.08,h+.315+s,2.97)],.055,dark)
        m.tube([polar(a-.115,h+.41+.17*side,2.7),polar(a-.13,h+.62+.23*side,2.69)],lambda t:.039-.029*t,gold)
        m.tube([polar(a,h+.26,2.69),polar(a-.13,h+.43+.17*side,2.7),polar(a-.26,h+.36+.25*side,2.61)],lambda t:.068-.055*t,gold)
        m.tube([polar(a+.17+.35*i/24,h+.3+side*(.15+.16*sin(i/5)),2.75) for i in range(25)],.021,gold)
    for frac,side in ((.36,-1),(.42,1),(.79,1),(.85,-1)):
        a,h=spine(frac)
        m.tube([polar(a,h),polar(a+side*.16,h-.18),polar(a+side*.23,h+.12)],.075,gold)
        for n in (-1,0,1):
            m.tube([polar(a+side*.23,h+.12),polar(a+side*(.29+.04*n),h+.27-.09*n)],.029,gold)
    m.save('铜龙浮雕 %02d'%(j+1),6)
# 嵌入游戏的柱身与盖梁，以同一份网格输出，坐标转换为 X 东、Y 上、Z 南。
import struct
with open(ROOT/'model/Pier.bin','wb') as buf:
    objects=list(groups[6].objects)
    buf.write(struct.pack('<i',len(objects)))
    for obj in objects:
        mesh=obj.data
        mesh.calc_loop_triangles()
        buf.write(struct.pack('<ii',len(mesh.vertices),len(mesh.loop_triangles)))
        assert len(mesh.vertices)<65535
        for vert in mesh.vertices:
            x,y,z=vert.co
            buf.write(struct.pack('<fff',x,z,-y))
        for tri in mesh.loop_triangles:
            matid=[steel,gold,cement,dark].index(mesh.materials[tri.material_index])
            buf.write(struct.pack('<BHHH',matid,*tri.vertices))
m=Mesh()
m.col(0,0,[(-.08,1700),(-.05,1700)],grass,80)
m.col(0,0,[(-.03,4.5),(.18,4.5)],dark,64)
m.save('地面与中心岛',7)
# 路外树群和林荫带，仅作环境示意。
m=Mesh()
obstacles={}
for k,line in roads.items():
    for x,y,z in line:
        obstacles.setdefault((int(x//16),int(y//16)),[]).append((x,y,surface.width(k)/2+3.4))
for _ in range(1120):
    cx,cy=random.uniform(-800,720),random.uniform(-520,550)
    for j in range(14):
        x,y=random.gauss(cx,12),random.gauss(cy,12)
        if math.hypot(x,y)<23:continue
        if any((x-a)**2+(y-b)**2<r*r for u in range(-1,2) for v in range(-1,2)
               for a,b,r in obstacles.get((int(x//16)+u,int(y//16)+v),[])):continue
        h=random.uniform(3.3,9.4)
        m.col(x,y,[(0,.19),(.55*h,.16)],dark,5)
        m.col(x,y,[(.28*h,.13*h),(.54*h,.37*h),(.82*h,.29*h),(h,.06*h)],random.choice(trees),8)
m.save('周边绿化示意',7)

scene.world=bpy.data.worlds.new('天光')
sky=scene.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.75,.84,1,1)
sky.inputs[1].default_value=.78
light=bpy.data.lights.new('日光','SUN')
light.energy=3.6
light.angle=.12
sun=bpy.data.objects.new('日光',light)
groups[8].objects.link(sun)
sun.rotation_euler=(.64,-.72,-.3)
scene.render.engine='CYCLES'
scene.cycles.samples=int(os.environ.get('SAMPLES','6'))
scene.cycles.use_denoising=True
scene.cycles.max_bounces=3
scene.render.resolution_percentage=int(os.environ.get('SIZE','100'))
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
def camera(name,pos,target,scale):
    c=bpy.data.cameras.new(name)
    c.type='ORTHO'
    c.ortho_scale=scale
    c.clip_end=4000
    obj=bpy.data.objects.new(name,c)
    groups[8].objects.link(obj)
    obj.location=pos
    obj.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return obj
views={'hub':camera('主视图',(-90,-390,445),(0,0,15),376),
       'layers':camera('侧看四层桥面',(-220,-450,165),(0,0,14),264),
       'plan':camera('全线俯视',(-60,22,1700),(-60,22,0),1430),
       'pier':camera('龙柱近景',(15,-21,4),(0,0,5),13)}
views['pier'].data.type='PERSP'
views['pier'].data.lens=57
scene.camera=views['hub']
scene.render.resolution_x,scene.render.resolution_y=1800,1200
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.region_3d.view_distance=230
            area.spaces.active.clip_end=5000
            area.spaces.active.shading.color_type='MATERIAL'
            area.spaces.active.overlay.show_overlays=False
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'model/Yanan.blend'),compress=True)
for key in os.environ.get('VIEWS','hub plan layers pier').split():
    scene.camera=views[key]
    scene.render.filepath=str(ROOT/f'preview/{key}.png')
    bpy.ops.render.render(write_still=True)
