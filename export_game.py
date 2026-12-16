"""将单座立交的曲线离散成适合一代的有向路段和端点切线。"""
import json,math
import layout,surface

def adapt(edges):
    # 按原路径内的节点序号标注位移。共用节点只调整一次，避免相邻路段脱开。
    paths={}
    nodes=set()
    for name,a,b in edges:
        paths.setdefault(name,[a]).append(b)
        nodes.update((a,b))
    pos={}
    offsets=json.loads((layout.ROOT/'data/placement.json').read_text())
    for name,rows in offsets.items():
        for i,dx,dh,dz in rows:
            p=paths[name][i]
            if p in pos:
                raise ValueError(f'{name}[{i}] 重复调整共享节点')
            pos[p]=tuple(round(v+d,3) for v,d in zip(p,(dx,dh,dz)))
    if pos.keys()!=nodes:
        raise ValueError('原始线位已变化，请重新校对放置节点')

    # 独立资产每段只有一个控制点。令首尾切线相对弦方向反向等角，
    # 两段的偏角和接近节点转角时，接缝两侧切线也就接近连续。
    def angle(a,b):
        return math.atan2(pos[b][2]-pos[a][2],pos[b][0]-pos[a][0])
    result=[]
    for name,path in paths.items():
        directions=[angle(a,b) for a,b in zip(path,path[1:])]
        turns=[math.remainder(b-a,math.tau) for a,b in zip(directions,directions[1:])]
        # 限制曲线相对直弦的最大横移，给相邻护栏和下层桥墩保留空间。
        sag=2 if name in layout.TURNS else .75
        limits=[math.atan(4*sag/math.dist(pos[a],pos[b])) for a,b in zip(path,path[1:])]
        if name in layout.TURNS:
            limits[0]=limits[-1]=math.radians(.8)
        if name.endswith('in') and not name.endswith('join'):
            limits[0]=0
        if name.endswith('out'):
            limits[-1]=0
        bends=[0.]*len(directions)
        # 迭代最小化相邻偏角和的误差，另加 0.25 倍偏角平方抑制反复弯折。
        for _ in range(20):
            for i in range(len(bends)):
                left=turns[i-1]-bends[i-1] if i else 0.
                right=turns[i]-bends[i+1] if i<len(turns) else 0.
                limit=limits[i]
                bends[i]=max(-limit,min(limit,(left+right)/2.25))
        for a,b,theta,bend in zip(path,path[1:],directions,bends):
            u=math.cos(theta-bend),math.sin(theta-bend)
            v=math.cos(theta+bend),math.sin(theta+bend)
            result.append((name,pos[a],pos[b],u,v))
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
