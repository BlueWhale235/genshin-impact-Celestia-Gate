"""Indirect illumination in cylindrical UV coordinates, shared by all repeats.
The axis of the shaft, its world height and its local mouldings define the
unfolding. No camera inputs or time-varying texture coordinates are used."""
from pathlib import Path
import json,os,bpy
here=Path(__file__).resolve().parent/'maps'
table=here/'PaleGold.json'
layout={int(i):v for i,v in json.loads(table.read_text()).items()} if table.exists() else {}
if os.getenv('UNLIT'):layout={}
# The most distant towers have cooler stone. The cushion of reflected
# skylight raises the shadows on the last few rows of the outer circuit.
glazes={
    27:('d2d9f6',.66),29:('96d5fe',.86),30:('fff5eb',.51),
    31:('749ec2',.67),26:('83c1df',.43),21:('90b9d0',.16),20:('d8ebfc',.42),
    25:('e8ebf7',.34)}
def set_islands(sc):
    if not layout:return
    for c in sc.collection.children:
        if c.name[:2] not in ('02','03'):continue
        for o in c.objects:
            if o.type!='MESH':continue
            i=int(o.name.split('/')[1].split('·')[0]) if c.name[:2]=='02' else o.parent['anchor_id']
            if i in (0,1,13):o['far_silhouette']=1.0
            if i==17:o['island_lantern']=1.
            if i==2:o['island_drum']=1.0
            if i in (0,2,12,15):o['island_eaves']=1.0
            if i==15:o['outer_tower']=1.0
            if i==30:o['west_balcony']=1.0
            if i in (12,25,26,31):o['blue_towers']=1.0
            if i==7:o['small_lantern']=1.0
            if i in layout:
                o['island_uv']=list(layout[i][:3])
                o['island_scale']=layout[i][3]
                o['island_carving']=list(layout[i][4:7])
            if i in glazes:
                from enamel import css
                tone,amt=glazes[i]
                o['island_air']=list(css(tone));o['island_reflex']=float(amt)
def texture(file):
    image=bpy.data.images.load(str(here/file),check_existing=True)
    image.alpha_mode='CHANNEL_PACKED'
    image.colorspace_settings.name='sRGB'
    return image
def surface(g,metal,lit,ambient):
    if not layout:return lit,ambient
    def prop(key,label,vector=True):
        a=g.n('Attribute',label)
        a.attribute_type='OBJECT';a.attribute_name='island_'+key
        return a.outputs['Vector' if vector else 'Factor']
    dv=prop('scale','UV • height',False)
    uo,vo,du=g.split(prop('uv','UV • longitude'))
    rad,turn,lift=g.split(prop('carving','UV • moulding and rake'))
    origin=g.n('ObjectInfo').outputs['Location']
    x,y,_=g.split(g.vec('SUBTRACT',g.pos,origin))
    z=g.split(g.pos)[2]
    phi=g.math('ARCTAN2',x,g.times(y,-1.))
    r=g.vec('LENGTH',g.join(x,y,0.))
    skew=g.mad(g.times(r,rad),.74,-.74)
    phi=g.mad(skew,g.math('SINE',g.minus(phi,turn)),phi)
    rake=g.math('MAXIMUM',-.157,g.math('MINIMUM',.445,g.times(z,lift)))
    h=g.mad(r,rake,z)
    st=g.join(g.mad(phi,du,uo),g.mad(h,dv,vo),0.)
    tex=g.n('TexImage','Pale gold • reflected light')
    tex.image=texture('PaleGold.png');tex.extension='CLIP'
    tex.interpolation='Linear'
    g.link(st,tex.inputs[0])
    color=tex.outputs[0]
    support=g.times(g.remap(g.abs(phi),2.44,2.32,True),g.math('GREATER_THAN',dv,.00001))
    wt=g.times(support,tex.outputs[1])
    strength=float(os.getenv('PATINA','.934'))
    blend=g.times(wt,strength if not metal else strength*.88)
    # Recover the warm component from the matte glaze. A small fraction
    # of direct sunlight remains for relief, grain and moving self-shadows.
    lit=g.mix(blend,lit,g.mul(color,(1.035,1.017,1.002)))
    ambient=g.mix(blend,ambient,g.mul(color,(1.399,1.24,1.095)))
    drum=prop('drum','东阙 • 檐底天光',False)
    shade=g.times(drum,g.remap(g.split(ambient)[0],.49,.145,True))
    ambient=g.mix(shade,ambient,g.mul(ambient,(.72,.846,.946)))
    bare=g.times(drum,g.minus(1.,wt))
    edge=prop('eaves','柔光 • 悬檐',False)
    miss=g.times(edge,g.remap(wt,.87,.06,True))
    ceiling=g.times(miss,g.remap(g.split(g.norm)[2],.14,-.27,True))
    ambient=g.mix(ceiling,ambient,'445d8f')
    lit=g.mix(ceiling,lit,'415b8b')
    low=g.times(g.remap(z,-5.,3.,True),g.remap(z,26.,19.,True))
    side=g.times(g.times(drum,low),g.times(g.remap(x,1.,4.,True),g.remap(x,24.,18.,True)))
    ambient=g.mix(side,ambient,'fff2dd')
    lit=g.mix(side,lit,'efd6c9')
    # Skylight across the blind side of the east lantern, including soffits.
    lantern=prop('lantern','东亭 • 天光',False)
    # Let the actual lower columns cast their own shadows.
    reveal=g.times(lantern,g.remap(z,102.,81.,True))
    sunward=g.remap(g.split(g.norm)[0],-.72,.32,True)
    lit=g.mix(reveal,lit,'ffe8d0')
    ambient=g.mix(reveal,ambient,g.mix(sunward,'798eae','a2adc4'))
    wrap=g.times(lantern,g.remap(wt,.95,.26,True))
    cool=g.mix(g.remap(g.split(g.norm)[2],-.75,.14,True),'798bad','8192b1')
    ambient=g.mix(wrap,ambient,cool)
    lit=g.mix(wrap,lit,'fbe7d4')
    ambient=g.mix(lantern,ambient,g.vec('MAXIMUM',ambient,'798dad'))
    reflected=prop('air','Colour of the outer stone')
    amount=prop('reflex','Indirect skylight',False)
    return g.mix(amount,lit,reflected),g.mix(amount,ambient,g.mul(reflected,(1.33,1.2,1.08)))
