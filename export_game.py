"""将单座立交的曲线离散成适合一代的有向路段和端点切线。"""
import math
import layout, surface

def half_width(k):
    return 4 if k in layout.TURNS or k.endswith(('split','join')) else 8

def direction(x,z):
    d=math.hypot(x,z)
    return x/d,z/d

def projection(p,a,b):
    dx,dz=b[0]-a[0],b[2]-a[2]
    t=max(0,min(1,((p[0]-a[0])*dx+(p[2]-a[2])*dz)/(dx*dx+dz*dz)))
    return t,p[0]-a[0]-t*dx,p[2]-a[2]-t*dz

def adapt(edges):
    # 以原坐标为共享节点键。只在同层相邻道路和柱心附近施加横向间距约束。
    widths={}
    adj={}
    for name,a,b in edges:
        for p,q in ((a,b),(b,a)):
            widths[p]=max(widths.get(p,0),half_width(name))
            adj.setdefault(p,[]).append(q)
    pos={p:list(p) for p in widths}
    center=(0,0,0)
    pos[center]=center
    checks=[]
    for k,a,b in edges:
        for p in pos:
            if p in (a,b) or math.dist(p,a)>105:continue
            t,x,z=projection(p,a,b)
            if math.hypot(x,z)>34:continue
            if p!=center and abs(p[1]-a[1]-t*(b[1]-a[1]))>5.5:continue
            checks.append((p,a,b,half_width(k)+widths.get(p,3.8)+.45,direction(x,z)))
    for i in range(45):
        if i<30:
            # 平滑相邻控制点的位移，保留原路曲率。
            for p,neighbors in adj.items():
                for j in [0,2]:
                    delta=sum(pos[q][j]-q[j] for q in neighbors)/len(neighbors)
                    pos[p][j]=.6*pos[p][j]+.4*p[j]+.34*delta
        for p,a,b,target,(nx,nz) in checks:
            t,x,z=projection(pos[p],pos[a],pos[b])
            # 保留原来的左右关系，防止迭代中匝道穿过相邻主线。
            d=x*nx+z*nz
            if d>=target:continue
            force=(target-d)/((p!=center)+(1-t)**2+t*t)
            for q,w in ((p,1),(a,t-1),(b,-t)):
                if q!=center:
                    pos[q][0]+=force*w*nx
                    pos[q][2]+=force*w*nz
    def shifted(p):return tuple(round(c,3) for c in pos[p])
    def heading(p,q):
        if len(adj[p])==2:
            q0,q1=adj[p]
            other=q1 if q0==q else q0
            return direction(pos[q][0]-pos[other][0],pos[q][2]-pos[other][2])
        return direction(pos[q][0]-pos[p][0],pos[q][2]-pos[p][2])
    result=[]
    for k,a,b in edges:
        u=heading(a,b)
        v=heading(b,a)
        result.append((k,shifted(a),shifted(b),u,(-v[0],-v[1])))
    return result

def raw_network():
    edges=[]
    for name,line in surface.paths().items():
        step=28 if name in layout.TURNS else 46
        # 按累计里程均分，避免尾段过短。
        ds=[0]
        for a,b in zip(line,line[1:]):
            ds.append(ds[-1]+math.dist(a,b))
        count=math.ceil(ds[-1]/step)
        picks=[min(range(len(ds)),key=lambda j:abs(ds[j]-ds[-1]*i/count)) for i in range(count+1)]
        def pos(i):
            x,y,z=line[i]
            return round(x,3),round(z,3),round(-y,3)
        for i,j in zip(picks,picks[1:]):
            edges.append((name,pos(i),pos(j)))
    return edges

def network():
    return adapt(raw_network())

def encode():
    rows=[]
    for name,a,b,u,v in network():
        road='G' if name.startswith('G') else 'R' if name in layout.TURNS or name.endswith(('split','join')) else 'H'
        rows.append(' '.join([name,road]+[f'{x:.6f}' for x in a+b+u+v]))
    return '\n'.join(rows)+'\n'

if __name__=='__main__':
    edges=network()
    print('节点',len({p for e in edges for p in e[1:3]}),'路段',len(edges))
    (layout.ROOT/'game/Yanan.txt').write_text(encode())
