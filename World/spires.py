"""Measured palmette columns and broken shafts in the sky colonnade.

Units match the moving camera in World/recover.py. All fittings are closed
solids. The decorative outlines below are local sections in the foundry
coordinate frame of a 4.24-unit shaft, with Z up and X towards the finial.
Each exemplar has one mesh shared by all of its repetitions.
"""
from math import sin, cos, pi, radians

TAU = 2.0 * pi
KEYS = ('stone', 'pearl', 'sunstone', 'gold', 'trim', 'recess',
        'shadow', 'edge', 'rose', 'amber', 'azure', 'giltshade')

# x, y, scale, brass collar centres from top down, direction of first leaf
GOLDEN = {
    3: (42.436, 478.964, 1.445, (109.84, 61.55, 12.16, -25.54), 1),
    4: (54.878, 1589.071, 1.000, (58.43, 25.11, -9.04, -35.10), 1),
    5: (-48.320, 791.535, 1.000, (36.04, 2.72, -31.40, -57.48), -1),
    6: (61.910, 865.094, 1.005, (70.99, 37.49, 3.31, -22.88), 1),
    14: (-280.38, 1573.04, 0.996, (134.27, 101.03, 66.82, 40.65), -1),
    24: (-490.072, 901.256, 1.445, (43.96, -4.34, -53.74, -91.44), 1),
}
# x, y, scale, height of wide abacus, broken crown, cantilever, orientation
BROKEN = {
    8: (-133.975, 563.629, 1.000, 65.26, False, False, 0.0),
    11: (-164.991, 826.411, 1.000, 83.96, True, False, -0.02),
    16: (298.055, 198.809, 1.000, 98.22, False, True, -0.08),
    18: (384.794, 613.763, 0.993, 98.30, True, True, -0.06),
}


def _pt(a, r, w, z):
    """Radial / tangential coordinates in the horizontal section."""
    return (r*cos(a) - w*sin(a), r*sin(a) + w*cos(a), z)


def _spline(keys, step=3):
    """Centripetal-like Hermite interpolation with Z as the parameter."""
    out = []
    for j in range(len(keys)-1):
        a, b, c, d = (keys[max(0, j-1)], keys[j], keys[j+1],
                      keys[min(j+2, len(keys)-1)])
        for k in range(step):
            t = k/step
            h = t*t*(3-2*t)
            p = [b[0]+t*(c[0]-b[0])]
            for i in range(1, len(b)):
                u = (c[i]-a[i])*(c[0]-b[0])/(c[0]-a[0])
                v = (d[i]-b[i])*(c[0]-b[0])/(d[0]-b[0])
                p.append(b[i]*(1-h)+c[i]*h+t*(1-t)*((1-t)*u-t*v))
            out.append(p)
    return out + [keys[-1]]


class _Solid:
    def __init__(self):
        self.v, self.f, self.tiles, self.soft = [], [], [], []

    def face(self, idx, material, smooth=False):
        self.f.append(tuple(idx))
        self.tiles.append(KEYS.index(material))
        self.soft.append(smooth)

    def loft(self, rows, materials, bottom=None, top=None, smooth=False, reverse=False):
        # Rings run CCW from above. No screen-facing geometry.
        n = len(rows[0])
        start = len(self.v)
        if isinstance(materials, str):
            materials = [materials] * (len(rows)-1)
        for k, row in enumerate(rows):
            self.v.extend(row)
            if not k:
                continue
            strip = materials[k-1]
            base = start + (k-1)*n
            for j in range(n):
                a, b = base+j, base+(j+1)%n
                mat = strip if isinstance(strip, str) else strip[j]
                self.face((a, a+n, b+n, b) if reverse else (a, b, b+n, a+n),
                          mat, smooth[k-1] if isinstance(smooth, list) else smooth)
        end = len(self.v)-n
        a = list(range(start, start+n))
        b = list(range(end, end+n))
        self.face(a if reverse else a[::-1], bottom or 'stone')
        self.face(b[::-1] if reverse else b, top or 'pearl')

    def turn(self, z0, profile, n=48, phase=0., warp=None, bottom='recess', top='pearl'):
        # Each tuple gives (z, radius, material of lower face[, smooth]).
        rows, palette, shapes = [], [], []
        for k, spec in enumerate(profile):
            z, r = spec[:2]
            ring = []
            for j in range(n):
                a = phase + TAU*j/n
                rr, h = warp(a, r, z, k) if warp else (r, z)
                ring.append((rr*cos(a), rr*sin(a), z0+h))
            rows.append(ring)
            if k:
                palette.append(spec[2])
                shapes.append(spec[3] if len(spec) > 3 else True)
        self.loft(rows, palette, bottom, top, shapes)

    def mesh(self, name, mats):
        import bpy
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for key in KEYS:
            me.materials.append(mats[key])
        me.polygons.foreach_set('material_index', self.tiles)
        me.polygons.foreach_set('use_smooth', self.soft)
        me.update()
        return me


def _crease(a, b, width):
    d = abs((a-b+pi) % TAU - pi)
    return max(0., 1.-d/width)


def _gold_ring(g, z):
    g.turn(z, [
        (-.90, 4.09), (-.855, 4.30, 'giltshade', False),
        (-.145, 4.995, 'giltshade'), (-.023, 5.055, 'gold'),
        (.072, 5.055, 'trim'), (.163, 4.985, 'trim'),
        (.761, 4.38, 'gold'), (.833, 4.23, 'trim'),
        (.839, 4.14, 'giltshade', False),
    ], n=56, bottom='giltshade', top='gold')


def _reed(g, z0, z1, detailed=True):
    # Narrow flutes return into the stone in a stopped ogee.
    r = 4.24
    if z1-z0 < 20 or not detailed:
        g.turn(0, [(z0, r-.075), (z0+.13, r, 'stone'),
                   (z1-.13, r, 'pearl'), (z1, r-.075, 'edge')], n=44)
        return
    n = 7
    phase = radians(-126)
    a0 = TAU/n
    # Densify the angular sampling at carved edges, leaving broad calm faces.
    cuts = (-.061, -.042, -.021, 0, .021, .042, .061)
    rest = tuple(.061+(a0-.122)*i/11 for i in range(1, 11))
    rows, tiles = [], []
    end = [(0., 1., 0.), (9.9, 1., 0.), (10.42, .90, .008),
           (10.86, .65, -.008), (11.46, 1.17, -.017),
           (12.15, 1.12, -.003), (12.63, .98, .017),
           (13.39, 1.23, .002), (13.68, 1.08, .014), (13.88,.58,.036),
           (13.96, .015, .064)]
    stops = [(z0+dz, s, w) for dz, s, w in end]
    stops.extend((z1-dz, s, w) for dz, s, w in reversed(end))
    for k, (z, power, skew) in enumerate(stops):
        ring, tile = [], []
        for i in range(n):
            for da in cuts+rest:
                a = phase + i*a0 + da + skew*max(0, 1-abs(da)/.20)
                groove = max(0., 1.-abs(da)/.043)
                r1 = r - .108*groove*power + .022*max(0., 1.-abs(abs(da)-.042)/.019)*power
                ring.append(_pt(a, r1, 0., z))
                tile.append('stone' if -.043 < da < -.005 and power > .3
                            else 'edge' if .001 < da < .041 and power > .3 else 'pearl')
        rows.append(ring)
        if k:
            tiles.append(tile)
    g.loft(rows, tiles, 'stone', 'pearl', True)


def _wing(g, z0, hand, heading, inner=False):
    # Leaf castings share a branching foot. A chamfered convex cross section
    # turns progressively towards the outer side as each pointed blade rises.
    # z, radial x, front depth, half breadth, thickness, roll angle
    leaves = [
        [(4.13, 2.31, 2.54, 2.18, 1.03, -40),
         (5.03, 2.57, 2.56, 2.29, 1.18, -40),
         (7.90, 3.21, 2.90, 2.35, 1.15, -34),
         (10.55, 4.38, 3.04, 2.22, 1.02, -30),
         (13.15, 6.58, 3.09, 1.34, .82, -23),
         (14.92, 7.44, 3.06, 1.27, .70, -20),
         (16.48, 8.69, 2.96, 1.13, .49, -16),
         (17.43, 9.86, 2.86, .56, .25, -15),
         (17.84, 10.52, 2.73, .029, .022, -14)],
        [(5.22, 3.04, 2.63, 1.47, .82, -34),
         (7.91, 3.94, 3.33, 1.36, 1.02, -34),
         (9.73, 3.74, 3.68, 1.61, .86, -27),
         (11.71, 3.43, 4.33, 1.96, .91, -19),
         (13.33, 3.33, 4.68, 1.68, .75, -12),
         (14.96, 3.06, 4.81, .86, .51, -6),
         (16.04, 2.87, 4.86, .039, .026, 5)],
        [(4.48, 2.44, 3.05, 1.64, .81, -25),
         (6.34, 2.62, 3.69, 1.71, .76, -20),
         (7.43, 2.23, 4.22, 1.67, .72, -16),
         (8.47, 1.21, 4.65, 1.54, .68, -10),
         (9.82, .63, 4.78, 1.19, .55, -3),
         (10.63, -.04, 4.83, .63, .32, 7),
         (11.28, -.42, 4.86, .032, .018, 12)],
        [(4.21, 1.99, 3.26, 2.19, .76, -22),
         (4.76, 1.23, 3.84, 2.32, .70, -16),
         (5.21, .74, 4.26, 2.24, .61, -7),
         (5.82, .44, 4.36, 2.28, .52, 5),
         (6.32, .59, 4.30, 1.68, .31, 7),
         (6.48, .68, 4.26, .29, .18, 14)],
    ]
    section = ((1., 0.), (.93, .52), (.72, .72), (.04, .89),
               (-.70, .67), (-.92, .47), (-1., 0.), (-.92, -.41),
               (-.71, -.60), (-.09, -.96), (.07, -1.), (.76, -.68), (.93, -.44))
    tones = ['gold', 'gold', 'gold', 'gold', 'gold', 'gold',
             'amber', 'gold', 'gold', 'amber', 'giltshade', 'gold', 'gold']
    for rank,blade in enumerate(leaves):
        rings = []
        for z, x, depth, w, d, angle in _spline(blade):
            # The spread of the bronze leaves is independent of the twist of
            # their mounting socket. Each blade has its own rolled edge.
            f = 1. if heading<0 and hand>0 else .48
            a = radians(angle+f*(30 if rank<2 else 18))
            w *= 1.+f*(.31 if rank==0 else .17)
            depth += f*(.19,.39,.47,.45)[rank]
            if rank==0 and z>13.:
                x -= f*.28*sin((z-13.)*pi/5.)
            ring = []
            for u,v in section:
                dx = hand*(x+u*w*cos(a)-v*d*sin(a))
                dy = -depth+u*w*sin(a)+v*d*cos(a)
                xx,yy,zz=_pt(heading, dx, dy, z0+z)
                if inner:
                    # The return folds back into the socket. The two tips
                    # keep their outside silhouette, the inner edge rolls in.
                    web=max(0.,1.-abs(z-11.35)/6.85)
                    xx+=web*(.30+.445*max(-u,0.))-.16*max(0.,(z-14.)/4.)
                    yy+=.48*web
                ring.append((xx,yy,zz))
            rings.append(ring)
        g.loft(rings, [tones]*(len(rings)-1), 'gold', 'trim', True, hand<0)


def _enamel_cup(g,z,hand,heading):
    # Lower calyx on the eastern column. A continuous casting with four
    # leaf points in low relief replaces intersecting fins on the narrow neck.
    tube=[(4.43,3.83),(4.85,3.67),(6.45,3.36),(8.65,3.19),
          (10.02,3.11),(12.5,3.39),(14.19,3.94),(15.92,4.85)]
    def emboss(a,r,h,k):
        t=(h-4.43)/11.49
        q=((a+1.64+pi*.25)%(pi*.5)-pi*.25)
        breadth=.038+.603*max(0.,sin(pi*(t**.69)))**.78
        e=abs(q)-breadth
        return r+.236*max(0.,1.-abs(e)/.111)+.127*max(0.,min(1.,-e*6.)),h
    g.turn(z,[(h,r,'gold') for h,r in _spline(tube,6)],n=128,warp=emboss,bottom='gold',top='gold')
    # Main leaf is backed by a short fold. It grows out of the same socket.
    t=[(5.,-3.7,.2),(7.8,-4.0,1.36),(10.,-4.06,1.26),
       (12.47,-4.93,.61),(13.83,-5.76,.24),(14.,-6.,.041)]
    section=[]
    for h,x,r in _spline(t,4):
        section.append([(x+r*cos(TAU*i/16),.88+.87*r*sin(TAU*i/16),z+h) for i in range(16)])
    g.loft(section,'gold','gold','gold',True)


def _calyx(g, z, hand, heading, exposed, inner=False):
    _gold_ring(g, z)
    # The fine silver lip dips in two places, a cast rather than painted notch.
    def lip(a, r, h, k):
        notch = (.18*_crease(a, -1.63, .095)+.28*_crease(a, -1.06, .091)
                 +.20*_crease(a, -.10, .116)+.24*_crease(a, 2.07, .106))
        return r-.2*notch, h-notch*(1.0 if 5<=k<=7 else .015)
    g.turn(z, [(.61, 4.04), (.81, 4.34, 'stone'),
               (1.10, 4.53, 'recess'), (2.45, 5.58, 'stone'),
               (3.88, 7.16, 'stone'), (4.04, 7.29, 'recess'),
               (4.19, 7.32, 'edge'), (4.32, 7.29, 'edge'),
               (4.46, 7.19, 'stone'), (4.51, 7.06, 'pearl')],
           n=84, warp=lip, top='pearl')
    if inner:
        _enamel_cup(g,z,hand,heading)
    tube = [(4.425, 4.21), (5.58, 4.03), (8.54, 3.55),
            (10.73, 3.47), (13.18, 3.86), (15.20, 4.60), (15.92, 4.93)]
    if not inner:g.turn(z, [(h, r, 'gold') for h,r in _spline(tube, 3)],
           n=64, bottom='giltshade', top='gold')
    # Long, lightly relieved gilded points sweep around the trumpet.
    for i in range(0 if inner else 5):
        rings = []
        for h, r in _spline(tube, 2):
            t = (h-4.425)/11.495
            w = .14 + 1.65*(abs(t-.5)*2)**1.7
            a = heading + TAU*i/5 - 1.70 + hand*(.17*sin(pi*t)-.16*t)
            rings.append([_pt(a + v*w/r, r + d, 0., z+h)
                          for d,v in ((-.117,-1), (.006,-1),
                                      (.15,-.92), (.18,-.75),
                                      (.09,-.44), (.105, .32),
                                      (.19,.67), (.14,.93), (0.,1), (-.115, 1))])
        g.loft(rings, [['gold','giltshade','trim','gold','gold','gold','trim','gold','gold','gold']]*(len(rings)-1),
               'gold', 'gold', True)
    _wing(g, z, hand, heading, inner)
    g.turn(z, [(15.71, 4.68), (15.81, 5.17, 'giltshade'),
               (15.92, 5.88, 'recess', False), (16.00, 6.08, 'stone'),
               (16.12, 6.06, 'edge'), (16.32, 5.85, 'pearl'),
               (17.62, 4.96, 'sunstone'), (17.99, 4.70, 'pearl'),
               (18.13, 4.50, 'edge'), (18.20, 4.26, 'stone')],
           n=52, bottom='recess', top='pearl')
    if exposed:
        g.turn(z, [(18.10, 4.08), (18.30, 3.90, 'pearl'),
                   (18.41, 3.77, 'edge')], n=52, top='pearl')
    else:
        g.turn(z, [(18.08, 4.15), (18.18, 4.32, 'giltshade'),
                   (18.32, 4.32, 'gold'), (18.40, 4.20, 'trim')],
               n=52, bottom='gold', top='gold')


def _lily(j):
    x, y, scale, heights, first = GOLDEN[j]
    g = _Solid()
    a, b, c, d = [h/scale for h in heights]
    angle = {3: .060, 4: -.661, 5: -.206, 6: -.323, 14: 1.327, 24: -.19}[j]
    _calyx(g, a, first, angle, True)
    _reed(g, b, a-.1)
    _gold_ring(g, b)
    _reed(g, c, b)
    _gold_ring(g, c)
    _reed(g, d+18.25, c)
    _calyx(g,d,-first,{3:-.638,4:-1.188,5:-.22,6:-.887,14:-.79,24:-.66}[j],False,j==4)
    base = d
    for j0 in range(2):
        a = base-33.50
        b = a-34.19
        c = b-26.17
        _reed(g, a, base, detailed=base > -58)
        _gold_ring(g, a)
        _reed(g, b, a, detailed=a > -58)
        _gold_ring(g, b)
        if c < -145:
            _reed(g, -294., b, False)
            break
        _reed(g, c+18.22, b)
        _calyx(g, c, first, .42, False)
        base = c
    else:
        _reed(g, -294., base, False)
    return g

def _wedge(g, z0, a, halfspan, profile, color, top='pearl'):
    # A separate chamfered voussoir in the scalloped upper course.
    rings = []
    for z,r0,r1,span in profile:
        ring = []
        for u,v in ((0.,-.88),(.10,-1.),(.91,-1.),(1.,-.90),
                    (1.,0.),(1.,.90),(.91,1.),(.10,1.),(0.,.88),(0.,0.)):
            ring.append(_pt(a+halfspan*span*v, r0*(1-u)+r1*u, 0., z0+z))
        rings.append(ring)
    g.loft(rings, color, 'recess', top)


def _stone_cap(g, z, detailed):
    # The crown datum is the upper edge of the wide lip.
    def wall(a, r, h, k):
        f = _crease(a, -1.54, .18) + .75*_crease(a,-2.21,.10)
        return r - (.12 if k>5 else .024)*f, h - (.14 if k>4 else .028)*f
    g.turn(z, [(-8.06, 6.19), (-7.83, 6.47,'stone'),
               (-7.73, 6.88,'recess', False), (-7.54, 6.99,'pearl'),
               (-7.28, 6.94,'edge'), (-7.05, 6.88,'stone'),
               (-6.93, 6.72,'recess'), (-4.34, 7.92,'stone'),
               (-4.02, 8.16,'stone')], n=48)
    if detailed:
        for k in range(16):
            a = TAU*k/16-.176
            shift = .22 if k in (7,14) else 0.
            _wedge(g,z,a,TAU/32,[
                (-7.19+shift,6.46,6.79,.89),
                (-7.04+shift,6.40,7.24,.924),
                (-4.54,7.11,8.46,.948),
                (-4.24,7.19,8.49,.930)],
                'sunstone' if k%4==1 else 'pearl')
        for k in range(8):
            a = TAU*k/8-.178
            _wedge(g,z,a,.036,[(-6.64,6.92,7.54,.30),(-6.36,7.02,7.63,1.),
                   (-6.05,7.23,7.81,.36)],'stone','edge')
    g.turn(z, [(-4.54, 7.94), (-4.42, 8.62, 'giltshade',False),
               (-4.27, 8.74, 'gold'), (-2.72, 8.88, 'gold'),
               (-2.49, 9.12, 'trim'), (-2.21, 9.19, 'gold')],
           n=48, top='gold', bottom='giltshade')
    g.turn(z,[(-2.52,8.58), (-2.32,9.22,'stone'),
              (-2.17,9.42,'recess'), (-1.93,9.60,'recess'),
              (-.59,11.79,'stone'), (-.32,11.97,'stone'),
              (-.16,11.99,'edge'), (.035,11.90,'pearl'),
              (.33,11.61,'pearl'), (.75,11.11,'sunstone'),
              (3.82,9.14,'sunstone'), (4.02,8.95,'stone'),
              (4.16,8.78,'stone'), (4.27,8.61,'pearl'),
              (4.54,8.61,'edge'), (4.69,8.38,'stone'),
              (4.76,7.92,'pearl')], n=64, warp=wall)
    if detailed:
        # Small curved shoulders stepping over the conical bevel.
        for k in range(6):
            a = TAU*k/6-.81
            _wedge(g,z,a,.079,[(.10,10.01,11.86,1.),
               (1.11,9.84,11.37,.83),(2.11,9.65,10.93,.70),
               (2.91,9.38,10.19,.60),(3.81,8.37,9.27,.46)],
               'pearl')


def _fracture(g,z,j):
    # The broken crown is slightly displaced, with an oblique,
    # stepped fracture and two shallow spalls in the outside face.
    offset=(.68,-.28) if j==11 else (-.42,.29)
    phi=0 if j==11 else -.66
    rings=[]
    heights = [4.38,4.78,6.78,7.41, 9.16, 10.92, 12.75,14.21, 16.18,16.41]
    for k,h in enumerate(heights):
        ring=[]
        for i in range(36):
            a=TAU*i/36
            chip=(_crease(a,-2.20,.42)*[0,0,0,.32,.65,.34,.18,.08,.16,.15][k]+
                  _crease(a,-.54,.27)*[0,0,.1,.08,0,0,.23,.38,.48,.59][k])
            r=(6.38 if k<9 else 6.22)-chip
            dx,dy,dz = _pt(a+phi,r,0,h)
            v=(.30*sin(7*a+.72)-.21*cos(11*a)+.10*sin(15*a)+
               .88*cos(a) + 1.04*sin(a+1.51))
            layer=[0.,0.,.11,.14,.12,.18,.20,.51,1.,1.][k]
            ring.append((dx + offset[0]*(h-4.)/12.,dy + offset[1]*(h-4.)/12.,
                         z+h+v*layer))
        rings.append(ring)
    g.loft(rings, ['stone','pearl','pearl','pearl','pearl','pearl',
                  'pearl','stone','edge'],'stone','sunstone',True)
    # Triangulated damage face, with a few pale facets of freshly exposed stone.
    g.f.pop()
    g.tiles.pop()
    g.soft.pop()
    nucleus=len(g.v)
    g.v.append((offset[0]-.05, offset[1]+.51, z+16.13))
    for i in range(36):
        g.face((nucleus-36+i,nucleus-36+(i+1)%36,nucleus),
               'sunstone' if i%7<4 else 'stone')


def _corbel(g,z):
    # The straight broken end projects sideways. The lower arc is a real
    # narrowing cantilever with a radiused arris on each side.
    a=-.06
    rows=[]
    for h, r0, r1, w in [
        (21.05,5.10,6.67,.95), (21.42,5.10,7.06,1.15),
        (22.12,5.10,7.21,1.27), (23.30,5.05,7.60,1.32),
        (24.62,5.05,8.21,1.33), (25.82,5.05,8.97,1.34),
        (26.91,5.05,9.93,1.33), (27.89,5.05,11.20,1.33),
        (28.69,5.05,12.70,1.31), (29.31,5.05,14.52,1.31),
        (29.62,5.05,15.62,1.29), (30.26,5.05,16.06,1.29)]:
        rows.append([_pt(a,x,v,z+h) for x,v in (
            (r0,-w+.15),(r0+.17,-w),(r1-.24,-w),(r1,-w+.21),
            (r1,w-.21),(r1-.24,w),(r0+.17,w),(r0,w-.15))])
    g.loft(rows, ['stone']*(len(rows)-1), 'recess','pearl')
    rows=[]
    for h, dx, dw in [(29.89,-.24,-.11),(30.16,0.,0.),(31.68,0.,0.),
                      (31.87,-.18,-.08)]:
        tip=17.13+dx
        w=2.12+dw
        rows.append([_pt(a,x,v,z+h) for x,v in (
            (5.25,-w+.25),(5.49,-w),(tip-.30,-w),(tip,-w+.24),
            (tip,w-.22),(tip-.32,w),(5.40,w),(5.25,w-.17))])
    g.loft(rows, ['stone','pearl','edge'], 'recess', 'pearl')


def _block(g,z):
    # Lower half with shallow lancet mouldings.
    n=8
    cuts=(-.50,-.397,-.37,-.336,-.176,0.,.176,.336,.37,.397)
    rows=[]
    for h, amp, neck, foot in (
        (6.10,0,1,0),(6.60,.18,1,0),(6.82,1,1,0),(15.01,1,1,0),
        (16.52,1,.90,0),(17.48,.64,.54,0),(18.06,.4,.34,0),
        (18.28,.08,.22,0),(24.92,.06,.22,0),(25.61,.68,.51,0),
        (26.03,.79,.65,0),(26.65,1,.78,.21),
        (27.22,1,.82,.53),(28.78,1,.96,.88),(29.62,1,1,.99),
        (30.44,.4,1.,1.)):
        ring=[]
        for i in range(n):
            for da in cuts:
                k = max(0., 1.-abs(abs(da)-.37)/.038)
                r = 6.45 - .208*k*amp - (.044 if abs(da)<.37 else 0.)*amp
                a = (i + da*(.54 +.46*neck)+.19)*TAU/n
                ring.append(_pt(a, r, 0, z+h + .48*foot*cos(da*TAU)))
        rows.append(ring)
    g.loft(rows, 'pearl', 'stone','pearl', True)


def _vine(g,z):
    # Elongated stone blades returning to the shaft at different heights.
    for k in range(6):
        a = TAU*k/6 - 1.04
        rows = []
        for h,w,d,slip in [
            (31.52,1.05,.44,0), (32.04,1.14,.34,0),
            (32.79,.79,.29,.01), (33.88,.53,.31,.02),
            (34.89,.34,.22,.02), (35.26,.07,.06,.03)]:
            rows.append([_pt(a+slip,6.37+p*d,w*v,z+h)
                         for p,v in ((-.29,-1),(.28,-1),(.95,-.46),
                                     (1.,0.),(.84,.51),(.23,1.),(-.28,1.))])
        g.loft(rows, 'pearl', 'stone','pearl', True)
    for k in range(4):
        a = TAU*k/4-1.04
        for hand in (-1,1):
            rows=[]
            for h,da,w,d in (
                (43.67,.71,.028,.04),(44.41,.56,.24,.14),
                (45.06,.38,.33,.18),(46.11,.26,.37,.17),
                (47.29,.13,.31,.135),(48.12,.05,.224,.10),
                (48.92,.004,.041,.04)):
                aa=a+hand*da
                rows.append([_pt(aa,6.416+u*d,w*v,z+h)
                             for u,v in ((-.62,-1.),(.25,-1.),(.96,-.58),
                                         (1.,.31),(.46,.87),(-.57,.87))])
            g.loft(rows, 'pearl', 'stone','pearl', True)


def _body(g,z,bracket,detail=True):
    g.turn(z,[(-39.65,6.27),(-38.20,6.45,'pearl'),
              (-14.43,6.45,'pearl'),(-13.78,6.51,'stone'),
              (-13.50,7.89,'stone',False),(-13.28,8.19,'edge'),
              (-12.08,8.19,'pearl'),(-11.90,7.93,'edge'),
              (-11.84,6.14,'stone',False),(-11.59,5.64,'pearl'),
              (-11.43,5.41,'stone'),(-7.43,5.41,'stone'),
              (-7.37,6.21,'recess',False),(-7.26,6.38,'stone'),
              (-6.19,7.66,'stone'),(-5.81,7.79,'recess'),
              (-5.58,7.76,'edge'),(-4.28,6.32,'sunstone'),
              (-3.98,6.09,'edge'),(-3.84,5.40,'stone',False),
              (.51,5.40,'stone'),(.71,5.62,'pearl'),(.98,6.17,'stone'),
              (1.17,7.95,'stone',False),(1.32,8.18,'edge'),
              (2.65,8.18,'pearl'),(2.86,7.90,'pearl'),
              (3.04,7.23,'sunstone',False),(3.33,7.02,'stone'),
              (6.11,6.74,'sunstone'),(6.33,6.64,'pearl'),
              (6.48,6.40,'stone')],n=48)
    if detail:
        for k in range(10):
            a=TAU*k/10-.248
            for h in (-11.95,-4.24):
                _wedge(g,z,a,.044,[(h,5.14,5.50,.95),
                        (h+.26,5.12,5.65,1.),(h+4.61,5.12,5.66,1.),
                        (h+4.93,5.16,5.54,.96)],'pearl')
        _block(g,z)
    else:
        g.turn(z,[(6.10,6.46),(30.54,6.46,'pearl')],n=32)
    g.turn(z,[(29.76,6.34),(29.94,6.81,'stone'), (30.12,8.18,'recess',False),
              (30.33,8.30,'edge'),(31.56,8.30,'pearl'),
              (31.72,8.14,'edge'),(31.93,6.46,'sunstone',False)],n=48)
    if bracket:
        _corbel(g,z)
    def chips(a,r,h,k):
        u=1.-abs(h-45.7)/9.
        notch=_crease(a,-2.16+.10*(h-44),.17)*max(u,0.)
        notch+=.39*_crease(a,-.89-.050*(h-44),.21)*max(0.,1.-abs(h-47)/7.)
        return r-.32*notch, h+.18*notch
    g.turn(z,[(h,6.445,'pearl') for h in
              (31.46,37.01,39.92,41.47,42.88,44.98,46.19,47.56,49.75,52.27,57.69)],
           n=56, warp=chips)
    if detail:
        _vine(g,z)
    _stone_cap(g,z+65.26,detail)


def _ruin(j):
    x,y,s,cap,stub,bracket,a=BROKEN[j]
    g=_Solid()
    top=cap/s
    if stub:
        _fracture(g,top,j)
    for level in range(2):
        _body(g,top-65.26-103.64*level,bracket,level==0)
    g.turn(0,[(-302.,6.45),(top-207.61,6.45,'stone')],n=36)
    return g


def build(col, mats, period=1714.0, repeats=range(0,5)):
    """Link movable local assemblies. Replicas share vertex/normal data."""
    import bpy
    result=[]
    replicas=tuple(repeats)
    for style,table,make in (('Palmette',GOLDEN,_lily),('Ruin',BROKEN,_ruin)):
        for j,row in table.items():
            x,y,scale=row[:3]
            mesh=make(j).mesh(f'{style} {j:02} | Turnings and reliefs',mats)
            for lap in replicas:
                name=f'{style} {j:02} | {lap:+03}'
                mount=bpy.data.objects.new(name,None)
                col.objects.link(mount)
                mount.empty_display_type='PLAIN_AXES'
                mount.empty_display_size=4.
                mount.location=(x,y+period*lap,0.)
                mount.rotation_euler.z=0. if j in GOLDEN else row[-1]
                mount.scale=(scale,scale,scale)
                mount['anchor_id']=j
                mount['cycle']=lap
                ob=bpy.data.objects.new(name+' | Carving',mesh)
                col.objects.link(ob)
                ob.parent=mount
                if j==4:ob['lily_socket']=1.
                result.append(mount)
    return result
