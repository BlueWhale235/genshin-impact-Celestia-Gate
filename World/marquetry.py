"""Four carved flights. One orthographic chart in stone coordinates.

The verges are full relief, reconstructed from the difference in glints on
the opposed sides of a measured repeat. They have 3D returns and closed bases.
The 1320 x 2368 glaze is a fixed UV material derived from many observations of
the same motifs on different stones. It contains no environment or animation.
"""
from pathlib import Path
from functools import lru_cache
import bpy
import numpy as np
import enamel
maps=Path(__file__).resolve().parent/'maps'

def material():
    g=enamel.Graph('桥石  /  雕云石 · 螺钿','fce4d2')
    uv=g.n('UVMap','一组四块  /  Bay coordinates')
    uv.uv_map='Bay'
    tex=g.n('TexImage','玫瑰石  /  Inlay')
    tex.image=bpy.data.images.load(str(maps/'Way_Carving.png'),check_existing=True)
    tex.interpolation='Cubic'
    tex.extension='EXTEND'
    g.assign(tex.inputs['Vector'],uv.outputs[0])
    c=tex.outputs['Color']
    x,y,_=g.split(g.pos)
    # The embossed outer strips use the atlas. The flagstone faces
    # have a separate stone tone, and a single actual cut arris.
    nx,ny,_=g.split(g.norm)
    tone=g.n('Attribute','铺石 · 本色')
    tone.attribute_name='stone_tone'
    tone=tone.outputs['Fac']
    center=g.remap(tone,.01,.25,True)
    stone=g.scale('ffe5d0',tone)
    bevel=g.times(g.remap(nx,-.031,-.109,True),g.remap(x,-2.893,-2.827,True))
    stone=g.mix(bevel,stone,'a36d75')
    stone=g.mix(g.times(.48,g.remap(g.dep,45.,110.,True)),stone,g.scale('ffe6ce',tone))
    stone=g.mix(g.remap(x,-2.842,-2.895,True),stone,'ffefd7')
    stone=g.mix(g.remap(nx,.01,.09,True),stone,'fff5d7')
    stone=g.mix(g.remap(x,2.857,2.896,True),stone,'aa817c')
    stone=g.mix(g.times(.65,g.remap(ny,-.01,-.202,True)),stone,'fff3da')
    stone=g.mix(g.times(.48,g.remap(ny,.01,.211,True)),stone,'ebc3a9')
    c=g.mix(center,c,stone)
    strip=g.times(g.remap(g.abs(x),2.90,2.95,True),g.remap(g.abs(x),3.84,3.74,True))
    c=g.mix(g.times(strip,.26),c,'f7dccf')
    # As the camera approaches the luminous gate the pavers pick up
    # warm reflected light across the neck of the final octagon.
    warmth=g.remap(y,4110.,4177.,True)
    c=g.mul(c,g.mix(warmth,(.994,.987,.987),(1.011,1.019,1.006)))
    # Tiny inclusions in stone. They are evaluated in local units, including
    # while a block is still rising, and stay registered with its edges.
    obj=g.n('TexCoord').outputs['Object']
    fine=g.noise(obj,1.83,4.5,.59)
    broad=g.noise(obj,.42,3.8,.52,.46)
    c=g.scale(c,g.plus(g.mad(fine,.074,.962),g.mad(broad,.098,-.049)))
    # Warm marble scatters light into the channels at grazing incidence.
    distance=g.remap(g.dep,38.,123.,True)
    c=g.mix(g.mad(distance,.215,.039),c,g.mix(warmth,'f7ddcf','fce4d1'))
    reflection=g.key('门光 · 路面',[(642,0.),(4215,0.),(4216,.032),(4218,.057),(4220,.068),(4222,.112),(4223,.094),(4224,.0),(4241,.0)])
    c=g.add(c,g.scale((.041,.928,1.16),reflection))
    normal_light=g.dot(g.norm,tuple(enamel.SUN))
    incidence=g.math('MAXIMUM',normal_light,.066)
    # Painted zenith fill, with enough direct light left for the coping to
    # cast a genuine moving shadow on the carved pavement.
    cold=g.mix(g.remap(g.dep,34.,124.,True),'a889a6','f3dcd5')
    # At the entrance the polished leaves bounce direct light back into
    # the narrow grooves of the lifting stones. Preserve the outer shadows.
    bounce=g.times(g.remap(y,4140.,4170.,True),g.remap(g.abs(x),4.,2.3,True))
    bounce=g.times(bounce,g.remap(g.dep,43.,75.,True))
    cold=g.mix(g.times(bounce,.925),cold,'fffaf4')
    shadowed=g.mul(c,cold)
    direct=g.vec('MAXIMUM',g.vec('SUBTRACT',c,shadowed),0.)
    direct=g.scale(direct,g.over(1.,g.times(6.,incidence)))
    return g.finish(g.shader(g.glow(shadowed),g.diffuse(direct)))

def fascia():
    """Amber bounce in vertical returns. The apron shades toward blue
    on the western side and catches a little of the upper morning sun."""
    g=enamel.Graph('桥石  /  迎光券边','e6c4b3')
    coord=g.n('TexCoord').outputs['Object']
    x,_,z=g.split(coord)
    exposed=g.remap(x,-8.68,-6.60,True)
    east=g.remap(x,6.48,8.68,True)
    edge=g.remap(z,-.48,-.157,True)
    rest=g.n('Attribute','原位分层')
    rest.attribute_name='bed_level'
    narrow=g.remap(rest.outputs['Fac'],-.495,-.417,True)
    under=g.remap(z,-3.72,-3.54,True)
    capital=g.remap(z,-1.31,-1.01,True)
    fine=g.noise(coord,1.05,3.9,.58,.34)
    grain=g.noise(coord,.29,4.8,.62)
    # The skirt has a violet-blue, slightly mottled overbank.
    fall=g.remap(x,-15.2,-8.45,True)
    west=g.mix(fall,'525888','886485')
    west=g.mix(capital,west,g.mix(fall,'5666a4','986f8a'))
    west=g.mix(g.minus(1.,under),west,'6c5e81')
    west=g.mix(g.times(.16,g.remap(g.dep,34.,147.,True)),west,'c2d5e3')
    west=g.mix(g.times(.31,g.remap(z,-.47,-.125,True)),west,'b88ba6')
    band=g.times(g.remap(z,-3.61,-3.83,True),g.remap(z,-4.13,-3.99,True))
    west=g.mix(g.times(.84,band),west,'efcfba')
    web=g.mix(under,'f9ddc9','e9cfbf')
    web=g.mix(capital,web,'f8ded0')
    groove=g.times(g.remap(z,-1.37,-1.22,True),g.remap(z,-.90,-1.08,True))
    web=g.mix(groove,web,'ae8597')
    landing=g.mix(g.remap(g.dep,61.,141.,True),'eed0bc','f5dbca')
    landing=g.mix(g.times(.87,narrow),landing,'8e637b')
    c=g.mix(east,g.mix(exposed,west,landing),web)
    early=g.remap(g.split(g.pos)[1],4130.,4110.,True)
    bounce=g.times(early,g.remap(g.abs(x),8.48,6.94,True))
    c=g.mix(g.times(.74,bounce),c,'f4d6c4')
    bay=g.remap(g.abs(x),6.92,5.26,True)
    band=g.times(bay,g.remap(rest.outputs['Fac'],-.53,-.41,True))
    c=g.mix(g.times(g.times(early,band),g.remap(g.abs(x),.13,1.28,True)),c,'996885')
    front=g.remap(g.split(g.norm)[1],-.87,-.98,True)
    c=g.mix(g.times(front,g.times(narrow,g.remap(g.abs(x),8.56,6.99,True))),c,'885e7e')
    # The concealed return is under a deep cap, not along the walking edge.
    lift=g.n('Attribute','微退 · 托口')
    lift.attribute_name='cap'
    cap=lift.outputs['Fac']
    top=g.remap(rest.outputs['Fac'],-1.116,-1.077,True)
    lower=g.remap(rest.outputs['Fac'],-1.349,-1.291,True)
    line=g.times(lower,g.minus(1.,top))
    stone=g.mix(g.remap(x,-5.4,5.4,True),'eed1c2','f5d9c5')
    stone=g.mix(g.times(.41,g.remap(rest.outputs['Fac'],-.55,-.28,True)),stone,'fff0d6')
    stone=g.mix(line,stone,'996580')
    shadow=g.remap(cap,1.11,1.95,True)
    stone=g.mix(shadow,stone,g.mix(line,'8c6482','725375'))
    c=g.mix(g.remap(cap,.01,.9,True),c,stone)
    c=g.scale(c,g.plus(g.mad(fine,.108,.945),g.mad(grain,.164,-.082)))
    return g.finish(g.glow(c))

def wall():
    g=enamel.Graph('桥石  /  暖色凹边','ddb89f')
    x=g.abs(g.split(g.pos)[0])
    c=g.mix(g.remap(x,5.3,6.9,True),'ebc8b2','ad7e90')
    c=g.mix(g.times(.35,g.remap(g.dep,65.,110.,True)),c,'edc9b3')
    # Warm reflected light reaches the vertical joints between the moving treads.
    c=g.mix(g.times(.83,g.remap(x,3.78,2.96,True)),c,'f7dbc4')
    return g.finish(g.glow(c))

def bearing():
    g=enamel.Graph('桥石  /  暖光承台','f9ddc7')
    p=g.n('TexCoord').outputs['Object']
    x,y,z=g.split(p)
    foot=g.remap(y,.24,2.11,True)
    # Contact warmth on the flat load-bearing shoulder.
    c=g.mix(foot,'fbdfc9','dfb998')
    c=g.scale(c,g.mad(g.noise(p,.64,3.9,.55),.064,.968))
    return g.finish(g.glow(c))

@lru_cache(None)
def heights():
    with np.load(maps/'Way_Emboss.npz') as f:
        return f['heights'].copy()

def carving(b,side,x0,x1,length,section,span=1.):
    """Topological disk with a buried back and a continuous bevel."""
    a=heights()
    steps=(len(a)-1)//4
    width=a.shape[1]
    outer=width-1
    h=a[round(steps*section):round(steps*(section+1))+1]
    if span!=1. or not isinstance(section,int):
        start=round(section*steps)
        steps=round(span*steps)
        h=a[start:start+steps+1]
    x=np.linspace(3.827,7.528,width)
    x[-1]=7.699
    if x0>3.823 or x1<7.703:
        lo=x0+.00008
        hi=x1-.00008
        xs=np.r_[lo,x[(x>lo+.001)&(x<hi-.001)],hi]
        h=np.array([np.interp(xs,x,hs) for hs in h])
        x=xs
        width=len(x)
        outer=width-1
    for j in range(steps+1):
        y=.006+(length-.012)*j/steps
        ids=b.loop([(side*float(u),y) for u in x],-.0016)
        for k,i in enumerate(ids):
            xx,yy,zz=b.verts[i]
            b.verts[i]=(xx,yy,zz+float(h[j,k])*.75)
        if j:
            for k in range(outer):
                quad=(previous[k],previous[k+1],ids[k+1],ids[k])
                b.face(quad if side>0 else quad[::-1],'carving')
        if not j:first=ids
        previous=ids
    border=(first+[first[-1]+j*width for j in range(1,steps)]+
            previous[::-1]+[first[0]+j*width for j in range(steps-1,0,-1)])
    if side<0:border=border[::-1]
    bottom=b.loop([b.verts[i][:2] for i in border],-.062)
    b.join(bottom,border,'rose')
    # Use triangles on the back to avoid degenerate triangulation of
    # the long rows of collinear return vertices.
    centre=b.loop([(side*(x0+x1)*.5,.5*length)],-.062)[0]
    for i,idx in enumerate(bottom):
        b.face((idx,bottom[i-1],centre),'rose')

def register(data,section,length,span=1.):
    # Every flight receives its own strip. The moving approach has the
    # same motif scaled to its measured length along the slope.
    uv=data.uv_layers.new(name='Bay')
    vertices=np.empty((len(data.vertices),3),'f')
    data.vertices.foreach_get('co',vertices.ravel())
    data.attributes.new('bed_level','FLOAT','POINT').data.foreach_set('value',np.ascontiguousarray(vertices[:,2]))
    indices=np.empty(len(data.loops),'i')
    data.loops.foreach_get('vertex_index',indices)
    coords=vertices[indices,:2].copy()
    coords[:,0]=coords[:,0]/15.125+.5
    coords[:,1]=(section+np.clip(coords[:,1]/length,.0011,.9989)*span)*.25
    uv.data.foreach_set('uv',coords.ravel())
    return data
