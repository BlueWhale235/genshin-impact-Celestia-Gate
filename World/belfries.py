"""Turned drums, recessed oratories and open lanterns of the sky causeway.
Dimensions are fitted to the film by tangent survey. No raster materials."""
from math import pi,cos,sin,radians
from masonry import Quarry,place,T
import tracery
def drum(mats):
    b=Quarry()
    def course(h,full=True):
        def P(*rows,m='stone',n=96):
            b.lathe([(u[0]+h,*u[1:]) for u in rows],m,n)
        # Cornices are hollowed into an annular soffit. A thin, protruding
        # fillet catches the light along each ledge.
        P((8.,24.7),(10.35,26.8,'shadow'),(10.42,38.8,'recess'),(10.86,40.05,'trim'),(11.6,40.05,'sunstone'),(15.65,40.05,'pearl'),(16.1,39.8),(16.16,38.94),(17.04,38.92,'edge'),(17.28,38.6),(17.28,27.))
        P((16.6,26.8),(17.4,27.55,'pearl'),(18.9,27.55),(19.6,26.8),(19.8,25.45))
        P((18.96,25.22),(36.7,25.22,'pearl'),(38.15,26.6,'shadow'),(39.,31.8),(39.6,32.3,'pearl'),(43.3,32.3,'gold'),(44.,31.5,'sunstone'),(44.6,27.3),(45.,25.8))
        P((44.2,25.3),(92.2,25.3),(92.7,26.2,'trim'),(94.55,31.12,'pearl'),(98.1,31.12,'gold'),(98.8,30.5),(99.2,26.1))
        P((98.8,25.42),(117.5,25.42),(118.9,26.8,'shadow'),(121.4,30.6,'pearl'),(122.4,30.6,'trim'),(122.9,30.1,'stone'),(123.1,32.95,'pearl'),(123.85,33.32),(128.05,33.32,'pearl'),(129.3,31.2),(129.45,27.3),(130.2,26.8))
        P((129,26.1),(135.8,26.1),(137.1,27.25,'pearl'),(138.7,27.25,'shadow'),(141.85,31.4,'trim'),(142.7,31.4,'sunstone'),(143.15,32.55,'pearl'),(146.75,32.55,'recess'),(147.12,30.5,'trim'),(150.6,30.45,'pearl'),(151.2,31.4),(153.65,30.08,'sunstone'),(155.1,28.5),(156.12,26.82),(157.7,25.98),(164.7,25.0))
        if not full:return
        tracery.undercroft(b,h)
        for j in range(16):
            a=T*j/16+radians(8.)
            for u,g in [(19.6,32.25),(99.,112.78)]:
                z=h+u;h0=h+g
                b.arch(0,h0,z,3.62,4.20,25.69,.98,'trim',a,12,aspect=1.016)
                b.arch(0,h0,z,4.12,5.,26.37,1.93,'pearl',a,14)
                b.arch(0,h0,z+.18,3.14,3.61,25.61,.87,'sunstone',a,12,aspect=.96)
                for sign in [-1,1]:
                    b.sleeve(sign*4.52,z,26.49,1.31,2.58,1.94,'pearl',a)
                    b.sleeve(sign*4.53,h0-.48,26.63,1.63,.88,2.24,'edge',a)
                b.lance(0,h0+4.19,1.01,1.36,26.59,.67,'sunstone',a)
            # Slender inset flutes with a chamfer at the foot.
            z=h+44.31
            b.sleeve(0,z,26.36,9.89,48.15,1.84,'stone',a,b=.48)
            b.sleeve(-4.54,z+.2,26.53,.52,47.35,1.31,'sunstone',a,b=.24)
            b.sleeve(4.72,z+.2,26.85,.52,47.35,1.59,'pearl',a,b=.24)
            b.sleeve(-3.95,z+1.7,26.39,.23,42.01,.16,'trim',a,b=.09)
            b.relief([(-4.6,z+47.8),(-4.58,z+43.8),(-4.24,z+43.5),(-3.34,z+45.1),(-1.07,z+46.7),(2.78,z+47.25),(3.5,z+47.62)],26.74,.69,'pearl',a)
            b.relief([(4.45,z+4.3),(4.55,z),(-.6,z),(1.1,z+.6),(3.75,z+1.5)],26.63,.4,'pearl',a)
            # Dressed voussoir blocks and petal fillet just under the overhang.
            b.sleeve(0,h+129.3,26.79,10.11,6.4,1.55,'stone',a,b=.13)
            b.sleeve(0,h+135.9,26.97,10.26,.55,1.31,'pearl',a)
            b.strand([(5.61*cos(q*pi/18),h+146.64+3.15*sin(q*pi/18)) for q in range(19)],30.88,.52,1.12,'sunstone',a)
    b.lathe([(-581,25.3),(-300,25.3),(-270,28),(-219,28),(-216,25.5),(-146.84,25.5)])
    course(-155.43,True)
    course(0);course(155.43)
    b.lathe([(319.2,24),(320.72,27,'shadow'),(320.79,39.36,'trim'),(321.24,40.13),(326.1,40.13,'pearl'),(326.53,39.69),(326.63,38.24,'pearl'),(327.7,38.24),(328.3,37.82)])
    return b.mesh('A  /  十六开间 · 叠层圆塔',mats)
def coronet(mats,east=False):
    b=Quarry()
    def lantern(z=0,detail=True):
        def P(*rows,m='stone',n=64):
            if east and z==0 and rows[0][0]==-213:
                rows=((-123.09,32.),)+rows[4:]
            b.lathe([(u[0]+z,*u[1:]) for u in rows],m,n)
        P((-213,26.2),(-188,26.25),(-174,32.),(-168,33.),(-113,32.),(-110,31.1),(-88.,28.6),(-54,28.6),(-50.1,28.43),(-49.89,29.01,'amber'),(-49.12,29.03,'gold'),(-48.74,28.43),(17.6,28.43),(18.4,29.21,'gold'),(19,30.1,'amber'),(20.86,30.18,'gold'),(21.33,28.54),(32.5,28.54),(34.6,29.55,'gold'),(35.85,32.95,'amber'),(38.9,33.1,'gold'),(39.55,31.64))
        P((38.,29.62),(85.,29.62,'sunstone'),(86.19,33.8),(90.25,33.8,'trim'),(90.66,32.8),(94.94,32.8),(95,34.52),(100.9,34.52,'shadow'),(104.5,40.1),(111.4,40.1,'pearl'),(118.45,37.45),(120.32,38.04),(122.37,38.04,'edge'),(124.65,33.3))
        P((123.02,19.),(127.8,19.6),(129,18.7),(155.4,18.7),(156.85,21.81),(162.98,21.81),(163.02,30.2),(164.24,30.2))
        P((161.,28),(163,31.43),(164.08,32.8,'shadow'),(166.81,38.52),(170.8,38.52,'pearl'),(173.75,37.28),(174.43,35.08),(175.8,34.47),(176.9,31.2),(178.5,27.92),(183.92,27.92,'pearl'),(184.9,28.82),(190.39,28.82))
        P((189.6,28.2),(191.1,31.41,'giltshade'),(191.92,34.25,'amber'),(193.81,34.25,'gold'),(195.11,32.28,'amber'),(203.71,32.28,'gold'),(205.19,34.78,'amber'),(207.32,34.78,'giltshade'),(208.28,33.2))
        P((206,30.38),(211.,31.98),(226.6,31.98),(229.56,36.9),(232.,37.6),(232.95,41.8,'pearl'),(236.4,41.8),(237.6,40.43,'edge'),(238.91,39.9))
        for j in range(8):
            a=T*j/8+radians(17)
            if detail:
                tracery.pedestal(b,z,a)
            # Plinth shields in line with each free-standing lantern column.
            a1=a+radians(21.5)
            b.relief([(-7.85,z+117.57),(-7.85,z+111.3),(-6.84,z+106.92),(0,z+102.46),(6.84,z+106.92),(7.85,z+111.3),(7.85,z+117.57)],40.78,5.63,'sunstone',a1)
            b.lance(0,z+112.5,6.31,10.76,41.87,1.9,'pearl',a1)
            b.lance(0,z+112.5,2.52,5.8,42.34,1.3,'edge',a1)
            r=26.41
            b.lathe([(z+123.3,4.33),(z+127.5,4.33),(z+128.87,3.11),(z+156.18,3.11),(z+157.1,3.98),(z+158.46,3.98),(z+159.46,4.55),(z+162.6,4.55)],'pearl',16,r*sin(a1),-r*cos(a1))
            b.arch(0,z+146.1,z+127.,5.8,7.37,18.83,2.95,'pearl',a1+pi/8,12,aspect=1.3,ogive=.32)
            b.strand([(-13.19,z+205.49),(-8.1,z+204.76),(-2.84,z+201.76),(0,z+199.23),(2.84,z+201.76),(8.1,z+204.76),(13.19,z+205.49)],33.32,1.94,3.9,'gold',a1)
            b.lance(0,z+198.98,3.5,4.5,33.48,1.4,'amber',a1)
            tracery.battlement(b,z,a1)
        for j in range(20):
            a=T*j/20
            b.sleeve(0,z+90.4,33.61,9.74,4.66,2.67,'sunstone',a)
            b.sleeve(0,z+184.5,28.58,8.7,4.95,1.7,'sunstone',a)
        for j in range(6):
            a=T*j/6+radians(29)
            low=z-15.2+(11 if j%2 else -9)
            b.arch(0,low+9,low,3.53,4.31,28.76,1.41,'pearl',a,14,aspect=1.18,ogive=.24)
    lantern(-362,False);lantern()
    # The projection of the coping is shallower than the window course.
    def proportions(q):
        x,y,z=q
        k=.942 if 39.2<=z<=86. else .99 if 127.<=z<=162.2 else 1.
        if z>206.:z=206.+.817*(z-206.)
        return (x*k,y*k,z)
    b.v=[proportions(v) for v in b.v]
    return b.mesh('B  /  镶金御座 · 冠冕塔',mats)
oratory=tracery.oratory
def build(col,mats,period=1714.,repeats=range(5)):
    drum_data=drum(mats); crown=coronet(mats); east=coronet(mats,True); altar=oratory(mats)
    # Base shift z and stretches are independent: some stacks have taller windows.
    drums=[(0,-202.262,217.563,.14,1.,1.,0.),
        (2,205.217,1551.655,-68.65,1.347,1.299,7.8),
        (12,-325.846,1293.263,-112.61,1.329,1.289,20.8),
        (15,-470.86,770.40,-8.3,1.305,1.284,-7),
        (26,810.,315.6,96.4,1.39,1.288,7.),
        (27,849.,774.,-31.8,.974,1.283,-4.),
        (28,721.,1416.,-38.,1.28,1.305,11.),
        (31,-603.,1223.,-108.,1.095,1.081,11.)]
    crowns=[(1,135.004,272.18,0,1.,1.,12.5),
        (10,254.77,876.52,55.59,.462,.468,-1),
        (13,-233.672,56.443,10.78,.447,.4425,9.93),
        (17,420.92,71.18,158.47,.423,.434,1),
        (19,292.18,646.54,-6.22,.389,.387,5),
        (20,431.83,1250.51,62.08,.588,.545,13),
        (21,265.40,1310.43,8.,.45,.44,15),
        (25,-411.31,1060.7,61.97,.613,.619,-8),
        (29,-1112.46,970.649,151.93,.464,.465,2.)]
    shrines=[(7,-59.77,1108.23,.03,1.,1.,-1.95),(9,-283.4,703.,29.61,1.142,1.0,-6),
             (30,-725.315,500.865,34.36,1.548,1.511,-5),
             (32,-524.,839.,18.,1.3,1.32,-6),(33,508.,1159.,-49.,1.35,1.65,4.)]
    for k in repeats:
        for typecode,data,table in [('圆塔',drum_data,drums),('金冠',crown,crowns),('廊塔',altar,shrines)]:
            for i,x,y,z,rad,height,deg in table:
                y+=period*k
                if y<505:continue
                ob=place(col,'%s  /  %02d · %d'%(typecode,i,k),east if i==17 else data,x,y,z,(rad,rad,height),radians(deg))
                if i==7:ob['chapel']=1.0
