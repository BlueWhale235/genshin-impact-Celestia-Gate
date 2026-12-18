"""Stone and gilt carving helpers. Each reveal has solid returns and a sill."""
from math import sin,cos,radians,pi
from masonry import Quarry,T

def undercroft(b,h):
    # Recessed eight-petal flower in the underside of the overhanging drum.
    # The original lip underside is 10.42. The arris returns into it.
    for j in range(16):
        a=T*j/16+radians(8.)
        def ring(r0,r1,z0,z1,arc,m):
            pts=[]
            for z in (z0,z1):
                for k in range(2*arc+1):
                    d=k-arc
                    phi=a+pi/16*d/arc
                    gouge=1.-abs(float(d)/arc)
                    r=r0 + (r1-r0)*(1.-gouge**1.8)
                    pts.append((r*sin(phi),-r*cos(phi),h+z))
            n=2*arc+1
            out=pts+[(x*1.018,y*1.018,z) for x,y,z in pts]
            fs=[]
            for k in range(n-1):
                fs.extend([(k,k+1,n+k+1,n+k),(2*n+k,3*n+k,3*n+k+1,2*n+k+1),
                           (k,2*n+k,2*n+k+1,k+1),(n+k,n+k+1,3*n+k+1,3*n+k)])
            fs.extend([(0,n,3*n,2*n),(n-1,3*n-1,4*n-1,2*n-1)])
            b.append(out,fs,m)
        ring(32.31,37.52,10.06,10.48,7,'pearl')
        ring(31.55,36.89,10.23,10.5,7,'sunstone')
        b.sleeve(0,h+10.04,38.61,1.49,.4,1.27,'edge',a,b=.07)
    b.lathe([(h+10.16,37.56),(h+10.21,38.49),(h+10.46,38.53),(h+10.49,37.6)],'pearl',96,caps=False)
    b.lathe([(h+10.16,37.49),(h+10.31,37.51),(h+10.39,37.48)],'sunstone',96,caps=False)

def pedestal(b,z,a):
    # A tall arched recess with a short gilded inlay. Restraint on the
    # voussoirs keeps the bright silhouette legible even from far away.
    for u in (-1,1):
        b.sleeve(11.54*u,z+39.28,31.66,3.34,35.55,4.82,'stone',a,b=.18)
        for dz in (44.85,73.6):
            b.sleeve(11.55*u,z+dz,32.22,4.79,1.31,5.27,'pearl',a,b=.12)
    b.arch(0,z+72.71,z+39.42,9.93,12.18,31.86,4.32,'stone',a,22,aspect=.864,ogive=.14)
    b.arch(0,z+72.71,z+39.41,9.50,9.99,31.91,2.29,'pearl',a,22,aspect=.866,ogive=.14)
    b.arch(0,z+64.65,z+39.4,5.23,6.19,30.49,2.29,'pearl',a,20,aspect=1.12,ogive=.19)
    b.arch(0,z+64.65,z+39.4,4.89,5.23,30.37,2.12,'sunstone',a,20,aspect=1.11,ogive=.19)
    # Faceted spearhead in a bronzed surround.
    contour=[(-2.74,42.21),(-2.74,62.72),(-1.53,63.12),(-1.11,64.74),(0,66.51),
             (1.11,64.74),(1.53,63.12),(2.74,62.72),(2.74,42.21),(0,40.38)]
    for k,d,m in [(1.17,29.91,'amber'),(1.,30.24,'gold'),(.72,30.38,'amber')]:
        b.relief([(x*k,z+53.3+(u-53.3)*(1.+(k-1)*.22)) for x,u in contour],d,1.72,m,a,sides='giltshade')
    b.lance(0,z+53.72,1.21,23.64,30.65,1.36,'gold',a)
    b.strand([(-2.56,z+44.1),(0,z+42.24),(2.56,z+44.1)],30.65,.38,1.62,'gold',a)

def battlement(b,z,a):
    # The edge of the cornice alternates deep round headed arches over a
    # tapered, shield-shaped block with a second, shallower scallop.
    p=[(-9.72,233.08),(-9.72,220.41),(-7.37,209.19),(-5.94,207.79),
       (5.94,207.79),(7.37,209.19),(9.72,220.41),(9.72,233.08)]
    b.relief([(x,z+h) for x,h in p],39.41,12.25,'stone',a,sides='sunstone')
    b.arch(0,z+220.56,z+214.3,6.29,7.82,38.84,7.41,'pearl',a,24,aspect=1.11,ogive=.17)
    b.lance(0,z+214.63,3.17,6.95,39.58,1.07,'sunstone',a)
    a+=pi/8
    for w,d,stone,raise_z in [(2.92,38.64,'stone',0.),(.88,39.01,'pearl',1.)]:
        b.arch(0,z+218.20+raise_z,z+214.17+raise_z,6.94,6.94+w,d,7.11,stone,a,24,aspect=1.1)
    b.relief([(-7.12,z+229.29),(-8.64,z+225.63),(-11.6,z+226.08),(-14.97,z+233.11),(14.97,z+233.11),(11.6,z+226.08),(8.64,z+225.63),(7.12,z+229.29),(0,z+231.12)],38.19,10.14,'stone',a)

def leaf_roof(b,a,base):
    # Fine scroll carved in the inner panel of the chapel windows.
    def carve(points,width=.068):
        b.strand([(x,base+v) for x,v in points],11.443,width*1.41,.51,'edge',a)
    for s in (-1,1):
        pts=[(0,.65),(s*1.15,.65),(s*1.26,1.46),(s*1.24,6.19),
             (s*1.46,6.37),(s*1.13,7.41),(s*.62,7.74),(s*.52,8.42),(0,9.02)]
        carve(pts,.061)
        carve([(0,2.64),(s*.09,2.18),(s*.51,1.73),(s*.91,.62)])
        carve([(s*1.7,.57),(s*1.38,1.47),(s*.84,1.69)])
        carve([(s*1.75,6.48),(s*.94,6.53),(s*.73,6.1),(s*.47,5.93),(0,6.74)])
        carve([(s*1.76,7.61),(s*1.02,7.97),(s*.8,8.61),(0,9.44)])
    b.lance(0,base+2.67,.26,.58,11.46,.44,'sunstone',a)

def oratory(mats):
    b=Quarry()
    # Eight equal bays around the barrel, two lit openings per storey.
    # World heights are measured against three dolly positions.
    b.lathe([(-380,10.84),(-67.36,10.84),(-65.8,11.1),(41.02,11.18)],'stone',24,phase=pi/8)
    for z in [-60.01,-25.73,8.55]:
        b.lathe([(z-2.1,11.87),(z-1.94,12.96),(z-1.69,13.04,'sunstone'),(z-1.41,13.43),
            (z-1.01,14.68,'pearl'),(z-.64,14.74),(z-.46,14.51),(z+1.43,14.51,'sunstone'),
            (z+1.54,14.74,'pearl'),(z+2.04,14.71),(z+2.21,14.31),(z+2.34,12.14)],'sunstone',64)
        b.lathe([(z+30.36,11.05),(z+30.55,12.38,'sunstone'),(z+30.81,12.51,'stone'),(z+31.88,12.45)],'pearl',48)
        for j in range(8):
            a=T*j/8+radians(22.75)
            b.sleeve(0,z+2.07,11.369,9.35,29.72,1.47,'stone',a,b=.02)
            # The deep ribs are radial. Their shoulders turn into the upper ring.
            axis=a-pi/8
            b.sleeve(0,z+2.15,12.98,2.08,28.24,2.34,'stone',axis,b=.16)
            for sign in (-1.,1.):
                b.relief([(sign*x,z+h) for x,h in [(.14,30.02),(.84,28.61),(1.04,29.39),(1.07,29.92),(1.11,30.91),(1.29,31.46),(1.3,32.85),(.14,32.85)]],13.39,3.43,'stone',axis)
            for dz in (3.88,18.01):
                floor=z+dz
                b.arch(0,floor+6.71,floor,2.63,4.57,11.98,1.84,'stone',a,24,aspect=1.56,ogive=.57)
                b.arch(0,floor+6.71,floor,2.47,2.64,11.96,.94,'pearl',a,24,aspect=1.57,ogive=.57)
                # Return on the reveal and petal-shaped inner inlay.
                b.arch(0,floor+6.06,floor,1.94,2.49,11.53,.88,'stone',a,20,aspect=1.46,ogive=.51)
                if z>-50:leaf_roof(b,a,floor)
                b.sleeve(0,floor-1.76,12.15,8.8,1.78,1.67,'sunstone',a,b=.08)
                b.sleeve(0,floor-.14,12.18,8.78,.14,.42,'pearl',a,b=.05)
    b.lathe([(40.21,12.15),(41.7,12.72),(42.63,14.55,'pearl'),(43.21,14.55),(43.37,14.3),
        (45.48,14.3,'sunstone'),(45.65,14.52,'pearl'),(46.,14.55),(46.11,13.11,'amber'),(50.62,13.11,'gold'),
        (50.96,14.24,'pearl'),(51.48,14.26),(51.79,13.82),(51.97,12.49)],'stone',64)
    for j in range(8):
        a=T*j/8+radians(.3)
        b.sleeve(0,42.37,15.42,2.34,8.03,3.18,'pearl',a,b=.11)
        b.strand([(x,47.19+2.42*(1-(1.-abs(x)*.195)**1.83)) for x in [i*.25 for i in range(-20,21)]],13.26,.44,1.41,'gold',a+pi/8)
        b.lance(0,47.19,1.31,2.09,13.38,.79,'amber',a+pi/8)
    for j in range(6):
        a=T*j/6+radians(25)
        b.lathe([(51.80,1.88),(53.51,1.88),(53.66,1.74),(53.94,1.56),(79.78,1.56),(79.99,1.86),(81.53,1.86),(82.47,2.56),(84.23,2.6)],'pearl',20,9.6*sin(a),-9.6*cos(a))
    b.lathe([(81.94,12.84),(83.03,14.96),(84.49,14.96,'shadow'),(86.1,16.23,'pearl'),(89.33,16.23),(89.85,15.5),(90.08,14.8)])
    return b.mesh('C  /  通天阁 · 镂空廊塔',mats)
