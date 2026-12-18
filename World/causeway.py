"""The moving processional way. Distances in the survey are in dolly-frame units.

A 1714-unit cycle contains 25 piers. Each carries four flights. The staggered
tesserae, abutments, mouldings, gold work and underside are solid meshes.
Surface engraving is mapped in local stone coordinates. Prototypes are shared
between stations. All animation is baked to the vertical location channel.
"""
from bisect import bisect_left
from math import cos, sin, tau, hypot, floor
import bpy
import marquetry,levitation

PITCH = 1714.0 / 25
FLIGHT = PITCH / 4
# First near octagon corner in the measured loop, and its distance from
# the beginning of the splayed verge. Extra 0.16 balances tracker jitter.
CORNER = 19.36
SPLAY = 3.90
X_EDGE = 8.59
X_RAIL = 7.704
X_SIDE = 3.822
X_COURSE = 2.896
X_PIER = 15.45
# Tread is just below the visible crest of the coping. The final
# approach climbs this difference before it meets the bearing stone.
GRADE_DROP = .242
MATERIALS = ('stone','pearl','sunstone','gold','trim','recess','shadow','edge','rose','carving','fascia','bearing','wall')


def _area(p):
    return sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))


def _inset(p, d):
    # Intersect parallel offsets, preserving mitres even around the splay.
    if d == 0.0:
        return p
    normals = []
    for i,(x,y) in enumerate(p):
        dx,dy = x-p[i-1][0], y-p[i-1][1]
        r = hypot(dx,dy)
        normals.append((-dy/r,dx/r))
    q = []
    for i,(x,y) in enumerate(p):
        a,b = normals[i],normals[(i+1)%len(p)]
        k = d/max(.08,1+a[0]*b[0]+a[1]*b[1])
        q.append((x+k*(a[0]+b[0]),y+k*(a[1]+b[1])))
    return q


def _fair_curve(pts, widths):
    """Chord-length Hermite curve for the slender carved leaves."""
    path = []
    weight = []
    n = len(pts)
    tangents = []
    for i in range(n):
        a,b = pts[max(0,i-1)],pts[min(n-1,i+1)]
        dx,dy = b[0]-a[0],b[1]-a[1]
        norm = hypot(dx,dy)
        tangents.append((dx/norm,dy/norm))
    for i,(x,y) in enumerate(pts[:-1]):
        u,v = pts[i+1]
        d = hypot(u-x,v-y)
        a,b = tangents[i],tangents[i+1]
        # More segments only on the turned parts of the scroll.
        count = 3 if a[0]*b[0]+a[1]*b[1]<.975 else 2
        for j in range(count):
            t = j/count
            s = t*t*(3-2*t)
            k0,k1 = t*(1-t)**2*d,t*t*(t-1)*d
            path.append((x+(u-x)*s+a[0]*k0+b[0]*k1,
                         y+(v-y)*s+a[1]*k0+b[1]*k1))
            weight.append(widths[i]*(1-t)+widths[i+1]*t)
    path.append(pts[-1])
    weight.append(widths[-1])
    return path,weight


class _Stonework:
    def __init__(self):
        self.verts = []
        self.faces = []
        self.ids = []

    def face(self, indices, mat):
        self.faces.append(tuple(indices))
        self.ids.append(MATERIALS.index(mat))

    def loop(self, p, z):
        start = len(self.verts)
        self.verts.extend((x,y,z) for x,y in p)
        return list(range(start,start+len(p)))

    def join(self, a, b, mat, front=None):
        for i in range(len(a)):
            c = mat
            if front:
                p,q = self.verts[a[i-1]],self.verts[a[i]]
                if q[0]-p[0] > 0.001 and abs(q[1]-p[1]) < .0001:
                    c = front
            self.face((a[i-1],a[i],b[i],b[i-1]),c)

    def profile(self, p, layers, top='stone', bottom='shadow'):
        # Each layer gives elevation, horizontal inset, wall and optional
        # frontal material of the frieze immediately below it.
        if _area(p)<0:
            p = p[::-1]
        last = None
        for z,d,mat,*frontal in layers:
            rim = self.loop(_inset(p,d),z)
            if last is None:
                self.face(reversed(rim),bottom)
            else:
                self.join(last,rim,mat,*frontal)
            last = rim
        self.face(last,top)

    def slab(self,p,lo,hi,cap='stone',wall='stone',bevel=.018,lip=None,front=None,
             bevel_slope=1.0):
        if bevel:
            f = min(bevel,.46*(hi-lo))
            layers = [(lo,0,wall),(hi-f*bevel_slope,0,wall,front),(hi,f,lip or cap)]
        else:
            layers = [(lo,0,wall),(hi,0,wall,front)]
        self.profile(p,layers,cap,wall)

    def block(self,x0,x1,y0,y1,lo,hi,*args,**kw):
        self.slab([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],lo,hi,*args,**kw)

    def eye(self,x,y,w,h,low,high,mat,side='trim'):
        self.slab([(x,y-h),(x+w,y),(x,y+h),(x-w,y)],low,high,mat,side,
                  min(.014,w*.12),mat)

    def line(self,pts,width,z,mat='pearl',base=-.046,wall=None):
        # A closed, variable-width inlay, including its buried side walls.
        n = len(pts)
        ws = width if isinstance(width,(list,tuple)) else [width]*n
        if n>3 and isinstance(width,(list,tuple)):
            pts,ws = _fair_curve(pts,ws)
            n = len(pts)
        a,b = [],[]
        for i,(x,y) in enumerate(pts):
            u,v = pts[max(i-1,0)],pts[min(i+1,n-1)]
            dx,dy = v[0]-u[0],v[1]-u[1]
            k = ws[i]*.5/hypot(dx,dy)
            a.append((x+dy*k,y-dx*k))
            b.append((x-dy*k,y+dx*k))
        # Strip faces guarantee that long, curved strokes cannot suffer
        # from a concave n-gon's triangulation in a GPU renderer.
        p = a+b[::-1]
        lo,hi = self.loop(p,base),self.loop(p,z)
        self.join(lo,hi,wall or mat)
        for i in range(n-1):
            self.face((hi[i],hi[i+1],hi[-i-2],hi[-i-1]),mat)
            self.face((lo[-i-1],lo[-i-2],lo[i+1],lo[i]),wall or mat)

    def mesh(self,name,mats):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.verts,[],self.faces)
        for key in MATERIALS:
            data.materials.append(mats[key])
        data.polygons.foreach_set('material_index',self.ids)
        data.update()
        if hasattr(self,'tool'):
            a=data.attributes.new('stone_tone','FLOAT','POINT')
            for base,amount in self.tool:
                for i in range(base,base+12):a.data[i].value=amount
        if hasattr(self,'pavers'):
            a=data.attributes.new('lift_relief','FLOAT','POINT')
            for base,amount in self.pavers:
                for i in range(base,base+12):a.data[i].value=amount
        return data


def _keel(b,x0,x1,length,side=False):
    # Return moulding, corbel, deep web, shallow projecting cornice.
    # The projecting top band is what catches the light while the next
    # flight is arriving from beneath the horizon.
    x0 += .012
    x1 -= .012
    y0,y1 = .012,length-.012
    b.profile([(x0,y0),(x1,y0),(x1,y1),(x0,y1)], [
         (-4.79,.63,'shadow'),(-4.35,.36,'recess'),
         (-4.21,.13,'trim'),(-4.02,.13,'sunstone'),(-3.91,.27,'rose'),
         (-3.72,.27,'gold'),(-3.63,.20,'trim'),(-2.86,.20,'stone','sunstone'),
         (-2.67,.0,'rose','sunstone'),(-.31,.0,'sunstone','stone'),
         (-.165,.0,'stone','shadow')], 'rose')
    if side:
        mid = (x0+x1)/2
        for u in (.22,.78):
            y = u*length
            b.eye(mid,y,1.35,min(2.92,length*.20),-5.08,-4.74,'recess','trim')
            b.eye(mid,y,.71,min(1.52,length*.13),-5.29,-5.04,'shadow','gold')
    else:
        b.block(-1.32,1.32,.14,length-.14,-5.38,-4.78,'shadow','recess',.08,'trim')
        b.block(-1.41,1.41,.07,length-.07,-5.56,-5.37,'recess','trim',.066,'gold')


def _paving(b,length,variant=0,flat=False):
    _keel(b,-X_SIDE,X_SIDE,length)
    _tile_bond(b,length,variant,flat,-X_SIDE,X_SIDE)


# The joints are build data. No second image of a joint is present on the
# top face. At a mechanical division the end of a paver is cut square, not
# chamfered; adjacent pieces therefore recover a single face at rest.
BOND = (
    (0.,1.22,(-1.545,2.68),.012),
    (1.22,3.38,(-.163,),.041),
    (3.38,5.49,(-2.329,1.831),-.015),
    (5.49,7.72,(-1.561,),.019),
    (7.72,9.89,(-2.732,.758),.046),
    (9.89,12.0,(-1.799,2.729),.009),
    (12.,14.19,(-2.535,1.983),-.061),
    (14.19,16.32,(.091,),.034),
    (16.32,17.14,(-1.545,2.68),.012),
)

def _tile_bond(b,length,variant,flat,left,right,relief=True,offset=0.,span=1.):
    for r,(a,c,cuts,grade) in enumerate(BOND):
        y0=max(0.,(a/FLIGHT-offset)*length/span)
        y1=min(length,(c/FLIGHT-offset)*length/span)
        if y1-y0<.023:continue
        edges = (-X_COURSE,)+cuts+(X_COURSE,)
        for j,(l,u) in enumerate(zip(edges,edges[1:])):
            xa,xb=max(left,l),min(right,u)
            if xb-xa<.0001:continue
            # The blind ends are straight. Only an actual mortar joint
            # gets a coloured bevel. Micro-clearance is below 0.01 UHD px.
            cut_l=abs(xa-l)<.0001
            cut_r=abs(xb-u)<.0001
            x0=xa+(.0011 if cut_l else .00005)
            x1=xb-(.0011 if cut_r else .00005)
            y0a=y0+(.002 if y0>.001 else .005)
            y1a=y1-(.002 if y1<length-.001 else .005)
            e=min(.042,(x1-x0)*.27)
            base=len(b.verts)
            def rim(dl,dr,dy,h):
                return b.loop([(x0+dl,y0a+dy),(x1-dr,y0a+dy),
                               (x1-dr,y1a-dy),(x0+dl,y1a-dy)],h)
            lo=rim(0.,0.,0.,-.1647)
            edge=rim(0.,0.,0.,-.0058)
            cap=rim(e if cut_l else 0.,e*1.16 if cut_r else 0.,.023,0.)
            b.face(reversed(lo),'rose')
            b.join(lo,edge,'rose','fascia')
            for k in range(4):
                b.face((edge[k-1],edge[k],cap[k],cap[k-1]),'carving')
            b.face(cap,'carving')
            if not hasattr(b,'tool'):b.tool=[]
            # Value, shaded arris width and sun-facing arris width.
            wash=1.+grade*.82+.006*((j*5+r*2+variant)%5-2)
            b.tool.append((base,wash))
            if relief:
                if not hasattr(b,'pavers'):b.pavers=[]
                b.pavers.append((base,.028+.047*((r*3+j*5+variant)%7)/6.))
    for s in (-1,1):
        u,v=sorted((s*(X_COURSE+.001),s*(X_SIDE-.003)))
        u,v=max(u,left+.00005),min(v,right-.00005)
        if v-u>.012:
            b.block(u,v,.005,length-.005,-.1647,.002,
                    'carving','rose',min(.017,(v-u)*.275),'carving',bevel_slope=.36)


def _verge(b,s,length,variant):
    x0,x1 = sorted((s*X_SIDE,s*X_RAIL))
    _keel(b,x0,x1,length,True)
    b.block(x0+.006,x1-.006,.006,length-.006,-.1649,-.0621,
            'rose','rose',.015,'sunstone','shadow')
    marquetry.carving(b,s,X_SIDE,X_RAIL,length,variant)


def _parapet(b,s,length,flared=False):
    """Moulded outer lip. The illuminated and shaded faces are physical."""
    y0,y1 = .010,length-.010
    if flared:
        d0 = SPLAY
        d1 = SPLAY+8.60
        path = [(X_EDGE,y0),(X_PIER,d0),(X_PIER,d1),(X_EDGE,y1-.75),(X_EDGE,y1)]
        inside = [(X_RAIL,y0),(X_PIER-1.04,d0+.49),
                  (X_PIER-1.04,d1-.48),(X_RAIL,y1-1.18),(X_RAIL,y1)]
    else:
        path = [(X_EDGE,y0),(X_EDGE,y1)]
        inside = [(X_RAIL,y0),(X_RAIL,y1)]
    p = [(s*x,y) for x,y in path+inside[::-1]]
    b.profile(p,[(-.0239,0,'sunstone'),(.062,0,'sunstone'),
                 (.086,.022,'stone'),(.102,.062,'pearl')],'sunstone')
    # Continuous fillet along the top of the outer coping.
    mid = [(s*(.75*x+.25*u),.75*y+.25*v) for (x,y),(u,v) in zip(path,inside)]
    mid[0] = (mid[0][0],mid[0][1]+.082)
    mid[-1] = (mid[-1][0],mid[-1][1]-.082)
    b.line(mid,.052,.106,'pearl',.064)
    if flared:
        for off in (d0+.78,d1-.78):
            b.eye(s*(X_PIER-.64),off,.16,.385,.064,.117,'trim','sunstone')
            b.eye(s*(X_PIER-.64),off,.073,.18,.077,.126,'gold','trim')


def _abutment(b,s,length):
    p = [(s*(X_RAIL+.006),.006),(s*X_EDGE,.006),
         (s*X_PIER,SPLAY),(s*X_PIER,SPLAY+8.60),
         (s*X_EDGE,length-.756),(s*X_EDGE,length-.006),
         (s*(X_RAIL+.006),length-.006)]
    # The shadow on the main drum sits between two projecting courses.
    # The first ends 0.90 below grade, the second is 0.39 narrower.
    b.profile(p,[
         (-5.32,.50,'shadow'),(-5.06,.42,'recess'),(-4.82,.24,'rose'),
         (-4.73,.06,'trim'),(-4.68,.00,'sunstone'),(-3.99,.00,'stone'),
         (-3.92,.08,'pearl'),(-3.83,.31,'rose'),
         (-3.71,.31,'trim'),(-3.64,.22,'gold'),(-3.53,.22,'trim'),
         (-3.40,.38,'sunstone'),(-1.15,.38,'stone'),(-1.09,.35,'recess'),
         (-1.03,.20,'trim'),(-.99,.17,'sunstone'),
         (-.88,.015,'rose'),(-.085,.015,'sunstone'),(-.024,.065,'stone')],
         'rose')
    _parapet(b,s,length,True)
    # Ivory lobes enclose a small lenticular boss on the two side bays.
    cy = SPLAY+4.30
    for d in (-1,1):
        b.line([(s*x,cy+d*z) for x,z in
                ((7.70,3.14),(8.78,2.84),(9.61,2.28),(10.05,1.65),
                 (10.46,1.46),(10.99,1.54),(11.78,2.31),(12.60,2.53),
                 (13.40,2.27),(13.98,1.84))],
               [.065,.132,.11,.08,.14,.167,.115,.076,.097,.03],-.012,'pearl')
        b.eye(s*10.63,cy+d*2.96,.25,.66,-.043,-.009,'sunstone')
    b.eye(s*10.70,cy,1.41,1.13,-.062,-.014,'pearl')
    b.eye(s*10.70,cy,1.06,.877,-.038,-.008,'rose')
    b.eye(s*10.70,cy,.32,.49,-.029,-.004,'pearl')
    b.eye(s*10.70,cy,.097,.213,-.025,.007,'trim')
    # Suspended stone-and-bronze rosette, also visible from below.
    p = [(s*11.22+2.42*cos(tau*i/12),cy+3.45*sin(tau*i/12)) for i in range(12)]
    b.profile(p,[(-6.54,.95,'shadow'),(-6.27,.48,'trim'),(-6.08,.43,'gold'),
                 (-5.97,.20,'stone'),(-5.86,0,'recess'),(-5.30,0,'stone')],
              'stone','recess')


def _flight(mats,s,variant=0,length=FLIGHT,approach=False):
    a = _Stonework()
    if s == 0:
        _paving(a,length,variant)
        tag = 'Central bond'
    else:
        _verge(a,s,length,variant)
        if variant == 0:
            _abutment(a,s,length)
            tag = 'Octagonal bay'
        else:
            a.block(s*(X_RAIL+.006),s*X_EDGE,.006,length-.006,-4.14,-.024,
                    'rose','stone',.032,'stone','sunstone')
            a.block(s*(X_RAIL+.182),s*(X_EDGE-.18),.011,length-.011,-4.61,-4.139,
                    'rose','recess',.047,'trim')
            _parapet(a,s,length)
            tag = 'Carved verge'
    # Fascias share a warm edge and a shadow-side return. Their light
    # follows the stone while it rises, including the two balcony drums.
    for face_idx,face in enumerate(a.faces):
        if a.ids[face_idx]==MATERIALS.index('carving'):continue
        p=[a.verts[u] for u in face]
        zmax=max(v[2] for v in p);zmin=min(v[2] for v in p)
        west_east=max(abs(v[0]) for v in p)
        if max(v[0] for v in p)-min(v[0] for v in p)<.05 and abs(p[0][0])<8.31 and zmin<-.024:
            a.ids[face_idx]=MATERIALS.index('wall')
        elif (zmax<=-.005 and min(v[1] for v in p)<.042 and zmin<-.07) or (
                west_east>=8.58 and zmin<-.11 and max(v[1] for v in p)<5.11):
            a.ids[face_idx]=MATERIALS.index('fascia')
    a.verts = [(x,y,z-(GRADE_DROP-(.022 if abs(x)>=X_RAIL-.0001 else 0.))*
                (1-y/length if approach else 1))
               for x,y,z in a.verts]
    return marquetry.register(a.mesh('Way | '+tag+(' L' if s<0 else ' R' if s>0 else ''),mats),variant,length)


def _sill(mats,length):
    # One unbroken ashlar under the gate. The top has no decorative
    # relief, transverse seams, moving paving or inset in the foot area.
    a = _Stonework()
    width=X_EDGE+.01
    p = [(-width,.003),(width,.003),(width,length-1.23),
         (width-1.23,length),(-width+1.23,length),(-width,length-1.23)]
    a.profile(p,[(-5.34,.99,'recess'),(-4.61,.31,'rose'),
                 (-4.56,.065,'trim'),(-4.23,.065,'stone'),(-4.18,.225,'pearl'),
                 (-4.05,.225,'gold'),(-3.99,.31,'trim'),(-1.28,.31,'stone'),
                 (-1.04,.12,'sunstone'),(-.94,.12,'trim'),(-.84,0,'pearl'),
                 (-.044,0,'bearing'),(0,.044,'bearing')],'bearing')
    return a.mesh('Way | Threshold monolith',mats)


# Per-station phases, measured independently on the two traversals.
BAY_TIMING = {
    2: (10.387,1.000),
    3: ( 1.781,1.017),
    4: ( 6.531,1.009),
    5: (-3.411,1.050),
    6: ( 4.224,1.050),
    7: (-2.419,1.033),
    8: ( 6.023,1.005),
    9: (-2.532,1.040),
    10: ( 3.591,1.032),
    11: (-5.118,1.042),
    12: ( 4.740,1.015),
    13: (-3.937,1.022),
    14: ( 8.748,1.018),
    15: ( 0.169,1.028),
    16: ( 7.714,1.016),
    17: (-0.853,1.028),
    18: ( 6.437,1.019),
    19: (-2.197,1.032),
    20: ( 8.234,1.022),
    21: (-0.317,1.029),
    22: ( 6.797,1.022),
    23: (-1.655,1.024),
    24: ( 7.322,1.016),
    25: (-3.120,1.050),
    26: ( 6.491,0.991),
    27: (-2.145,1.017),
    28: (10.886,0.999),
    29: ( 2.401,1.037),
    30: ( 8.525,1.050),
    31: (-0.009,1.050),
    32: ( 7.040,1.007),
    33: (-1.441,1.019),
    34: ( 7.962,1.023),
    35: (-0.383,1.024),
    36: ( 5.022,1.013),
    37: (-3.430,1.013),
    38: ( 9.057,1.012),
    39: ( 0.406,1.017),
    40: ( 6.029,1.012),
    41: (-2.568,1.023),
    42: ( 5.639,1.014),
    43: (-2.974,1.025),
    44: ( 6.085,1.013),
    45: (-2.452,1.025),
    46: ( 9.641,1.017),
    47: ( 1.051,1.030),
    48: ( 8.203,1.022),
    49: (-0.420,1.022),
    50: ( 4.205,1.050),
    51: (-2.788,1.003),
    52: ( 9.995,0.996),
    53: ( 1.355,1.026),
    54: ( 4.978,1.041),
    55: (-5.067,1.050),
    56: ( 6.788,1.050),
    57: (-9.22,1.041),
    58: ( 7.462,1.020),
    59: (-1.204,1.047),
    60: ( 6.934,0.985),
}

def _lift(d):
    """Vertical travel measured on the near corner of a left-hand bay."""
    if d <= 88.0:
        return 0.0
    if d < 114.1:
        x = (d-88.)/26.1
        return 2.42*x*x*(3.-2.*x)
    return 2.42-.01255*(d-114.1)**2


def _arrival(d):
    # The landing approaches from below as a single rigid body and has
    # zero velocity at seating. All its parts are level before the gate.
    return -min(82.,.0135*max(d,0.)**2)


def _animate(ob,route,anchor,final=False,travel=1.0):
    """Sample measured vertical motion at the actual dolly coordinates."""
    fn = _arrival if final else _lift
    end,begin = (0.,81.) if final else (88.,184.)
    end_frame = min(len(route)-1,bisect_left(route,anchor-end))
    if anchor-route[0] <= end:
        return
    start = max(0,bisect_left(route,anchor-begin)-1)
    # Unassembled segments park below the view cone, even when the dolly
    # is at the opposite end of the long scene.
    if start > 0:
        ob.location.z = -max(97.,.35*(anchor-route[0]+100))
        ob.keyframe_insert(data_path='location',index=2,frame=start)
    for i in range(start,end_frame+1):
        z = fn(anchor-route[i])
        ob.location.z = z*travel if z>0 else z
        ob.keyframe_insert(data_path='location',index=2,frame=i+1)
    if ob.animation_data:
        action = ob.animation_data.action
        action.name = ob.name+' | Ascent'
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:
                            k.interpolation = 'LINEAR'


# Last rises measured against the gate in the HD take. Each tuple is
# camera position, west, middle, east. The curves merge at level zero.
LAST_FLIGHTS={
    241: [(3969.,-63.,-70.,-69.),(3990.,-31.,-34.,-37.),
          (4007.,-8.,-10.,-12.),(4016.,-1.75,-3.32,-4.22),
          (4024.,1.41,1.0,.84),(4029.,1.91,1.64,1.85),
          (4036.,1.96,1.49,1.56),(4045.62,.81,.36,.72),
          (4051.,.24,.16,.24),(4058.,0.,0.,0.)],
    242: [(3986.,-64.,-73.,-72.),(4007.,-29.,-34.,-38.),
          (4025.,-6.,-8.,-10.),(4032.,-1.36,-2.68,-3.15),
          (4041.,1.11,1.64,1.27),(4046.,1.58,1.79,1.81),
          (4050.,1.81,1.68,1.75),(4058.,.95,1.74,1.75),
          (4062.84,.48,1.57,1.57),(4068.44,.14,.97,.97),(4070.,.09,.39,.41),(4073.79,.01,.006,.009),
          (4077.,0.,0.,0.)],
    243: [(4004.,-67.,-71.,-68.),(4030.,-32.,-30.,-34.),
          (4050.,-11.,-6.,-9.),(4062.,.41,1.29,1.41),
          (4068.,.04,.54,.51),(4073.79,.67,1.63,1.63),
          (4080.,1.79,.65,.73),(4083.,1.74,1.62,1.97),
          (4085.35,1.47,2.15,2.76),(4091.,.74,1.23,2.41),
          (4096.,.19,.34,.59),(4102.,0.,0.,.12),(4108.,0.,0.,0.)],
    244: [(4025.,-69.,-69.,-74.),(4046.,-28.,-30.,-32.),
          (4062.84,-3.96,-2.67,-4.47),(4068.44,.34,-1.62,-1.15),
          (4073.79,1.79,.74,.31),(4079.96,2.70,1.57,1.45),
          (4082.72,2.50,1.81,1.87),(4085.35,2.24,1.85,2.12),
          (4090.99,1.41,1.41,1.86),(4095.76,.81,.34,.62),
          (4098.80,.41,.18,.25),(4106.07,0.,0.,.04),(4108.,0.,0.,0.)],
    245: [(4032.,-79.,-79.,-81.),(4058.,-23.,-25.,-27.),
          (4068.,-9.,-11.,-13.),(4080.,-.76,-1.8,-2.23),
          (4086.,.96,.33,.63),(4091.,1.71,1.16,1.42),
          (4096.,1.43,.38,1.38),(4098.8,1.35,.05,.38),(4100.,1.09,.02,.51),
          (4106.,.16,.08,1.25),(4112.,.19,.02,.25),(4117.,0.,0.,0.)]
}

def _tread(mats,length,variant,approach=False):
    # Five independent closed stones. Register the relief in the original bay UV.
    ends=(-X_SIDE,-2.30,-1.48,-.66,1.48,X_SIDE)
    for i,(x0,x1) in enumerate(zip(ends,ends[1:])):
        a=_Stonework()
        p=[(x0+.003,.006),(x1-.003,.006),(x1-.003,length-.006),(x0+.003,length-.006)]
        a.profile(p,[(-4.72,.134,'wall'),(-4.1,.03,'wall'),(-3.91,.01,'wall','fascia'),
                     (-.24,0,'wall','fascia'),(-.187,0,'wall','fascia'),(-.165,.006,'rose')],'rose')
        _tile_bond(a,length,variant,True,x0,x1,False)
        # A single stone nosing is visible at the vertical return. It does
        # not project above the horizontal finish when the road settles.
        a.block(x0+.003,x1-.003,.0009,.00485,-.232,-.011,
                'rose','fascia',0.,front='fascia')
        a.verts=[(x,y,z-GRADE_DROP*(1-y/length if approach else 1.)) for x,y,z in a.verts]
        mesh=marquetry.register(a.mesh('Way | Joint %d'%i,mats),variant,length)
        yield i,mesh

def _level(k,side):
    if isinstance(side,int):
        return [(p[0],p[side+2]) for p in LAST_FLIGHTS[k]]
    idx=side[0]
    if k==242:
        return [(t,w if idx==0 else m) for t,w,m,e in LAST_FLIGHTS[k]]
    if k==243 and idx in (1,2):return [(t,w+(m-w)*(idx/3 if t>=4083 else (0. if t<4078 else .76))) for t,w,m,e in LAST_FLIGHTS[k]]
    if k==245:return [(t,(w if idx==0 else m if idx<4 else e)) for t,w,m,e in LAST_FLIGHTS[k]]
    return [(t,(w+(m-w)*idx/3 if idx<4 else e)) for t,w,m,e in LAST_FLIGHTS[k]]

def _settle(fc):
    # Apply the same short symmetric kernel to the lift and end slope.
    # Constant speed and the rest coordinates are unchanged.
    keys=fc.keyframe_points
    values=[p.co.y for p in keys]
    weights=(1,6,15,20,15,6,1)
    for j,p in enumerate(keys):
        p.interpolation='LINEAR'
        if 3362<=p.co.x<=3456 and j>=3 and j+3<len(keys) and keys[j+3].co.x-keys[j-3].co.x==6:
            p.co.y=sum(a*b for a,b in zip(weights,values[j-3:j+4]))/64
    fc.update()

def _ramp_to_next(ob,path,k,side):
    """Lift the trailing edge of the adjoining stones as the grade is set.

    Only the approach uses this custom easing. The short, broad joints keep
    the two adjacent flights in register as they meet. The last back edge
    stays seated at the fixed sill throughout the settling motion.
    """
    import numpy as np
    from dolly import sample
    if k==240:
        own=[(4046.,0.),(4190.,0.)]
    else:
        own=_level(k,side)
    other=_level(k+1,side) if k<245 else []
    if k==240:
        # Early levels are still assembling. The tenon only engages
        # after the outer pier itself has seated.
        begin=4046.
    elif k==245:
        begin=4079.
    else:
        begin=other[3][0]-2.
    finish=other[-1][0]+1 if other else own[-1][0]+1
    begin=max(1,bisect_left(path,begin)-2)
    end=min(len(path)-1,bisect_left(path,finish))
    if end<=begin:return
    ob.data=ob.data.copy()
    basis=ob.shape_key_add(name='Rest',from_mix=False)
    key=ob.shape_key_add(name='Pivot  /  后沿缓坡',from_mix=False)
    key.slider_min=-1.
    key.slider_max=1.
    vs=np.empty((len(key.data),3),np.float32)
    key.data.foreach_get('co',vs.ravel())
    t=np.clip(vs[:,1]/vs[:,1].max(),0.,1.)
    # A plane shear preserves coplanarity between each long bearing slab
    # and every smaller tile. A curved profile would bury the ornament.
    vs[:,2]+=3.2*t
    key.data.foreach_set('co',vs.ravel())
    for i in range(begin,end+1):
        u=sample(own,path[i])
        v=sample(other,path[i]) if other else 0.
        d=v-u
        if other:
            # Leave a small, legible riser even at full travel.
            w=min(1.,max(0.,(path[i]-4090.)/7.))
            rise=(.81-.74*w if k<244 else .239) if k!=244 else .84
            d=max(0.,d-rise)*min(1.,max(0.,(v+.04)/.27))
            d*=min(1.,max(0.,(u+1.)/.95))
        else:
            d=-u*min(1.,max(0.,(path[i]-4080.)/6.))
        if k==241:
            d*=.036
        if k==242:
            # Let the front lip of the floating steps show, then close the joint.
            lip=min(1.,max(0.,(4096.-path[i])/5.))*min(1.,max(0.,(path[i]-4065.)/6.))
            d=(v-u-.75*lip)*min(1.,max(0.,(path[i]-4061.)/10.))
        if k==243:
            d=(v-u)*min(1.,max(0.,(path[i]-4074.)/6.))
            if d<0.:d*=min(1.,max(0.,(path[i]-4074.)/5.))
        if k==244:
            d=(v-u)*min(1.,max(0.,(path[i]-4082.)/7.))
            d-=min(1.,max(0.,(path[i]-4090.)/6.))*min(1.,max(0.,(4110.-path[i])/7.))*max(0.,v)*.76
        fade=min(1.,max(0.,(i-begin)/6.))
        key.value=max(-.91,min(.91,d*fade/3.2))
        key.keyframe_insert(data_path='value',frame=i+1)
    act=key.id_data.animation_data.action
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    _settle(fc)


def _closing_rise(ob,path,k,side):
    from dolly import sample
    curve=_level(k,side)
    start=max(0,bisect_left(path,curve[0][0])-1)
    end=min(len(path)-1,bisect_left(path,curve[-1][0]))
    if start:
        ob.location.z=-max(128.,.35*(curve[0][0]-path[0]+256.))
        ob.keyframe_insert(data_path='location',index=2,frame=start)
    for i in range(start,end+1):
        ob.location.z=sample(curve,path[i])
        ob.keyframe_insert(data_path='location',index=2,frame=i+1)
    if ob.animation_data:
        action=ob.animation_data.action
        action.name=ob.name+' | Landing'
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for f in bag.fcurves:
                        _settle(f)


def _object(col,name,data,parent,y,z=0.0):
    ob = bpy.data.objects.new(name,data)
    col.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.location = (0.,y,z)
    if data is None:
        ob.empty_display_type = 'PLAIN_AXES'
        ob.empty_display_size = 1.05
    return ob


def slope_repeats(spans,path):
    """One sculpted bay per phase, repeated every 25 stations.
    Each use has its own segment of the continuous action, 1714 units apart."""
    import numpy as np
    shared={}
    for (k,s),(ob,a,r) in spans.items():
        if (k+1,s) not in spans or k>=240:continue
        _,b,t=spans[k+1,s]
        if b-87<path[0] or b-132>path[-1]:continue
        phase=k%100,s
        if phase not in shared:
            ob.data=ob.data.copy()
            ob.shape_key_add(name='Rest',from_mix=False)
            key=ob.shape_key_add(name='Approach grade',from_mix=False)
            v=np.empty((len(key.data),3),np.float32)
            key.data.foreach_get('co',v.ravel())
            if s==0:
                rise=np.empty(len(v),np.float32)
                ob.data.attributes['lift_relief'].data.foreach_get('value',rise)
                v[:,2]+=rise
            v[:,2]+=2.72*np.clip(v[:,1]/FLIGHT,0.,1.)
            key.data.foreach_set('co',v.ravel())
            shared[phase]=(ob.data,key)
        ob.data,key=shared[phase]
        for f in range(max(0,bisect_left(path,b-133)-2),min(len(path),bisect_left(path,b-87)+2)):
            u=max(0.,_lift(a-path[f]))*r
            w=max(0.,_lift(b-path[f]))*t
            lip=(.29,.39,.43)[s+1] if k%4==2 else (.032 if s==0 else .074)
            lift=max(0.,w-u-lip)
            key.value=min(1.,lift/2.72)*min(1.,max(0.,(_lift(a-path[f])+.2)/.38))
            key.keyframe_insert(data_path='value',frame=f+1)
    for mesh,key in shared.values():
        for layer in key.id_data.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for point in fc.keyframe_points:point.interpolation='LINEAR'

def build(col,mats,route,gate_y=4230.0,gate_z=-8.27):
    """Build one continuous, editable elevated road into the supplied collection."""
    # Integrate dolly timing once. A short ease-back cannot restart blocks.
    path = []
    for t in route:
        path.append(max(float(t),path[-1]) if path else float(t))
    if not path:
        raise ValueError('Causeway requires at least one dolly sample')
    origin = CORNER-SPLAY
    start_id = floor((path[0]-origin)/PITCH)-1
    last_id = floor((gate_y-origin-FLIGHT-9.)/PITCH)
    first_sill = gate_y-3.21
    mats=dict(mats,carving=marquetry.material(),fascia=marquetry.fascia(),bearing=marquetry.bearing(),wall=marquetry.wall())
    deck = {}
    stations = []
    spans={}
    labels = {-1:'West',0:'Procession',1:'East'}
    for i in range(start_id,last_id+1):
        # One timing per physical bay, shared at the same camera distance
        # on every traversal. The final approach is a separate mechanism.
        phase_i = 36+(i-36)%25
        y = origin+PITCH*i
        final = i==last_id
        root = _object(col,'Way | '+('Gate landing' if final else 'Pier %03d'%i),
                       None,None,y,gate_z)
        root['survey_near_corner'] = y+SPLAY
        root['station'] = i
        stations.append(root)
        for j in range(1 if final else 4):
            if i*4+j>=241:
                import stepcast
                stepcast.approach(col,mats,root,path,i*4+j,j,FLIGHT,FLIGHT*j)
            else:
                import quays
                quays.make(col,mats,root,path,i,j,y,deck)
        if final:
            usable = first_sill-y-FLIGHT
            n = max(1,round(usable/FLIGHT))
            length = usable/n
            import stepcast
            assert n==1
            stepcast.approach(col,mats,root,path,245,1,length,FLIGHT)
            _object(col,'Way | Solid bearing stone',_sill(mats,7.15),root,first_sill-y)
            # The carrier holds the monolith. The surveyed top surface is exactly
            # gate_z from Y=4058 onward, before the first visible door frame.
            carrier = _object(col,'Way | Arrival carrier',None,None,0.)
            root.parent = carrier
            _animate(carrier,path,gate_y-172.,True)
            root['settled_at_dolly_y'] = gate_y-172.
            root['threshold_elevation'] = gate_z
    return stations

