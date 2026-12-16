import unittest,math,struct,io,collections
import export_game,layout

class Game(unittest.TestCase):
    def test_directed_paths_and_connections(self):
        edges=export_game.network()
        graph=collections.defaultdict(list)
        endpoints=collections.Counter()
        for k,a,b,u,v in edges:
            graph[a].append(b)
            endpoints[a]+=1
            endpoints[b]+=1
            self.assertGreater(math.dist(a,b),14,k)
            self.assertLess(math.dist(a,b),92,k)
            for x,z in (u,v):
                self.assertAlmostEqual(math.hypot(x,z),1,places=4)
            self.assertGreater(sum(v1*v2 for v1,v2 in zip(u,(b[0]-a[0],b[2]-a[2]))),0)
        self.assertEqual(sum(n==1 for n in endpoints.values()),16)
        for side in 'WENS':
            todo=[next(a for k,a,b,u,v in edges if k==side+'in')]
            reached=set()
            while todo:
                p=todo.pop()
                if p not in reached:
                    reached.add(p)
                    todo.extend(graph[p])
            exits={k[0] for k,a,b,u,v in edges if k.endswith('out') and not k.startswith('G') and b in reached}
            self.assertEqual(exits,set('WENS')-{side})

    def test_baked_pier(self):
        data=io.BytesIO((layout.ROOT/'model/Pier.bin').read_bytes())
        def read(fmt):
            return struct.unpack(fmt,data.read(struct.calcsize(fmt)))
        self.assertEqual(read('<i'),(10,))
        total=0
        for i in range(10):
            n,t=read('<ii')
            total+=n
            self.assertTrue(0<n<=total<65535)
            vertices=[read('<fff') for _ in range(n)]
            for _ in range(t):
                m,a,b,c=read('<BHHH')
                self.assertLess(max(a,b,c),n)
                self.assertIn(m,(0,1,2,3))
            if i==0:
                self.assertAlmostEqual(max(p[1] for p in vertices),30.15,places=2)
        self.assertEqual(data.read(),b'')

class Spacing(unittest.TestCase):
    def test_neighboring_nodes_have_room(self):
        edges=export_game.network()
        nodes={}
        for name,a,b,_,_ in edges:
            w=4 if name in layout.TURNS or name.endswith(('split','join')) else 8
            for p in (a,b):
                nodes[p]=max(nodes.get(p,0),w)
        for p in nodes:
            for name,a,b,_,_ in edges:
                if p in (a,b): continue
                dx,dz=b[0]-a[0],b[2]-a[2]
                t=max(0,min(1,((p[0]-a[0])*dx+(p[2]-a[2])*dz)/(dx*dx+dz*dz)))
                if abs(p[1]-a[1]-(b[1]-a[1])*t)<4:
                    gap=math.hypot(p[0]-a[0]-t*dx,p[2]-a[2]-t*dz)
                    w=4 if name in layout.TURNS or name.endswith(('split','join')) else 8
                    self.assertGreater(gap,nodes[p]+w,(name,p,a,b))

    def test_pier_clearance_and_split_angles(self):
        edges=export_game.network()
        headings=collections.defaultdict(list)
        for name,a,b,u,v in edges:
            headings[a].append(u)
            headings[b].append((-v[0],-v[1]))
            width=4 if name in layout.TURNS or name.endswith(('split','join')) else 8
            for i in range(21):
                t=i/20
                self.assertGreater(math.hypot(a[0]*(1-t)+b[0]*t,a[2]*(1-t)+b[2]*t),width+2.5,name)
        for p,values in headings.items():
            for i,u in enumerate(values):
                for v in values[i+1:]:
                    self.assertLess(u[0]*v[0]+u[1]*v[1],math.cos(math.radians(14)),p)

    def test_no_lane_swaps_after_adjustment(self):
        paths={}
        for k,a,b,_,_ in export_game.network():
            paths.setdefault(k,[(a[0],-a[2],a[1])]).append((b[0],-b[2],b[1]))
        for a,b,gap in layout.crossings(paths):
            self.assertGreaterEqual(gap,6,(a,b,gap))
