"""从最终文件独立读取，不调用写包代码。"""
import hashlib,io,math,struct,unittest,os,collections,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DIST=ROOT/'dist'

class Reader(io.BytesIO):
    def val(self,fmt):
        data=struct.unpack('<'+fmt,self.read(struct.calcsize('<'+fmt)))
        return data[0] if len(data)==1 else data
    def text(self):
        n=0
        for shift in range(0,35,7):
            b=self.val('B')
            n|=(b&127)<<shift
            if b<128:
                return self.read(n).decode('utf8')
        raise ValueError('字符串长度编码异常')
    def header(self):
        if self.val('?'): return None
        return self.text().split(',')[0]
    def array(self,fmt):
        return [self.val(fmt) for _ in range(self.val('i'))]

def package(path):
    r=Reader(path.read_bytes())
    assert r.read(6)==b'CRAP\r\0'
    name=r.text()
    assert r.text()==''
    r.val('I')
    assert r.text()==name
    n,start=r.val('iq')
    table=[(r.text(),r.text(),*r.val('iqq')) for _ in range(n)]
    assert r.tell()==start
    entries={}
    for key,digest,kind,pos,size in table:
        assert r.tell()==start+pos
        data=r.read(size)
        assert len(data)==size and hashlib.md5(data).hexdigest()==digest
        assert key not in entries and kind in (1,2,3,4,80,103)
        assert b'System.Private.CoreLib' not in data and b'Yanan109.dll' not in data
        entries[key]=(kind,digest,data)
    assert not r.read()
    return name,entries

def read_paths(r):
    result=[]
    for _ in range(r.val('i')):
        road=r.text()
        a,b=r.array('fff')
        target,=r.array('fff')
        invert,snap=r.val('?f')
        assert not invert and abs(snap-.1)<1e-6
        assert r.array('?')==[False,False] and r.array('i')==[0,0] and r.array('?')==[False,False]
        assert r.val('??')==(False,False)
        result.append((road,a,b,target))
    return result

def unpack_object(data):
    r=Reader(data)
    assert r.header()=='UnityEngine.GameObject'
    name=r.text()
    assert r.text()=='Untagged'
    r.val('i?')
    fields={}
    for _ in range(r.val('i')):
        t=r.header()
        f=fields[t]={}
        if t=='UnityEngine.Transform':
            assert r.val('10f')==(0,0,0,0,0,0,1,1,1,1)
        elif t=='UnityEngine.MeshRenderer':
            f['material']=[r.text() for _ in range(r.val('i'))]
        elif t=='UnityEngine.MeshFilter':
            f['mesh']=r.text()
        else:
            for _ in range(r.val('i')):
                typ=r.header()
                k=r.text()
                if typ=='BuildingInfo+PathInfo[]': value=read_paths(r)
                elif typ=='BuildingInfo+Prop[]':
                    value=[(r.text(),r.text(),r.val('ffffi?')) for _ in range(r.val('i'))]
                elif typ=='ColossalFramework.UI.UITextureAtlas':
                    r.text()
                    assert r.read(r.val('i')).startswith(b'\x89PNG')
                    r.text()
                    r.val('i')
                    value=[(r.val('ffff'),r.text()) for _ in range(r.val('i'))]
                elif typ in ('System.String','ItemClass','BuildingInfoGen','PropInfoGen','UnityEngine.GameObject'): value=r.text()
                elif typ=='System.Boolean':value=r.val('?')
                elif typ=='System.Single':value=r.val('f')
                else:value=r.val('i')
                f[k]=value
    assert not r.read()
    return name,fields

def asset_paths(filename):
    stem,entries=package(DIST/filename)
    _,components=unpack_object(entries[stem+'_Data'][2])
    return components['BuildingInfo']['m_paths']

def quadratic(a,b,c,t):
    return tuple((1-t)**2*x+2*t*(1-t)*z+t*t*y for x,y,z in zip(a,b,c))

@unittest.skipUnless(os.getenv('CHECK_CRP') or (DIST/'PM109.crp').exists(),'先运行 assets/build.sh')
class Asset(unittest.TestCase):
    def test_vanilla(self): self.check_asset('PM109Roads',False)
    def test_with_pier(self): self.check_asset('PM109',True)

    def test_support_clearance(self):
        # 按原版高架节点可能生成桥墩的位置检查，宽度含路肩，另留 4 米墩身半径。
        for filename in ('PM109.crp','PM109Roads.crp'):
            with self.subTest(filename=filename):
                roads=asset_paths(filename)
                supports={p for kind,a,b,c in roads if kind!='Oneway Road' for p in (a,b)}
                conflicts=set()
                for kind,a,b,c in roads:
                    margin=4+(4 if kind=='HighwayRampElevated' else 8)
                    # 二次曲线分段投影，额外计入弧线相对弦的最大偏差。
                    n=16
                    margin+=math.hypot(a[0]-2*c[0]+b[0],a[2]-2*c[2]+b[2])/(4*n*n)
                    nearby=[p for p in supports if p[1]-min(a[1],b[1])>=4 and
                            all(min(a[i],b[i],c[i])-margin<=p[i]<=max(a[i],b[i],c[i])+margin for i in (0,2))]
                    prev=a
                    for i in range(1,n+1):
                        cur=quadratic(a,b,c,i/n)
                        dx,dh,dz=(y-x for x,y in zip(prev,cur))
                        for p in nearby:
                            x,h,z=(u-v for u,v in zip(p,prev))
                            r=max(0,min(1,(x*dx+z*dz)/(dx*dx+dz*dz)))
                            if h-r*dh>=4 and math.hypot(x-r*dx,z-r*dz)<margin:
                                conflicts.add(p)
                        prev=cur
                self.assertEqual(len(conflicts),0,f'{len(conflicts)} 个桥墩候选点侵入下层道路预留范围，示例 {sorted(conflicts)[:2]}')

    def test_fork_and_end_clearance(self):
        for file in ('PM109.crp','PM109Roads.crp'):
            arms=collections.defaultdict(list)
            for kind,a,b,c in asset_paths(file):
                if kind=='Oneway Road':continue
                width=4 if kind=='HighwayRampElevated' else 8
                arms[a].append((b,c,width))
                arms[b].append((a,c,width))
            ends=[p for p in arms if len(arms[p])==1]
            self.assertEqual(len(ends),8)
            for p in ends:
                nearest=min(math.dist(p,q) for q in ends if q!=p)
                self.assertAlmostEqual(nearest,28,delta=.01)
            forks=[p for p in arms if len(arms[p])==3]
            self.assertEqual(len(forks),16)
            for p in forks:
                for (a,c,w),(b,d,v) in itertools.combinations(arms[p],2):
                    # 一代按内侧边线交点裁切岔口，交点之后需保留一段完整桥面。
                    self.assertEqual(p[1],a[1],p)
                    self.assertEqual(p[1],b[1],p)
                    cosine=sum((c[i]-p[i])*(d[i]-p[i]) for i in (0,2))/(math.dist(c,p)*math.dist(d,p))
                    if cosine<=0:continue
                    self.assertLess(cosine,math.cos(math.radians(30)),p)
                    span=min(math.dist(p,a),math.dist(p,b))
                    pa=quadratic(p,a,c,(span-9)/math.dist(p,a))
                    pb=quadratic(p,b,d,(span-9)/math.dist(p,b))
                    gap=math.dist(pa,pb)
                    self.assertGreater(gap,w+v+2,p)

    def test_separate_decks(self):
        # 非共节点的路段，在桥面高差不足 6 米处，路肩以外另留 1 米。
        # 以控制点和两端的包围盒剔除远处路段，再按约 1 米间距采样。
        decks=[]
        for kind,a,b,c in asset_paths('PM109.crp'):
            width=4 if kind=='HighwayRampElevated' else 8
            n=math.ceil(math.dist(a,c)+math.dist(c,b))
            curve=[quadratic(a,b,c,i/n) for i in range(n+1)]
            bounds=[(min(v),max(v)) for v in zip(a,b,c)]
            for ends,other,box,w in decks:
                if a in ends or b in ends:continue
                margin=width+w+1
                if any(max(lo,l)-min(hi,r)>d for ((lo,hi),(l,r),d) in zip(bounds,box,(margin,6,margin))):
                    continue
                for x,h,z in curve:
                    for px,ph,pz in other:
                        if abs(h-ph)<6 and math.hypot(x-px,z-pz)<margin:
                            self.fail(f'桥面间距不足，位置 {(x,h,z)} 与 {(px,ph,pz)}')
            decks.append(((a,b),curve,bounds,width))

    def test_sampled_curves(self):
        # 用二次曲线近似检查目标点，游戏实际成形仍需验收。
        import layout
        roads=asset_paths('PM109.crp')
        self.assertEqual(roads,asset_paths('PM109Roads.crp'))
        rows=(ROOT/'game/Yanan.txt').read_text().splitlines()
        paths={}
        for row,(kind,a,b,c) in zip(rows,roads):
            path=paths.setdefault(row.split()[0],[(a[0],a[2],a[1])])
            for j in range(1,9):
                x,h,y=quadratic(a,b,c,j/8)
                px,py,ph=path[-1]
                self.assertLess(abs(h-ph)/math.hypot(x-px,y-py),.07,row)
                self.assertGreater(math.hypot(x,y),2.5+(4 if kind=='HighwayRampElevated' else 8))
                path.append((x,y,h))
        crossings=layout.crossings(paths)
        self.assertGreater(len(crossings),24)
        self.assertGreaterEqual(min(gap for _,_,gap in crossings),6)

    def check_asset(self,stem,pier):
        package_name,entries=package(DIST/(stem+'.crp'))
        self.assertEqual(stem,package_name)
        self.assertEqual(entries[stem][0],103)
        self.assertIn(entries[stem+'_Data'][1].encode(),entries[stem][2])
        name,components=unpack_object(entries[stem+'_Data'][2])
        self.assertEqual(name,stem+'_Data')
        self.assertIn('IntersectionAI',components)
        f=components['BuildingInfo']
        self.assertEqual(f['m_UICategory'],'RoadsIntersection')
        self.assertEqual((f['m_cellWidth'],f['m_cellLength']),(0,0))
        self.assertEqual(f['m_placementMode'],3)
        self.assertIn(f['m_Thumbnail'],[s for region,s in f['m_Atlas']])
        assets={md5:data for kind,md5,data in entries.values()}
        self.assertEqual(Reader(assets[f['m_generatedInfo']]).header(),'BuildingInfoGen')
        if not pier:
            self.assertFalse(f.get('m_props'))
            self.assertFalse(any(kind in (2,4) for kind,_,_ in entries.values()))
        else:
            (ref,tree,prop),=f['m_props']
            self.assertEqual(ref,stem+'.PM109Pier_Data')
            self.assertEqual(prop,(0,0,0,0,100,False))
            self.assertIn(entries['PM109Pier_Data'][1].encode(),entries['PM109Pier'][2])
            _,model=unpack_object(entries['PM109Pier_Data'][2])
            self.assertEqual(Reader(assets[model['PropInfo']['m_generatedInfo']]).header(),'PropInfoGen')
            _,lod=unpack_object(assets[model['PropInfo']['m_lodObject']])
            for obj in (model,lod):
                mesh=Reader(assets[obj['UnityEngine.MeshFilter']['mesh']])
                self.assertEqual(mesh.header(),'UnityEngine.Mesh')
                mesh.text()
                vs=mesh.array('fff')
                self.assertGreater(max(y for x,y,z in vs),29)
                self.assertLess(len(vs),4062 if obj==lod else 65535)
                for fmt in ['ffff','ff','fff','ffff']:
                    self.assertEqual(len(mesh.array(fmt)),len(vs))
                self.assertEqual(mesh.val('iii'),(0,0,1))
                tris=mesh.array('i')
                self.assertTrue(min(tris)>=0 and max(tris)<len(vs) and len(tris)%3==0)
                self.assertEqual(mesh.read(),b'')
                mat,=obj['UnityEngine.MeshRenderer']['material']
                self.assertEqual(Reader(assets[mat]).header(),'UnityEngine.Material')
        paths=f['m_paths']
        lines=(ROOT/'game/Yanan.txt').read_text().splitlines()
        self.assertEqual(len(paths),318)
        self.assertEqual(len(lines),len(paths))
        graph=collections.defaultdict(list)
        points=set()
        for row,(road,a,b,c) in zip(lines,paths):
            k,kind,*v=row.split()
            self.assertEqual(road,{'G':'Oneway Road','R':'HighwayRampElevated','H':'Highway Elevated'}[kind])
            for x,y,z in (a,b):
                for val in (x,y,-z):self.assertAlmostEqual(val,float(v.pop(0)),places=3)
            points.update((a,b))
            self.assertLess(max(math.dist(a,c),math.dist(b,c)),.85*math.dist(a,b))
            if kind!='G':graph[a].append(b)
        self.assertEqual(len(points),314)
        starts=set(graph)-set(itertools.chain(*graph.values()))
        ends=set(itertools.chain(*graph.values()))-set(graph)
        self.assertEqual((len(starts),len(ends)),(4,4))
        for start in starts:
            seen=set()
            todo=[start]
            while todo:
                p=todo.pop()
                if p not in seen:
                    seen.add(p)
                    todo.extend(graph[p])
            self.assertEqual(len(ends&seen),3)
