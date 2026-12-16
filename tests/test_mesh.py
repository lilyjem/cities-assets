import unittest, math
import layout, surface

class Surface(unittest.TestCase):
    def test_pillar_clearance(self):
        for name,line in surface.paths().items():
            for p in line:
                self.assertGreater(math.hypot(*p[:2]),surface.width(name)/2+2.5,name)

    def test_paths_join_and_preserve_reference(self):
        curves=surface.paths()
        anchors={}
        for k,line in layout.build().items():
            for i in [0,-1]:
                p=curves[k][i]
                self.assertEqual(anchors.setdefault(line[i],p),p)
                self.assertLess(math.dist(p,line[i]),12)
            for a,b in zip(curves[k],curves[k][1:]):
                self.assertLess(math.dist(a,b),3.1,k)
                self.assertGreater(math.dist(a,b),.01,k)

    def test_pier_footprints_clear_lower_decks(self):
        roads=surface.paths()
        piers=surface.piers(roads)
        self.assertGreater(len(piers),60)
        for x,y,z in piers:
            for name,line in roads.items():
                for a,b,h in line:
                    if h<z-3:
                        self.assertGreater(math.hypot(x-a,y-b),surface.width(name)/2+1,name)
