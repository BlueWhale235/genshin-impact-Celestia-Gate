"""Volumetric sculptures. Each cloud is a closed surface with optical density
integrated along three sets of rays. Everything saved here is geometry."""
from pathlib import Path
from math import pi,cos,sin
from random import Random
import bpy, numpy as np
from enamel import Graph
from dolly import FX,FZ,CX,CY,TAN,OFF
from masonry import place
base=Path(__file__).resolve().parent/'clouds'
def cloud_surface(layer):
    g=Graph('云层  /  '+layer,'ecf5fb')
    at=g.n('Attribute');at.attribute_name='OpticalDepth'
    sun,high,sky=g.split(at.outputs['Vector'])
    tc=g.n('TexCoord')
    h=g.split(tc.outputs['Generated'])[2]
    coord=tc.outputs['Object']
    detail=g.noise(coord,.044,5,.595,.064)
    b=g.plus(g.plus(g.times(.204,sun),g.times(.157,high)),g.plus(g.times(.082,sky),g.times(.598,h)))
    b=g.plus(b,g.mad(detail,.268,-.134),True)
    pal={
        '高积云':[(0,'afd4e9'),(.28,'a6cde6'),(.455,'b3d6ea'),(.55,'c3dfef'),(.642,'ddebf4'),(.749,'edf5f9'),(.87,'fffaf6'),(1,'ffffff')],
        '逆光云':[(0,'bde1f2'),(.34,'bfdef6'),(.475,'cde8f7'),(.61,'d8effa'),(.74,'fffdfd'),(.832,(1.055,1.054,1.13)),(1,(1.29,1.28,1.32))],
        '低层云':[(0,'7daede'),(.23,'9cc2ea'),(.46,'acd2ee'),(.56,'bedbf4'),(.68,'c6ddec'),(.88,'e6ece5'),(1,'fff4e0')],
        '远积云':[(0,'b8d6f1'),(.28,'b6dff8'),(.47,'cce7f8'),(.57,'d6eefb'),(.648,'edf4fd'),(.791,'fffdfa'),(1,(1.11,1.08,1.08))]
    }
    c=g.ramp(b,pal[layer],'冰晶 · 多次散射','LINEAR')
    if layer=='低层云':
        dep=g.dep
        iz=g.split(g.incoming)[2]
        near=g.remap(iz, .018,.209,True)
        c=g.mix(g.mad(near, .55,.13),c,'d2e0f0')
        c=g.mix(g.remap(dep,399,129,True),c,'cfdef1')
        c=g.mix(g.times(g.remap(dep,920.,2450.,True),.34),c,'a8c9eb')
        c=g.mix(g.times(g.remap(iz,.01,.17,True),.59),c,'d5e4f4')
        bank=g.remap(dep,1900.,630.,True)
        mist=g.times(bank,g.remap(iz,-.055,.123,True))
        c=g.mix(g.times(.22,mist),c,'d3e4f7')
        # Cool shadow below each billow, warm ice crystals on its crest.
        mass=g.noise(g.mul(g.pos,(.009,.009,.016)),1.,4.,.58)
        hue=g.mix(g.remap(mass,.26,.76,True),'b6d6f5','fff8ef')
        c=g.mix(g.times(.42,bank),c,hue)
        crest=g.times(g.remap(h,.48,.91,True),g.remap(iz,.17,.034,True))
        c=g.mix(g.times(.34,crest),c,g.mix(detail,'8ac2ef','fff9ee'))
        distant=g.remap(dep,900.,1830.,True)
        c=g.mix(g.times(distant,.20),c,g.mix(g.remap(detail,.39,.66,True),'9fc9ef','f4eddd'))
    else:
        x,y,z=g.split(g.incoming)
        r=g.remap(z,-.16,.012,True)
        c=g.mix(g.times(r,.69),c,'96ceee')
        if layer=='远积云':
            dusk=g.remap(z,-.26,-.05,True)
            c=g.mix(g.mad(dusk,.61,.05),c,g.mix(g.remap(z,-.24,-.051,True),'d0e2ec','7bb4e4'))
        if layer=='高积云':
            c=g.scale(c,g.mad(g.split(tc.outputs['Generated'])[0],.111,.932))
    return g.finish(g.glow(c))
def build(col,cam):
    surfaces={k:cloud_surface(k) for k in ('高积云','逆光云','低层云','远积云')}
    memo={}
    def sculpt(form,layer):
        if (form,layer) in memo:return memo[(form,layer)]
        file=base/(form+'.npz')
        with np.load(file) as data:
            v=np.ascontiguousarray(data['vs'],dtype=np.float32)
            f=np.ascontiguousarray(data['fs'],dtype=np.int32)
            ab=np.ascontiguousarray(data['ab'],dtype=np.float32)
        m=bpy.data.meshes.new(layer+'   ·   '+form)
        m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
        m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.ravel())
        m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(0,f.size,3,dtype=np.int32))
        m.polygons.foreach_set('use_smooth',np.ones(len(f),np.bool_))
        m.update(calc_edges=True)
        attr=m.attributes.new('OpticalDepth','FLOAT_VECTOR','POINT')
        attr.data.foreach_set('vector',ab.ravel())
        m.materials.append(surfaces[layer])
        memo[form,layer]=m
        return m
    def add(name,form,layer,scale=1.,a=0.):
        o=place(col,name,sculpt(form,layer),scale=scale,angle=a)
        o.visible_shadow=False
        return o
    root=place(col,'晴空  /  Sky frame',None)
    root.empty_display_size=.1
    root.hide_select=True
    con=root.constraints.new('COPY_LOCATION');con.target=cam
    def sky(name,form,layer,x,y,w,h,dist=5200,a=0,keys=None,depth=.54):
        s=dist/FX
        o=add(name,form,layer,(w*s,w*s*depth,h*s),a)
        o.parent=root
        def pos(u,v):
            z=(CY-v)*dist/FZ
            return ((u-CX)*s,dist-z*TAN,z)
        if keys is None:o.location=pos(x,y)
        else:
            for t,u,v in keys:
                o.location=pos(u,v)
                o.keyframe_insert('location',frame=t-OFF)
        return o
    def wind(name,form,layer,seq,dist=5240.,a=0.,depth=.53):
        # An expanding pocket of warm air forms a cumulus turret. Its centroid,
        # footprint and vertical extent run on independent cubic curves.
        t,x,y,w,h=seq[0]
        o=sky(name,form,layer,x,y,w,h,dist,a,[(t,x,y) for t,x,y,w,h in seq],depth)
        for t,x,y,w,h in seq:
            o.scale=(w*dist/FX,w*dist*depth/FX,h*dist/FX)
            o.keyframe_insert('scale',frame=t-OFF)
        return o
    import zephyr
    zephyr.setup(col,root)
    rng=Random(90241)
    # The cloud floor is made of true banks all along the route. The most
    # distant masses are broader to avoid regular stripes at the horizon.
    for k in range(4):
        rng=Random(90243)
        for i in range(275):
            y=275.+k*1714.+rng.random()*1714.
            x=rng.uniform(-950.,950.)
            s=rng.uniform(.156,.615)
            if i%4==0:x=rng.uniform(-286.,286.);s*=.7
            h=rng.uniform(.2,.49)*(.84 if abs(x)<180 else 1.14)
            height=-rng.uniform(17.,81.)-(32. if abs(x)<160 else 0.)
            o=add('瀚海  /  Bank %02d·%03d'%(k,i),rng.choice(['low','drift']),'低层云',(s,s*rng.uniform(.66,1.13),h),rng.uniform(-pi,pi))
            o.location=(x,y,height-h*72.-(66. if x>160. else 23.))
            o.display_type='BOUNDS'
    # Distant small wavelets break up the horizon.
    for j in range(264):
        x=rng.uniform(-2900.,2900.)
        y=rng.uniform(1850.,3510.)
        h=rng.uniform(.32,.79)
        s=rng.uniform(.35,.978)
        obj=add('碎浪  /  Surf %03d'%j,rng.choice(['low','drift']),'低层云',(s,.74*s,h),rng.uniform(-pi,pi))
        obj.parent=root
        obj.location=(x,y,rng.uniform(-133.,36.)-h*67.+53.*sin(.008*x)*cos(.003*y))
        obj.display_type='BOUNDS'
    return root
import math
