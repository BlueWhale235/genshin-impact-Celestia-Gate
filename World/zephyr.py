"""Sky optics in three dimensions. Scattering per surface vertex and a
different wind curve per cloud, expressed in an angular sky reference."""
from pathlib import Path
import numpy as np, bpy
from enamel import Graph
from masonry import place
from ribbon import ZOOM
from dolly import FX,FZ,TAN
folder=Path(__file__).resolve().parent/'clouds'
def mist_mat(title,tag):
    g=Graph('云层  /  '+title,'d7eff9')
    col=g.n('Attribute');col.attribute_name='ScatteredLight'
    a=g.n('Attribute');a.attribute_name='OpticalDensity'
    energy=col.outputs['Vector']
    density=a.outputs['Fac']
    front=g.minus(1.,g.geo.outputs['Backfacing'])
    f=g.times(density,front)
    if tag in ('drift','wake'):f=g.times(f,.79 if tag=='wake' else .81,True)
    else:
        p=g.n('TexCoord').outputs['Object']
        if tag in ('pearl','petal'):
            grain=g.noise(p,.021,3.7,.61)
            f=g.times(f,g.mad(grain,.65,.61),True)
        if tag=='crest':
            grain=g.noise(p,.018,4.3,.64)
            f=g.times(f,g.mad(grain,.42,.79),True)
        surface=g.mad(g.noise(p,.041,4,.59),.058,.97)
        energy=g.scale(energy,surface)
    trans=g.n('BsdfTransparent')
    g.assign(trans.inputs[0],g.minus(1.,f))
    return g.finish(g.shader(g.glow(g.scale(energy,f)),trans.outputs[0]))
def setup(col,anchor):
    for i,(tag,title) in enumerate([('drift','流羽'),('wake','流云'),('pearl','一斛珠'),('petal','缀玉'),('jet','东风'),('gust','雪羽'),('rain','西岸'),('crest','海心'),('shore','碧浪'),('island','碎洲')]):
        with np.load(folder/('hd_'+('drift51' if tag=='drift' else tag)+'.npz')) as a:
            v=np.ascontiguousarray(a['vs'],'f');tri=np.ascontiguousarray(a['fs'],'i')
            e=np.ascontiguousarray(a['ab'],'f');t=np.ascontiguousarray(a['tau'],'f')
            center=a['center']
            d=float(a['depth'])
        m=bpy.data.meshes.new('晴昼   /   '+title+'  体积')
        m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
        m.loops.add(tri.size);m.loops.foreach_set('vertex_index',tri.ravel())
        m.polygons.add(len(tri));m.polygons.foreach_set('loop_start',np.arange(0,tri.size,3,dtype=np.int32))
        m.polygons.foreach_set('use_smooth',np.ones(len(tri),np.bool_))
        m.update(calc_edges=True)
        m.attributes.new('ScatteredLight','FLOAT_VECTOR','POINT').data.foreach_set('vector',e.ravel())
        m.attributes.new('OpticalDensity','FLOAT','POINT').data.foreach_set('value',t)
        m.materials.append(mist_mat(title,tag))
        o=place(col,'高空  /  '+title,m);o.parent=anchor
        o.visible_shadow=False
        def key(f,x,y,s=1.,h=1.):
            dz=-y*1.5*d/(FZ*ZOOM)
            dx=x*1.5*d/(FX*ZOOM)
            o.location=(center[0]+dx,center[1]-dz*TAN,center[2]+dz)
            o.scale=(s,s,h)
            o.keyframe_insert('location',frame=f)
            o.keyframe_insert('scale',frame=f)
        if tag=='crest':
            for k in [(1,9,30,.887,.836),(420,-3,43,.83,.806),(905,-7,22,.968,.906),(1460,1,-33,1.175,1.42),
                      (1715,5,-41,1.212,1.53),(2092,4,-35,1.175,1.415),(2492,4,1,1.,.993),(2992,1,29,.856,.647),
                      (3054,0,28,.897,.651),(3110,0,21,.904,.708),(3190,0,4,.986,.915),(3239,0,1,.947,.954),
                      (3318,0,0,1.,1.),(3415,-1,0,1.,1.),(3600,-2,-2,1.,1.044)]:key(*k)
        elif tag in ('pearl','petal'):
            for k in [(1,-14,-1,.7,.7),(671,-14,2,.96,.99),(1715,3,2,1.08,1.1),(2492,3,1,.837,.892),(3000,3,0,1.17,1.18),(3220,0,0,1.,1.),(3430,-2,1,.83,.85),(3600,-3,2,.745,.706)]:key(*k)
        elif tag in ('drift','wake'):
            key(1,-6,2);key(1300,-1,-4);key(2400,4,-1);key(3180,0,0);key(3600,-4,-1)
        else:
            a=1 if i%2==0 else -1
            dx=1.8 if tag in ('gust','jet') else 3.8
            key(1,a*dx,2,1.04,1.05);key(1100,-a*dx,4,1.036,1.025);key(2073,-a*dx,-2,1.,1.027)
            key(3043,0,0);key(3440,a*.8,-.5);key(3600,a*1.,-.725)
