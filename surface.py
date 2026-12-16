"""在实测平面线位上适配桥面、柱心与地面渠化岛。"""
import math
import layout

def width(name):
    if name.startswith('G'): return 12
    if name in layout.TURNS: return 7.6
    if name.endswith(('split','join')): return 8.2
    return 11.4

def smooth(line):
    # 按弦长确定切线，避免不等距采样在小半径匝道上引入回头弯。
    tangents=[]
    for i,a in enumerate(line):
        p,q=line[max(i-1,0)],line[min(i+1,len(line)-1)]
        tangents.append(tuple((y-x)/math.dist(p,q) for x,y in zip(p,q)))
    result=[]
    for i,(a,b) in enumerate(zip(line,line[1:])):
        d=math.dist(a,b)
        steps=math.ceil(d/2.5)
        for j in range(steps):
            t=j/steps
            v=t*t*(3-2*t)
            result.append(tuple((1-v)*x+v*y+d*t*(1-t)*((1-t)*u-t*w)
                          for x,y,u,w in zip(a,b,tangents[i],tangents[i+1])))
    return result+[line[-1]]

def paths():
    result={}
    for name,line in layout.build().items():
        points=[]
        for x,y,z in smooth(line):
            r=math.hypot(x,y)
            if name.startswith('G'):
                # 将地面中心环口对准主柱，四个方向使用相同的位移场。
                x+=8.5*min(1,max(0,(110-r)/75))
            else:
                dx,dy={'WE':(.6,-1.3),'EW':(-2.9,6.3),'NS':(-5.4,-4.8),
                       'SN':(2.4,2.1),'NE':(0,1.5),'SW':(0,-1.5),
                       'WN':(-1,0),'ES':(2,0)}.get(name,(0,0))
                factor=math.exp(-(r/74)**2) if r<80 else 0
                factor*=min(1,max(0,(80-r)/32))
                x+=factor*dx
                y+=factor*dy
            points.append((x,y,z))
        result[name]=points
    return result

def piers(roads):
    # 柱脚与下层桥面、人行空间、既有柱脚都应留出间隔。
    points=[(a,b,h,width(k)/2+1.7) for k,line in roads.items() for a,b,h in line]
    result=[]
    for name,line in roads.items():
        if name.startswith('G'): continue
        walked=16
        for p,q in zip(line,line[1:]):
            x,y,z=p
            walked+=math.dist(p,q)
            if walked<36 or math.hypot(x,y)<16: continue
            if any((x-a)**2+(y-b)**2<36 for a,b,_ in result): continue
            if any(h<z-3 and (x-a)**2+(y-b)**2<r*r for a,b,h,r in points): continue
            result.append(p)
            walked=0
    return result
