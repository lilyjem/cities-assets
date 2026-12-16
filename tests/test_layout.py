import unittest, math, pathlib, collections, itertools
import layout

class Roads(unittest.TestCase):
    def setUp(self):
        self.routes=layout.build()

    def test_hub_has_only_twelve_movements(self):
        graph=collections.defaultdict(list)
        for name,line in self.routes.items():
            if not name.startswith('G'):
                graph[line[0]].append((name,line[-1]))
        paths=[]
        def walk(start,node,seen):
            self.assertNotIn(node,seen)
            if not graph[node]:
                paths.append(start+exits[node])
            for name,dest in graph[node]:
                walk(start,dest,seen+[node])
        exits={self.routes[c+'out'][-1]:c for c in 'WENS'}
        for c in 'WENS':
            walk(c,self.routes[c+'in'][0],[])
        self.assertCountEqual(paths,[a+b for a,b in itertools.permutations('WENS',2)])

    def test_reference_scale_and_layer_order(self):
        pts=[p for line in self.routes.values() for p in line]
        self.assertAlmostEqual(max(x for x,y,z in pts)-min(x for x,y,z in pts),1314,delta=3)
        for name,h in [('WE',8),('EW',8),('NE',16),('SW',16),('WN',24),('ES',24),('NS',32),('SN',32)]:
            p=min(self.routes[name],key=lambda p:math.hypot(*p[:2]))
            self.assertAlmostEqual(p[2],h,delta=.4)

    def test_no_steep_or_degenerate_sections(self):
        for name,line in self.routes.items():
            for a,b in zip(line,line[1:]):
                d=math.dist(a[:2],b[:2])
                self.assertGreater(d,0.2,name)
                self.assertLessEqual(abs(a[2]-b[2])/d,.07,name)

    def test_overpasses_clear_each_other(self):
        hits=layout.crossings(self.routes)
        self.assertGreaterEqual(len(hits),24)
        for a,b,gap in hits:
            self.assertGreaterEqual(gap,6,(a,b,gap))

    def test_ground_junction(self):
        for name in ['GA','GB','GC','GD']:
            self.assertEqual(self.routes[name][-1], self.routes[{'GA':'GB','GB':'GC','GC':'GD','GD':'GA'}[name]][0])
            self.assertTrue(all(p[2]==0 for p in self.routes[name]))

if __name__=='__main__': unittest.main()
