"""The painted sunlight on the jambs and the inner blue corona. All colours
are gradients of position and incidence, computed in the actual 3D scene."""
from enamel import Graph,css
from dolly import FZ,TAN,CY,END
from math import sqrt
S=.05424
Z=1.766
def radiant(g):
    x,y,z=g.split(g.incoming)
    px=g.times(g.over(x,y),1535.4)
    py=g.mad(g.over(z,y),-1543.,692.38)
    peak=g.key('Exposure front',[(4221,0),(4222,0),(4223,1),(4224,2),(4225,3),(4226,4),(4227,5),(4228,6),(4230,6)])
    top=g.key('Vault',[(4221,288),(4222,288),(4223,228),(4224,163),(4225,110),(4226,10),(4227,-132),(4228,-320)])
    w=g.key('Radiance',[(4221,152),(4222,137),(4223,166),(4224,177),(4225,197),(4226,234),(4227,287),(4228,406)])
    edge=g.key('Beam',[(4221,-4.),(4222,-3.),(4223,9),(4224,16),(4225,19),(4226,38),(4227,65),(4228,110)])
    x0=g.over(g.minus(px,edge),g.minus(w,edge),True)
    cold=g.ramp(x0,[(0,'ffffff'),(.13,'e2f5ff'),(.26,'cbdef9'),(.474,'bbcae3'),(.743,'b0bdd8'),(.926,'f0edf8'),(1,'ffffff')],'初霁')
    warm=g.ramp(x0,[(0,'ffffff'),(.14,'e1ffff'),(.32,'d0f4ff'),(.48,'c5e5fb'),(.711,'b8dffb'),(.839,'cedeF8'),(1,'ffffff')],'天色')
    c=g.mix(g.remap(peak,-.08,2.48,True),cold,warm)
    y0=g.minus(py,top)
    left=g.times(g.remap(px,1.,-8.,True),g.remap(g.minus(y0,g.times(px,1.52)),149.,107.,True))
    left=g.times(left,g.remap(peak,2.5,.18,True))
    c=g.mix(left,c,g.mix(g.remap(peak,0,1.8,True),'a4b9dd','e7f8ff'))
    roof=g.times(g.remap(g.minus(y0,g.times(g.abs(px),.4)),65,13,True),g.remap(peak,4.,.1,True))
    c=g.mix(roof,c,'b6b9d6')
    bright=g.times(g.remap(g.abs(px),g.plus(edge,10),g.plus(edge,1),True),g.remap(y0,8,29,True))
    c=g.mix(bright,c,(1.44,1.73,1.76))
    c=g.mix(g.times(g.remap(py,840,935,True),g.remap(peak,3.,0,True)),c,(1.17,1.15,1.17))
    return c
def material(name,role,tone='fff6e4'):
    g=Graph('门扉   /   '+name,tone)
    x,y,z=g.split(g.pos)
    u=g.times(x,1./S)
    t=g.mad(g.minus(Z,z),1./S,660.)
    h=g.remap(t,315.,850.)
    n0,n1,n2=g.split(g.norm)
    facet=g.remap(n1,-1.,-.52,True)
    inc=g.dot(g.norm,(.622,-.496,.601))
    west=g.remap(u,-56.,-111.,True)
    a=g.abs(u)
    if role=='white':
        c=g.ramp(h,[(0,'ffffef'),(.26,'fffbec'),(.5,'fffaec'),(.747,'fff4e4'),(.88,'fdeddb'),(1,'ffe5cc')],'汉白玉')
        c=g.mix(g.times(.47,facet),c,g.mix(g.remap(inc,.1,.67,True),'af91a5','ffebd7'))
        # Bluish-white fringe on the west return.
        c=g.mix(g.times(.39,g.times(west,g.remap(t,745,418,True))),c,'fffef6')
    elif role in ('reveal','lintel','keystone'):
        base=g.ramp(h,[(0,'ac91a1'),(.203,'a58a9e'),(.378,'b2a7b9'),(.587,'b1a0b6'),(.855,'ac93a6'),(1,'aa8192')],'背光面')
        left=g.remap(u,-62.,-76.,True)
        left=g.times(left,g.remap(t,393.,439.,True))
        c=g.mix(left,base,g.ramp(h,[(.11,'fffaea'),(.65,'fff6e7'),(.92,'f8deca')]))
        if role!='reveal':
            light=g.key('向光',[(4048,.96),(4065,1.),(4068,.75 if role=='keystone' else .12),(4071,.33 if role=='keystone' else 0.),(4076,.04),(4083,0.)])
            c=g.mix(light,c,'f9e2d7')
    elif role=='liner':
        c=g.ramp(h,[(0,'ffe8cc'),(.42,'ffefdf'),(.73,'ffeedd'),(1,'e1bdae')])
        c=g.mix(g.times(.59,facet),c,'af8b99')
    elif role=='panel':
        c=g.ramp(h,[(0,'fad7c4'),(.163,'fce6ce'),(.311,'ffeed9'),(.53,'ffeed9'),(.717,'fce7d0'),(.878,'f5dcc5'),(1,'eecfb5')])
        edge=g.remap(a,34.,74.,True)
        c=g.mix(g.times(edge,.44),c,'f5d4bc')
        c=g.mix(g.times(.42,facet),c,'b59695')
        c=g.mix(g.remap(a,.91,0.,True),c,'e3c7ad')
        n=g.noise(g.pos,1.68,4,.49)
        c=g.scale(c,g.mad(n,.036,.982))
    elif role=='base':
        c=g.ramp(h,[(0,'ffebd8'),(.94,'f5e2d7'),(.972,'ffdeca'),(1,'fbd5be')])
        c=g.mix(g.remap(n2,.11,.87,True),c,'ffefda')
    elif role=='gold':
        c=g.ramp(h,[(.81,'f0c991'),(.935,'d7b381'),(1,'e3ae73')])
        c=g.mix(g.times(facet,.81),c,g.mix(g.remap(inc,.02,.63,True),'ae7659','fff1bd'))
        c=g.scale(c,g.mad(g.noise(g.pos,1.5,4,.39),.176,.915))
    elif role=='linen':
        c=g.mix(g.remap(t,606.,800.,True),'fffcec','fff4d7')
        c=g.mix(g.times(.31,facet),c,'f0cea9')
    elif role=='soffit':
        c=g.mix(g.remap(inc,-.001,.42,True),'aa8291','ffebd7')
        c=g.mix(g.times(west,.47),c,'ffeddd')
    elif role=='engraved':
        c=g.mix(g.remap(inc,-.21,.42,True),'976c78','dcbba6')
        c=g.mix(g.times(west,.67),c,'ffe1ca')
        c=g.mix(g.times(g.remap(a,71.,68.,True),.261),c,'ffe4cc')
    elif role=='rim':c=g.mix(g.remap(t,605.,849.,True),(1.15,1.094,.951),(1.13,.846,.69))
    elif role=='lit':
        c=g.ramp(h,[(.0,'fffdef'),(.68,'fff4e0'),(1,'ffdfc6')])
    elif role=='light':
        return g.finish(g.glow('f5ffff',2.45))
    else:c=tone
    import doorlight
    c=doorlight.glaze(g,c,role)
    # The upper eastern stone casts a diagonal violet penumbra across
    # the door, in its own coordinates. It closes with the arch.
    if role in ('reveal','lintel','keystone','liner','panel','linen','engraved','soffit','shallow'):
        seat=g.key('拱顶遮光',[(4040,.04),(4060,.11),(4066,.18),(4073,.54),(4080,.72),(4092,.985),(4122,1.),(4215,1.),(4221,.94),(4223,0.)])
        angle=g.mad(u,.585,396.5)
        shade=g.remap(g.minus(t,angle),3.,-1.2,True)
        xedge=g.times(g.remap(u,68.,72.,True),g.remap(t,725.,527.,True))
        shade=g.math('MAXIMUM',shade,xedge)
        if role in ('reveal','lintel','keystone'):
            jamb=g.remap(u,-.5,61.,True)
            shade=g.mad(shade,.257,g.mad(jamb,.176,.075),True)
            shade=g.times(shade,g.remap(u,-72.,-35.,True))
            c=g.mix(g.times(.81,seat),c,g.mul(c,(1.044,1.057,1.1)))
        if role=='liner':shade=g.times(shade,.846)
        tint=g.mix(g.remap(t,384.,783.,True),'625d81','825577')
        c=g.mix(g.times(g.times(shade,seat),.629),c,tint)
    if role in ('linen','panel'):
        c=g.mul(c,(1.016,1.026,1.001))
        rising=g.key('拱肩投影',[(4040,0.),(4045,.11),(4050,.42),(4055,.11),(4058,.43),(4061,.82),(4064,.38),(4066,.07),(4070,0.)])
        bound=g.key('阴影下沿',[(4044,793.),(4051,791.),(4056,777.),(4061,710.),(4066,495.),(4070,356.)])
        edge=g.plus(t,g.times(.98,u))
        band=g.times(g.remap(edge,bound,g.minus(bound,4.),True),g.remap(edge,g.minus(bound,49.),g.minus(bound,44.),True))
        c=g.mix(g.times(rising,g.times(band,g.remap(u,21.,28.,True))),c,'593a62')
        # The eastern column occludes the right leaf until it passes the sill.
        cover=g.key('立柱投影',[(4040,0.),(4045,.13),(4050,.91),(4053,.38),(4057,.17),(4064,0.)])
        soft=g.times(g.remap(u,2.,52.,True),g.remap(t,839.,780.,True))
        c=g.mix(g.times(soft,cover),c,'67517b')
    if role=='engraved':
        c=g.mix(g.times(.68,g.remap(t,516.,363.,True)),c,'e2ccc5')
    if role in ('panel','linen','liner','base','engraved'):
        damping=g.key('升起时背光',[(4040,.71),(4050,1.),(4067,1.),(4076,.79),(4087,.26),(4100,.04),(4118,0.),(4215,0.)])
        mul=(.929,.884,.919) if role=='linen' else (.946,.914,.939)
        c=g.mix(damping,c,g.mul(c,mul))
        if role=='linen':
            c=g.mix(g.key('嵌丝反照',[(4040,.245),(4073,.26),(4114,.12),(4215,.085),(4221,0.)]),c,'f6d6be')
    if role=='gold':
        c=g.mul(c,(.971,.965,.973))
        shade=g.times(g.remap(n2,-.43,-.76,True),g.key('莲座底面',[(4040,1.),(4050,1.),(4054,.71),(4057,0.)]))
        c=g.mix(shade,c,'643e50')
    if role in ('panel','linen','base','white','gold'):
        dark=g.mix(g.remap(t,744.,842.,True),'966f70','c69a92')
        shadow=g.key('雕花投影',[(4040,.04),(4057,.04),(4069,.05),(4090,.048),(4215,.056),(4221,.083),(4222,.01),(4224,.01)])
        shade=g.mix(shadow,c,dark)
        direct=g.vec('MAXIMUM',g.vec('SUBTRACT',c,shade),0.)
        power=g.over(1.,g.times(6.,g.math('MAXIMUM',inc,.073)))
        key=g.diffuse(g.scale(direct,power))
        c=shade
    else:key=None
    fill=g.key('霞光',[(4040,.058),(4056,.041),(4072,.033),(4080,.021),(4109,0.),(4215,0.),(4216,.013),(4217,.025),(4218,.025),(4219,.03),(4220,.034),(4221,.038),(4222,.05),(4223,.029),(4224,.039),(4225,.07),(4226,.22),(4228,.99)])
    c=g.add(c,g.scale((.777,.924,.98),fill))
    if role in ('linen','panel','reveal','keystone','lintel','liner','soffit','base','gold','shallow','engraved','rim'):
        beam=radiant(g)
        w={'linen':[.658,.914,.973,.99,1.,1.,1.],'panel':[1.,1.,1.,1.,1.,1.,1.],'liner':[.73,.97,.99,1.,1.,1.,1.],
           'soffit':[.46,.62,.89,.99,1.,1.,1.],'base':[.31,.47,.87,.99,1.,1.,1.],'gold':[.24,.48,.87,.99,1.,1.,1.]}.get(role,[.25,.38,.71,.81,.98,1.,1.])
        weight=g.key('门隙',[(4221,0.),*enumerate(w,4222)])
        c=g.mix(weight,c,beam)
    em=g.glow(c)
    return g.finish(em if key is None else g.shader(em,key))
