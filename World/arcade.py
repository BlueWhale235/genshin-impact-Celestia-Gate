"""High abutments, the broken viaduct, open aqueducts and their railings."""
from math import sqrt,sin,cos,pi,atan,atan2,hypot
from masonry import place,Quarry
def royal(mats):
    b=Quarry()
    # Unit is measured at the centre of a console. The flat undersides are
    # separate surfaces so the warm bounce never bleeds into the carved face.
    b.block(0,0,-123.57,8.82,10.82,256.4)
    b.sleeve(-3.94,-153,5.56,.96,157.4,.64,'sunstone')
    b.sleeve(3.94,-154,5.56,.96,158.4,.64,'sunstone')
    b.block(0,0,4.92,10.72,12.9,1.01,'pearl')
    b.block(0,0,6.91,9.92,12.0,3.02,'stone')
    b.block(0,0,8.59,11.03,13.1,.69,'pearl')
    b.block(0,0,9.17,9.75,11.76,.67,'stone')
    b.relief([(-4.16,9.22),(-5.52,12.36),(-7.22,14.09),(-8.91,17.17),(-10.81,19.94),(-10.81,20.68),(10.81,20.68),(10.81,19.94),(8.91,17.17),(7.22,14.09),(5.52,12.36),(4.16,9.22)],5.65,11.3,'stone',sides='sunstone')
    for side in [0.,pi]:
        for sg in [-1,1]:
            b.relief([(sg*1.26,9.14),(sg*2.34,12.9),(sg*4.23,15.04),(sg*5.03,17.03),(sg*5.82,18.33),(sg*7.11,20.63),(sg*10.52,20.63),(sg*8.24,17.05),(sg*6.41,13.27),(sg*4.38,11.39),(sg*3.62,9.14)],6.21,1.43,'pearl',side)
            b.strand([(sg*1.45,9.17),(sg*1.88,11.12),(sg*2.65,13.),(sg*4.35,14.73),(sg*5.1,17.02),(sg*7.28,20.27)],6.28,.27,.49,'pearl',side)
        b.relief([(-1.88,18.),(-1.34,17.08),(-.96,16.6),(-.14,16.57),(.3,15.9),(1.21,16.41),(1.73,17.64),(.63,17.07),(-.38,17.2),(-1.11,17.85)],5.95,.53,'sunstone',side)
    b.block(0,0,20.61,22.82,14.74,.97,'pearl')
    b.block(0,0,22.02,21.71,14.1,1.94,'stone')
    b.block(0,0,23.36,23.47,15.4,.76,'sunstone')
    b.block(0,0,24.14,22.84,14.12,.80,'pearl')
    return b.mesh('云槛  /  Folded capitals',mats)
def broken(mats,sign):
    b=Quarry()
    if sign<0:
        top=[(-498,33.6),(-66.5,33.6),(-62.1,33.43),(-51.23,33.67),(-46.9,33.43),(-42.86,33.4),(-40.91,33.52),(-38.5,33.69),(-36.42,33.5),(-35.64,33.29),(-35.14,32.),(-35.23,31.27),(-37.53,31.42),(-39.43,31.08),(-40.48,31.01),(-41.83,30.36),(-43.23,29.97),(-44.28,29.41),(-46.92,29.34),(-49.41,28.69),(-50.26,27.67),(-51.46,26.4),(-53.92,25.92),(-58.,25.75),(-498.,25.75)]
        step=[(-498.,25.72),(-53.78,25.72),(-55.72,24.63),(-65.,24.27),(-96.,24.28),(-96.,24.54),(-498.,24.54)]
    else:
        top=[(42.65,27.3),(43.12,28.18),(43.1,28.83),(44.49,29.81),(44.83,30.93),(47.4,31.32),(48.7,32.03),(49.2,32.38),(50.27,32.54),(51.36,33.57),(463.,33.57),(463.,25.73),(46.3,25.73),(45.37,25.93),(44.78,26.28),(43.7,26.37)]
        step=[(46.,25.77),(463.,25.77),(463.,24.51),(60.27,24.54),(56.24,24.05),(49.77,24.15)]
    if sign>0:top=[(xx,zz+.904*max(0,min(1,(zz-26.)/6.3))) for xx,zz in top]
    else:top=[(xx,zz+.33) for xx,zz in top]
    # The western breach steps away from the tall open lantern. In plan the
    # two are about 180 scene units apart. The shortened nose also leaves a clean sightline.
    if sign<0:
        top=[(-474.,33.92),(-66.5,33.93),(-62.1,33.85),(-54.53,33.98),
             (-51.9,33.8),(-49.12,33.86),(-47.45,34.01),(-46.12,33.78),
             (-45.44,33.05),(-45.27,31.81),(-48.05,31.71),(-51.11,31.35),
             (-54.36,30.51),(-57.38,30.34),(-58.89,29.48),(-59.04,28.76),
             (-61.2,28.52),(-63.31,27.1),(-65.,26.51),(-66.1,25.75),(-474.,25.75)]
        step=[(-474.,25.75),(-66.1,25.75),(-67.45,24.54),(-474.,24.54)]
    else:
        top=[(min(x,438.),25.75 if z==25.73 else z) for x,z in top]
        step=[(46.48,25.75),(438.,25.75),(438.,24.54),(48.24,24.54)]
    def cut(ps):return [(x-8.32*max(.0,min(1.,(x+71.)/18.)),z) for x,z in ps]
    if sign<0:top,step=cut(top),cut(step)
    b.relief(top,7.2,14.4,'sunstone',sides='stone')
    b.relief(step,6.98,13.96,'sunstone',sides='recess')
    # Fracture continues into the stone, breaking up the silhouette seen from below.
    if sign<0:
        b.relief(cut([(-65.8,26.11),(-62.33,26.38),(-61.15,27.54),(-58.03,27.95),(-55.63,29.44),(-52.61,30.05),(-47.46,31.01),(-46.51,32.19),(-65.72,33.67)]),3.44,10.76,'stone',sides='recess')

    else:
        b.relief([(45.14,29.6),(42.45,28.67),(41.36,26.71),(41.82,25.08),(46.42,25.48),(48.22,25.98),(52.4,31.47)],1.04,6.86,'stone',sides='trim')
    return b.mesh('碎玉  /  Broken span %d'%sign,mats)
def channel(mats,length=33.9,count=13,rails=True,damaged=True):
    b=Quarry()
    w=length
    # Continuous spandrels around real openings.
    for j in range(count):
        x=(j+.5)*w
        r=(.398 if count in (21,27) else .381)*w
        z=(-.59 if rails else -.485)*w
        p=[(x-w/2,.27),(x-w/2,z)]+[(x+r*cos(k*pi/24),z+r*sin(k*pi/24)) for k in range(24,-1,-1)]+[(x+w/2,z),(x+w/2,.27)]
        b.relief(p,4.61,9.22,'stone')
        b.block(x-w/2,0,z-124.,w*(.204 if count in (21,27) else .238),9.2,248.)
        for a in [0,pi]:
            xp=x if a==0 else -x
            b.arch(xp,z,z-.32,r-.28,r+1.42,5.02,1.25,'sunstone',a,24)
            b.block(xp-w/2,4.62,z-2,9.17,.78,5.16,'pearl',a)
            b.block(xp-w/2,4.66,z-5.,9.51,.82,.96,'sunstone',a)
        if rails:
            for k in range(2):
                t=j*2+k;u=t*w*.5
                b.block(u,0,1.44,4.31,4.87,1.62,'pearl')
                h=21.86 if not (damaged and t in (7,16,23,26)) else 9.07
                b.block(u,0,1.58+h*.5,2.77,3.71,h)
                if h>12:
                    b.block(u,0,22.42,4.05,4.68,1.06,'pearl')
                    b.block(u,0,23.25,4.6,5.04,.89,'sunstone')
                elif t%2==0:b.block(u,0,20.6,2.81,3.76,5.11)
                if damaged and t in (12,24):
                    b.relief([(u,23.12),(u+w*.27,23.12),(u+w*.32,24.54),(u+w*.31,26.56),(u,26.56)],3.,6.,'pearl')
                else:b.block(u+w*.25,0,24.91,w*.5,6.01,3.74,'pearl')
    # End piers, footing stones and matching terminal rail posts.
    b.block(count*w,0,-122.,.237*w,9.22,244.)
    if rails:
        b.block(count*w,0,12.31,3.04,4.04,22.38,'stone')
        b.block(count*w,0,22.84,4.68,5.08,1.96,'pearl')
        b.block(count*w,0,24.91,3.92,6.01,3.74,'pearl')
    for t in (0,count*w):
        b.block(t,0,-1.1,w*.305,10.01,4.85,'stone')
        b.block(t,0,-4.11,w*.332,11.38,1.83,'pearl')
        b.block(t,0,-10.02,w*.282,9.87,10.21,'stone')
    b.block(count*w/2,0,.21,count*w+3.1,10.4,.86,'sunstone')
    b.block(count*w/2,0,1.17,count*w+3.45,10.79,1.27,'pearl')
    b.block(count*w/2,0,-3.33,count*w+3.14,9.91,.94,'stone')
    return b.mesh('长廊  /  Balustrades '+str(count),mats)
def arc_bridge(mats):
    """Flying ribs spring from the ring of the eastern drum, then land
    on the forked pedestal. The second span has a lost section."""
    b=Quarry()
    def slab(a,c,top,bottom,thick,mat='stone'):
        b.block((a+c)/2,0,(top+bottom)/2,c-a,thick,top-bottom,mat)
    # Top is a continuous unbroken walk with a stepped cornice.
    slab(-3.92,161.,14.72,13.42,12.53,'sunstone')
    slab(-3.56,161.,13.42,10.07,12.33)
    slab(-1.24,161.,10.07,8.73,11.35)
    slab(-.02,161.,8.73,7.12,10.89)
    # Structural ring in world space, referenced to the surface of tower 02.
    # The pad rests on its lower cornice (top z = -46.20328).
    ledge=17.28*1.299-68.65
    slab(2.61,7.87,-42.7,ledge,8.18,'pearl')
    def arc(a,c,top,depth,width,thickness,broken=False):
        def path(offset):
            r=(c-a)/2+offset*.77
            return [((a+c)/2+r*cos(pi*i/96),top-depth+(depth+offset)*sin(pi*i/96)) for i in range(96,-1,-1)]
        inner=path(0.)
        outer=path(thickness)
        if broken:
            inner=inner[31:]
            outer=outer[32:]
        b.relief(outer+inner[::-1],width/2,width,'stone',sides='pearl')
        if not broken:
            b.relief([(outer[0][0],outer[0][1]+.12),(inner[0][0],inner[0][1]+.12),(7.3,-42.72),(3.,-42.72)],width/2,width,'stone')
        def low(u):
            r=(c-a)*.5+thickness*.52
            return top-depth+(depth+thickness*.59)*sqrt(max(0.,1.-((u-(a+c)/2)/r)**2))
        # Narrow pointed spandrel arches. There is real space underneath.
        n=8 if not broken else 6
        for j in range(n):
            left=a-4.0;right=c+4.0
            r=(right-left)/n
            x=left+(j+.5)*r
            l=x-r/2
            base=low(l)
            if j==0:base=-10.53 if not broken else -12.2
            if broken and j==1:base=-8.1
            if not broken and j==1:base=-6.2
            w=.303*r
            if not broken or j!=1:
                slab(l-.137*r,l+.137*r,7.18,max(-33.,base),width-.12)
            peak=5.56
            floor=3.57
            a0=left+j*r
            pts=[(a0,7.18),(a0,floor),(x-w,floor),
                 (x-w*.54,3.83),(x,peak),(x+w*.52,3.83),
                 (x+w,floor),(a0+r,floor),(a0+r,7.18)]
            b.relief(pts,width*.499,width*.998,'stone',sides='pearl')
        if broken:
            b.relief([(a+5.,-9.25),(a+5.,3.9),(a+7.23,3.93),(a+7.65,-7.42),
                      (a+14.,-7.86),(a+15.34,-9.08),(a+9.,-9.7)],width*.49,width*.98,'stone')
    arc(6.55,87.37,1.78,35.66,7.82,3.34)
    arc(95.81,156.17,2.19,30.05,7.61,3.08,True)
    # The narrow tower-side return supports the cantilever below its cornice.
    b.relief([(1.84,5.3),(3.13,5.48),(3.46,-7.21),(10.67,-12.15),
              (7.68,-17.5),(4.04,-12.5),(1.84,-9.25)],4.31,8.62,'stone',sides='sunstone')
    for x in (90.9,157.73):
        slab(x-3.45,x+3.45,7.22,-253,6.9)
        slab(x-5.12,x+5.12,7.2,4.05,9.99,'pearl')
        slab(x-4.25,x+4.25,4.06,1.25,9.58)
        for sg in (-1,1):
            b.relief([(x+sg*2.82,-53.1),(x+sg*6.29,-34.81),(x+sg*9.65,-22.63),
                      (x+sg*9.38,-18.12),(x+sg*6.72,-17.34),(x+sg*3.08,-27.)],
                      4.25,8.5,'stone',sides='pearl')
    return b.mesh('折拱  /  Shadow gallery',mats)
def build(col,mats,period=1714.,repeats=range(5)):
    pier=royal(mats)
    # Stone corbel starts at the matching seat of the capital, facing the lost span.
    support=Quarry()
    support.relief([(-11.41,20.49),(-11.41,21.095),(-10.856,21.095),(-10.856,22.98),(-11.736,22.98),(-11.736,23.74),(-11.42,23.74),(-11.42,24.54),(-21.36,24.54),(-20.19,23.406),(-16.86,22.54)],4.93,9.86,'stone',sides='recess')
    console=support.mesh('云槛  /  跨端挑石',mats)
    slab=[broken(mats,i) for i in (-1,1)]
    upper=channel(mats,34.27,15)
    west=channel(mats,34.27,13)
    lower=channel(mats,34.54,10,True,True)
    eastern=arc_bridge(mats)
    city_ring=channel(mats,34.27,21)
    lower_east=channel(mats,84.,4,False,False)
    for k in repeats:
        y0=k*period
        a=atan(-.2753)
        for sg in [-1,1]:
            place(col,'断虹  /  %s %02d'%('East' if sg>0 else 'West',k),slab[int(sg==1)],0,912.74+y0,0,1,a)
            for j in range(6):
                x=(58.47 if sg==1 else -92.3)+sg*j*69.42
                place(col,'翼托  /  %d %02d'%(sg*(j+1),k),pier,x,912.74-.2753*x+y0,0,1,a)
                if j==0 and sg<0:
                    place(col,'西垛  /  %02d'%k,console,x,912.74-.2753*x+y0,0,(-1,1,1),a)
        place(col,'上层廊桥  /  %02d'%k,west,-814.32,981.07+y0,-97.32,(1.,1.,.82),atan(.47379))
        place(col,'下层廊桥  /  %02d'%k,lower,-269.21,1257.1+y0,-49.2,1.,atan(-1.179))
        gallery=place(col,'残拱  /  %02d'%k,eastern,216.2,1510.1+y0,0.,1.,atan2(-.96,.28))
        gallery['arc_light']=.96
        place(col,'东南水道  /  %02d'%k,upper,260.,1247.3+y0,-23.5,.66,atan(-.194))
        place(col,'东下层  /  %02d'%k,lower_east,224.,1649.+y0,-49.,(1.04,1.13,.58),atan(.031))
        # The receding outer circuit appears as blue arcades near the horizon.
        # Reproject the parapet from its surveyed bearing line. Its depth is
        # independently fixed by near and distant views along the same dolly.
        start=-1038.35
        incidence=.47379
        vault=place(col,'远廊  /  %02d'%k,city_ring,start,1416.885+start*incidence+y0,
                    79.35,(29.61*hypot(1,incidence)/34.27,.61,.895),atan(incidence))
        vault['porch_air']=1.
        place(col,'浮廊  /  %02d'%k,upper,697.,128.4+y0,28.,1.31,atan(.15))
