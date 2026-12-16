"""延安东路立交的定点设计。坐标轴为东、北、上，单位均为米。"""
from pathlib import Path
import json, math, itertools

ROOT=Path(__file__).resolve().parent
CENTER=(121.464669,31.226303)
AXES=('WE','EW','NS','SN')
TURNS=('NE','SW','NW','SE','WN','ES','WS','EN')

def trim(line,distance):
    a,b=line[-2:]
    line[-1]=tuple(x+(y-x)*distance/math.dist(a,b) for x,y in zip(a,b))

def profile(name,length,d):
    if name.startswith('G'): return 0
    if name in ('WE','EW'): return 8
    if name in ('NS','SN'): return min(32,20+.04*min(d,length-d))
    if name in TURNS: return 16 if name[0] in 'NS' else 24
    base=20 if name[0] in 'NS' else 8
    if name.endswith('split'):
        return base+((16 if base==20 else 24)-base)*d/length
    if name.endswith('join'):
        return base+((24 if base==20 else 16)-base)*(1-d/length)
    return base

def build():
    source=json.loads((ROOT/'data/survey.json').read_text())
    lat=math.radians(CENTER[1])
    c=1-.00669437999*math.sin(lat)**2
    east=math.pi/180*6378137*math.cos(lat)/c**.5
    north=math.pi/180*6335439.327/c**1.5
    planar={k:[(round((x-CENTER[0])*east,3),round((y-CENTER[1])*north,3))
               for x,y in pts] for k,pts in source.items()}
    # 截止于最后一处分合流外侧，保留接路端。
    trim(planar['Wout'],80)
    trim(planar['Nout'],75)
    corners=[planar['G'+a+'in'][-1] for a in 'WSEN']
    for i,name in enumerate('ABCD'):
        planar['G'+name]=[corners[i],corners[(i+1)%4]]
    result={}
    for k,line in planar.items():
        ds=[0]+list(itertools.accumulate(math.dist(a,b) for a,b in zip(line,line[1:])))
        result[k]=[(x,y,round(profile(k,ds[-1],d),4)) for (x,y),d in zip(line,ds)]
    return result

def crossings(routes):
    def cross(x,y,u,v):
        return x*v-y*u
    hits=[]
    for (u,p),(v,q) in itertools.combinations(routes.items(),2):
        for (x,y,z),(X,Y,Z) in zip(p,p[1:]):
            for (a,b,h),(A,B,H) in zip(q,q[1:]):
                det=cross(X-x,Y-y,A-a,B-b)
                if abs(det)<1e-8: continue
                t=cross(a-x,b-y,A-a,B-b)/det
                s=cross(a-x,b-y,X-x,Y-y)/det
                if 1e-8<t<1-1e-8 and 1e-8<s<1-1e-8:
                    hits.append((u,v,abs(z+(Z-z)*t-h-(H-h)*s)))
    return hits

if __name__=='__main__':
    routes=build()
    points=sum(routes.values(),[])
    for axis in range(3):
        values=[p[axis] for p in points]
        print(min(values),max(values),max(values)-min(values))
    hits=crossings(routes)
    print('交叉数量',len(hits),'最小层差',min(hits,key=lambda h:h[2]))
    print('最大纵坡',max((abs(a[2]-b[2])/math.dist(a[:2],b[:2]),k) for k,line in routes.items() for a,b in zip(line,line[1:])))
