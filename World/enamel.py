"""Daylight, distance air and brushed marble. Pure native shader graphs."""
from math import pi,sqrt
import bpy
from mathutils import Vector
SUN=Vector((1.,-.796,.956)).normalized()
def css(s):
    def dec(x):
        u=x/255
        return ((u+.055)/1.055)**2.4 if u>.04045 else u/12.92
    return tuple(dec(x) for x in bytes.fromhex(s.lstrip('#')))
def cv(c):
    if isinstance(c,str):return (*css(c),1.)
    if isinstance(c,tuple) and len(c)==3:return (*c,1.)
    if isinstance(c,(int,float)):return (c,c,c,1.)
    return c
class Graph:
    """Small construction helpers. All live animation stays in the .blend."""
    def __init__(s,name,swatch='ead7c9'):
        s.mat=bpy.data.materials.new(name)
        s.mat.diffuse_color=cv(swatch)
        s.mat.use_nodes=True
        s.tree=s.mat.node_tree
        s.tree.nodes.clear()
        if hasattr(s.mat.cycles,'emission_sampling'):s.mat.cycles.emission_sampling='NONE'
        s.out=s.n('OutputMaterial')
        s.geo=s.n('NewGeometry')
        s.pos=s.geo.outputs['Position'];s.norm=s.geo.outputs['Normal'];s.incoming=s.geo.outputs['Incoming']
        s.dep=s.n('CameraData').outputs['View Z Depth']
    def n(s,kind,label=''):
        m=s.tree.nodes.new('ShaderNode'+kind)
        m.label=label
        return m
    def assign(s,sock,v):
        if hasattr(v,'node'):s.tree.links.new(v,sock)
        elif sock.type=='RGBA':sock.default_value=cv(v)
        elif sock.type=='VECTOR' and isinstance(v,str):sock.default_value=css(v)
        elif sock.type=='VECTOR' and isinstance(v,(int,float)):sock.default_value=(v,)*3
        else:sock.default_value=v
    def set(s,nd,**kwargs):
        for key,value in kwargs.items():s.assign(nd.inputs[key],value)
        return nd.outputs[0]
    def link(s,a,b):s.tree.links.new(a,b)
    def math(s,op,*args,clip=False,label=''):
        n=s.n('Math',label);n.operation=op;n.use_clamp=clip
        for k,v in enumerate(args):s.assign(n.inputs[k],v)
        return n.outputs[0]
    def plus(s,a,b,clip=False):return s.math('ADD',a,b,clip=clip)
    def minus(s,a,b,clip=False):return s.math('SUBTRACT',a,b,clip=clip)
    def times(s,a,b,clip=False):return s.math('MULTIPLY',a,b,clip=clip)
    def over(s,a,b,clip=False):return s.math('DIVIDE',a,b,clip=clip)
    def mad(s,a,b,c,clip=False):return s.math('MULTIPLY_ADD',a,b,c,clip=clip)
    def abs(s,a):return s.math('ABSOLUTE',a)
    def vec(s,op,*args,label=''):
        n=s.n('VectorMath',label);n.operation=op
        for k,v in enumerate(args):s.assign(n.inputs[3 if op=='SCALE' and k==1 else k],v)
        return n.outputs[1 if op in ['DOT_PRODUCT','DISTANCE','LENGTH'] else 0]
    def mul(s,a,b):return s.vec('MULTIPLY',a,b)
    def add(s,a,b):return s.vec('ADD',a,b)
    def scale(s,a,k):return s.vec('SCALE',a,k)
    def dot(s,a,b):return s.vec('DOT_PRODUCT',a,b)
    def split(s,v):
        n=s.n('SeparateXYZ')
        s.assign(n.inputs[0],v);return tuple(n.outputs)
    def join(s,*args):
        n=s.n('CombineXYZ')
        for k,v in enumerate(args):s.assign(n.inputs[k],v)
        return n.outputs[0]
    def mix(s,f,c0,c1,mode='MIX',label=''):
        n=s.n('MixRGB',label);n.blend_type=mode
        for i,u in enumerate([f,c0,c1]):s.assign(n.inputs[i],u)
        return n.outputs[0]
    def remap(s,f,a,b,smooth=False,label=''):
        n=s.n('MapRange',label)
        if smooth:n.interpolation_type='SMOOTHSTEP'
        n.clamp=True
        for i,u in enumerate([f,a,b,0.,1.]):s.assign(n.inputs[i],u)
        return n.outputs[0]
    def ramp(s,f,stops,label='',interp='EASE'):
        n=s.n('ValToRGB',label);s.assign(n.inputs[0],f)
        r=n.color_ramp;r.interpolation=interp
        r.elements.remove(r.elements[-1])
        for i,(p,c) in enumerate(stops):
            pt=r.elements.new(p) if i else r.elements[0]
            pt.position=p;pt.color=cv(c)
        return n.outputs[0]
    def noise(s,pos,scale,detail=4.,rough=.55,dist=0.):
        n=s.n('TexNoise')
        for k,v in [('Vector',pos),('Scale',scale),('Detail',detail),('Roughness',rough),('Distortion',dist)]:
            s.assign(n.inputs[k],v)
        return n.outputs[0]
    def glow(s,c,w=1):
        n=s.n('Emission')
        s.assign(n.inputs[0],c);s.assign(n.inputs[1],w)
        return n.outputs[0]
    def diffuse(s,c,norm=None):
        n=s.n('BsdfDiffuse')
        s.assign(n.inputs['Color'],c)
        n.inputs['Roughness'].default_value=0.
        if norm is not None:s.assign(n.inputs['Normal'],norm)
        return n.outputs[0]
    def shader(s,a,b,fac=None):
        n=s.n('AddShader' if fac is None else 'MixShader')
        for i,k in enumerate([a,b] if fac is None else [fac,a,b]):s.assign(n.inputs[i],k)
        return n.outputs[0]
    def key(s,name,pts):
        n=s.n('Value',name)
        x=n.outputs[0]
        for f,v in pts:
            x.default_value=v
            x.keyframe_insert('default_value',frame=f-641)
        return x
    def finish(s,output):
        s.link(output,s.out.inputs[0])
        depth={}
        def visit(a,d):
            if depth.get(a,-1)>=d:return
            depth[a]=d
            for sock in a.inputs:
                for link in sock.links:visit(link.from_node,d+1)
        visit(s.out,0)
        count={}
        for n in list(s.tree.nodes):
            if n not in depth:s.tree.nodes.remove(n);continue
            d=depth[n]
            y=count.get(d,0)
            n.location=(280-d*265,-y)
            count[d]=y+max(230,150+26*sum(i.enabled for i in n.inputs)+29*sum(i.enabled for i in n.outputs))
        for n in s.tree.nodes:n.location.y+=count[depth[n]]*.5
        return s.mat
def sun(col):
    l=bpy.data.lights.new('长明  /  Morning sun','SUN')
    l.energy=pi*6.;l.angle=.0071
    o=bpy.data.objects.new('日光  /  Sun',l)
    o.location=(68.,802.,185.)
    o.rotation_euler=SUN.to_track_quat('Z','Y').to_euler()
    col.objects.link(o)
    return o
paint={
    'stone':('玉石','fee5d3','595889','4e4068'),
    'pearl':('珍珠','ffecdb','706f9d','514472'),
    'sunstone':('暖玉','fee6d0','65618f','463160'),
    'gold':('鎏金','f5c779','8a695d','64484b'),
    'trim':('浅凹','d9b4ae','625879','453356'),
    'recess':('雕刻','e4c4b2','6a5774','433055'),
    'shadow':('券底','b38a93','5c466d','39284e'),
    'edge':('银白','fff5e1','8c86ab','76608c'),
    'rose':('藕色','f6d9cc','636f9b','554475'),
    'amber':('琥珀','cc9145','645058','463044'),
    'azure':('天青','8fbbd1','506896','475888'),
    'giltshade':('青铜','976638','574367','382a44')}
roadpaint={
    'stone':('fce0cf','3e6298'),'sunstone':('faded1','385a91'),'rose':('f6d7c9','375991'),'pearl':('ffe8da','456aa0'),'edge':('ffeedf','4d70ac'),
    'shadow':('946080','283c68'),'recess':('d2948b','354577'),'trim':('dcada1','425789')}
def air(g):
    iz=g.split(g.incoming)[2]
    z=g.split(g.pos)[2]
    depth=g.dep
    # Sunlit dust in the upper colonnades gives way to blue aerial perspective.
    d=g.times(depth,1./2600,True)
    depth_haze=g.ramp(d,[(0.,0.),(.08,.011),(.18,.031),(.26,.058),(.367,.242),(.49,.45),(.55,.551),(.62,.676),(.71,.879),(.86,.954),(1.,.984)],'透视 · 云间','LINEAR')
    depth_haze=g.split(depth_haze)[0]
    h=g.mad(iz,-1.66,.315,True)
    sky=g.ramp(h,[(0.,'cfe0f0'),(.29,'b6d7ff'),(.42,'85bced'),(.6,'6eafe1'),(.79,'5d90ce'),(1.,'3f699e')],'远天','LINEAR')
    dust=g.mix(g.remap(depth,1020,1740,True),'87a0c9',sky)
    # Upper sunlight reveals the profiles of the close colonnades. Only
    # the foundations fade into rolling banks of marine fog underneath.
    pool=g.noise(g.mul(g.pos,(.018,.019,.023)),1.,4.2,.56)
    haze=g.plus(g.times(z,-.00504),g.times(iz,1.36))
    haze=g.plus(haze,g.mad(pool,.331,-.166))
    fog=g.remap(haze,-.354,.883,True)
    fog=g.times(fog,g.remap(depth,142,566,True))
    thin=g.times(g.remap(iz,-.012,.20,True),g.remap(depth,203,335,True))
    fog=g.plus(fog,g.times(g.times(thin,.821),g.minus(1.,fog)))
    eastern=g.times(g.remap(g.split(g.pos)[0],99.,196.,True),g.remap(depth,610.,402.,True))
    fog=g.times(fog,g.mad(g.times(eastern,g.remap(iz,.013,.094,True)),-.21,1.))
    veil=g.mix(g.remap(iz,-.04,.219,True),'c8e1ff','d3e6f4')
    ambient=g.mix(fog,g.scale(dust,depth_haze),veil)
    transmission=g.times(g.minus(1.,fog),g.minus(1.,depth_haze))
    # A blue-white shaft between the far pylons is occluded by every nearby
    # object, including the plinth, gold work and leaves of the entrance.
    xx,yy,zz=g.split(g.incoming)
    u=g.over(xx,yy);v=g.over(zz,yy)
    def bell(p,c,s):
        q=g.mad(p,1./s,-c/s)
        return g.math('EXPONENT',g.times(g.times(q,q),-1.))
    shine=g.plus(g.times(.047,g.times(bell(u,-.01,.155),bell(v,.009,.102))),g.times(.29,g.times(bell(u,-.024,.039),bell(v,.019,.095))))
    shine=g.times(shine,g.remap(depth,287.,891.,True))
    ambient=g.add(g.scale(ambient,g.mad(shine,-.831,1.)),g.scale((.648,.967,1.437),shine))
    transmission=g.times(transmission,g.mad(shine,-.905,1.))
    return ambient,transmission
def build_shader(key,road=False):
    label,lit,tint,bottom=paint[key]
    if road and key in roadpaint:lit,tint=roadpaint[key]
    g=Graph(('桥石 ' if road else '云阙 ')+label+'  /  '+key,lit)
    nx,ny,nz=g.split(g.norm)
    nl=g.dot(g.norm,tuple(SUN))
    metal=key in ('gold','amber','giltshade')
    # Painted blue skylight, lavender bounce, and a warm small diffuse key.
    if road:
        frontal=g.times(g.remap(ny,-.50,-.82,True),g.remap(nx,-.27,-.49,True))
        under=g.mix(g.remap(nz,-.53,-.04,True),bottom,'786992')
        dark=g.mix(g.remap(nz,.08,.71,True),under,tint)
    else:
        sky=g.mix(g.remap(nx,-.94,-.18,True),'425a97' if not metal else '483856',tint)
        dark=g.mix(g.remap(nz,-.8,-.06,True),bottom,sky)
    value=g.mad(nl,.088,.933)
    if not metal:
        n=g.noise(g.pos,.23 if road else .082,4.,.61)
        value=g.plus(value,g.mad(n,.119,-.0595))
        bright=g.scale(lit,value)
    else:
        reflection=g.vec('REFLECT',g.scale(g.incoming,-1.),g.norm)
        refl_z=g.split(reflection)[2]
        lobe=g.math('POWER',g.math('MAXIMUM',g.dot(reflection,tuple(SUN)),0.),8.)
        rim=g.remap(g.abs(refl_z),.05,.64,True)
        bright=g.scale(lit,g.plus(g.mad(rim,.31,.76),g.times(lobe,.85)))
        bright=g.add(bright,g.scale('ffefd6',g.times(.64,lobe)))
        dark=g.add(dark,g.scale('ffdfa4',g.times(.12,lobe)))
    if not road:
        # Bounce from the surrounding golden stone fills the narrow reveals.
        x,y,z=g.split(g.pos)
        zone=g.remap(g.abs(x),90.,32.,True)
        falloff=g.remap(g.dep,552.,92.,True)
        porcelain=g.times(zone,falloff)
        if not metal:
            warm=g.times(g.remap(nl,.003,.582,True),g.remap(nz,-.29,.04,True))
            dark=g.mix(g.times(.37,warm),dark,g.scale(bright,.86))
            dark=g.mix(g.times(.31,porcelain),dark,g.mix(g.remap(ny,-.9,.0,True),'ffe7d9','ba98ac'))
            # Marble and gypsum on unglazed vertical surfaces.
            silk=g.times(.063,g.noise(g.pos,.115,4.2,.6))
            bright=g.scale(bright,g.plus(.95,silk))
            bright=g.mix(g.times(.32,porcelain),bright,(1.14,.978,.796))
        else:
            dark=g.mix(g.times(.12,g.remap(nl,-.11,.51,True)),dark,'bd9047')
            bright=g.add(bright,g.scale('fff4bf',g.times(.14,porcelain)))
            goldcore=g.times(g.remap(z,32.,53.,True),porcelain)
            dark=g.scale(dark,g.mad(goldcore,-.32,1.))
    if not road:
        import patina
        bright,dark=patina.surface(g,metal,bright,dark)
        dark=g.mul(dark,(.712,.797,.902))
        bright=g.mul(bright,(1.026,1.012,.993))
        if metal:
            bronze=g.times(g.remap(z,28.,45.,True),g.remap(g.abs(x),103.,43.,True))
            bright=g.scale(bright,g.mad(bronze,-.162,1.))
            dark=g.scale(dark,g.mad(bronze,-.46,1.))
    else:
        # Light is reflected back into the return at every raised step.
        x,y,z=g.split(g.pos)
        central=g.remap(g.abs(x),9.14,7.4,True)
        recess=g.times(g.remap(g.dep,39.,157.,True),g.remap(nz,.86,.116,True))
        seam=g.times(g.remap(nz,.94,.136,True),g.remap(g.abs(x),8.61,6.94,True))
        warm=g.times(g.plus(g.times(recess,.302),g.times(seam,.272),True),central)
        if key in ('stone','rose','sunstone','pearl','recess','trim'):
            dark=g.mix(warm,dark,'f2cab5')
        if key=='pearl':
            bright=g.mix(.394,bright,'fedbcd')
        if key=='rose':
            bright=g.mix(.455,bright,'feddd0')
        # The side of an octagonal bay faces the violet sky.
        dark=g.mix(g.times(.375,frontal),dark,'502d4a')
        dark=g.mix(g.times(.17,g.remap(g.abs(x),3.9,7.2,True)),dark,'7f638a')
    if not road:
        distal=g.times(g.remap(g.abs(x),245.,339.,True),g.remap(g.dep,590.,1160.,True))
        rear=g.n('Attribute','远塔 • 浅金石')
        rear.attribute_type='OBJECT';rear.attribute_name='outer_tower'
        distal=g.times(distal,g.mad(rear.outputs['Fac'],-.88,1.))
        blue=g.mix(g.remap(z,-40.,180.,True),'9fbada','5989b9')
        bright=g.mix(g.times(.35,distal),bright,blue)
        dark=g.mix(g.times(.41,distal),dark,'607bad')
    atmosphere,visibility=air(g)
    if not road:
        veil=g.times(g.remap(g.abs(x),300.,408.,True),g.remap(z,115.,24.,True))
        veil=g.times(veil,g.remap(g.dep,617.,1100.,True))
        veil=g.times(veil,g.mad(rear.outputs['Fac'],-.24,.44))
        atmosphere=g.mix(veil,atmosphere,'c9e1fa')
        visibility=g.times(visibility,g.minus(1.,veil))
    if not road:
        marine=g.times(g.remap(g.abs(x),390.,598.,True),g.remap(g.dep,620.,1160.,True))
        marine=g.times(marine,g.remap(z,175.,83.,True))
        marine=g.times(marine,g.remap(z,-144.,-18.,True))
        atmosphere=g.mix(g.times(.81,marine),atmosphere,'98c2ec')
        visibility=g.times(visibility,g.mad(marine,-.85,1.))
        drift=g.times(g.remap(x,-310.,-440.,True),g.remap(z,51.,-39.,True))
        drift=g.times(drift,g.times(g.remap(g.dep,770.,1040.,True),.65))
        atmosphere=g.mix(drift,atmosphere,'d9e7ed')
        visibility=g.times(visibility,g.minus(1.,drift))
        attr=g.n('Attribute','石拱 • 云海反照')
        attr.attribute_type='OBJECT';attr.attribute_name='arc_light'
        gallery=attr.outputs['Fac']
        reveal=g.remap(nx,-.38,.74,True)
        # Sky reflection varies from the underside of the arch to its coping.
        stoneSky=g.mix(g.remap(z,-18.,12.,True),'808fa3','446fa5')
        bounce=g.mix(reveal,stoneSky,'ffe6d1')
        dark=g.mix(g.times(gallery,g.mad(reveal,.28,.705)),dark,bounce)
        # A warm bounce along the outward side of the small arch stones.
        return_light=g.times(gallery,g.remap(ny,-.69,-.95,True))
        dark=g.mix(g.times(.88,return_light),dark,'efdece')
        key_fill=g.times(gallery,g.remap(z,1.,15.,True))
        atmosphere=g.scale(atmosphere,g.mad(key_fill,-.225,1.))
        chapel=g.n('Attribute','廊塔 • 遮光')
        chapel.attribute_type='OBJECT';chapel.attribute_name='chapel'
        near=g.times(chapel.outputs['Fac'],g.remap(g.dep,317.,120.,True))
        dark=g.scale(dark,g.mad(near,-.22,1.))
        bright=g.scale(bright,g.mad(near,-.024,1.))
        atmosphere=g.scale(atmosphere,g.mad(near,-.37,1.))
        visibility=g.plus(visibility,g.times(g.times(near,.37),g.minus(1.,visibility)))
        def object_tag(key):
            spec=g.n('Attribute',key)
            spec.attribute_type='OBJECT';spec.attribute_name=key
            return spec.outputs['Fac']
        balcony=object_tag('west_balcony')
        # Oratory in the morning sun, out beyond the winged column.
        bathed=g.times(balcony,g.remap(g.dep,619.,902.,True))
        dawn=g.mix(g.remap(nl,-.16,.24,True),'6182b4','fff1de')
        dawn=g.mix(g.times(.55,g.remap(z,80.,-17.,True)),dawn,'b7c9e3')
        dark=g.mix(bathed,dark,dawn)
        bright=g.mix(bathed,bright,'fff2df')
        atmosphere=g.mix(bathed,atmosphere,'7490b3')
        visibility=g.mix(bathed,visibility,.628)
        # Continuous atmospheric response in the shade of the western gallery.
        rail=object_tag('porch_air')
        shadows=g.mix(g.remap(g.dep,1820.,1320.,True),'8eb8df','b0b3d4')
        shadows=g.mix(g.remap(z,81.,-24.,True),shadows,'ccdef0')
        highlights=g.mix(g.remap(ny,-.4,.45,True),shadows,'e6eafb')
        atmosphere=g.mix(rail,atmosphere,highlights)
        visibility=g.times(visibility,g.minus(1.,rail))
        # Air in the ravine turns the following repeat into a blue silhouette.
        city=g.n('Attribute','远景 · 隔岸')
        city.attribute_type='OBJECT';city.attribute_name='far_silhouette'
        remote=g.times(city.outputs['Fac'],g.remap(g.dep,1670.,2150.,True))
        blue=g.mix(g.remap(z,-10.,224.,True),'9dc2e5','75b1de')
        blue=g.mix(g.remap(z,41.,-82.,True),blue,'d3e6f7')
        blue=g.mix(g.times(.34,g.remap(x,64.,148.,True)),blue,'b4cde4')
        atmosphere=g.mix(remote,atmosphere,blue)
        visibility=g.times(visibility,g.minus(1.,remote))
        far=g.times(object_tag('blue_towers'),g.remap(g.dep,1400.,1960.,True))
        indigo=g.mix(g.remap(z,42.,290.,True),'77a8d9','699fce')
        indigo=g.mix(g.remap(z,58.,-78.,True),indigo,'aecde9')
        atmosphere=g.mix(far,atmosphere,indigo)
        visibility=g.times(visibility,g.minus(1.,far))
        lantern=g.times(object_tag('small_lantern'),g.remap(g.dep,872.,1310.,True))
        ambient=g.mix(g.remap(nx,-.6,-.13,True),'6fa2d9','afc9f1')
        atmosphere=g.mix(lantern,atmosphere,ambient)
        visibility=g.times(visibility,g.minus(1.,lantern))
        # The shaded face of the arch rib receives very little ground bounce.
        glancing=g.times(gallery,g.remap(nz,.02,-.32,True))
        fill=g.mix(g.remap(z,-10.,-43.,True),'596f9e','abb9cb')
        dark=g.mix(glancing,dark,fill)
        bright=g.mix(glancing,bright,fill)
        # Satin metal in the shade of the upper stone lip catches the
        # reflection of the road. Indirect light becomes bluer on the return.
        socket=object_tag('lily_socket')
        socket=g.times(socket,g.remap(z,-35.1,-34.43,True))
        socket=g.times(socket,g.remap(z,-16.72,-17.33,True))
        if metal:
            # Hand-finished gold on the lower socket. Measure the reflection
            # and the engraved edges in the local polar frame of the column.
            sx,sy,sz=g.split(g.n('TexCoord').outputs['Object'])
            h=g.remap(sz,-30.68,-19.18)
            a=g.math('ARCTAN2',sx,g.times(sy,-1.))
            edge=g.math('MINIMUM',g.abs(g.plus(a,.069)),1.6)
            width=g.mad(g.math('POWER',g.abs(g.math('SINE',g.times(g.math('POWER',h,.69),3.14159))),.78),.603,.038)
            groove=g.abs(g.minus(edge,width))
            crest=g.remap(groove,.12,.021,True)
            bevel=g.remap(groove,.225,.075,True)
            face=g.remap(edge,1.51,.92,True)
            glancing=g.plus(sx,g.times(sy,-.24))
            reflection=g.times(g.remap(sz,-31.,-29.45,True),g.remap(sz,-22.,-27.85,True))
            lit=g.remap(g.plus(glancing,g.mad(h,-2.14,1.18)),-.07,.52,True)
            roll=g.mix(lit,'68657c','cf9f79')
            streak=g.remap(g.abs(g.minus(glancing,1.56)),2.13,.05,True)
            roll=g.mix(g.times(g.remap(streak,-.10,.84,True),reflection),roll,'fff7bd')
            roll=g.mix(g.remap(glancing,2.91,4.12,True),roll,'b78f90')
            roll=g.mix(g.remap(sz,-24.0,-18.86,True),roll,'847689')
            roll=g.mix(g.times(.54,bevel),roll,g.mix(lit,'423c65','bf916f'))
            trim=g.times(g.remap(h,.96,.49,True),crest)
            roll=g.mix(trim,roll,g.mix(lit,'b59299','ffe6ac'))
            wing=g.mix(g.remap(nx,-.25,.83,True),'464361','886865')
            wing=g.mix(g.remap(nz,-.13,.5,True),wing,'a68d73')
            roll=g.mix(g.remap(sy,1.,-1.38,True),wing,g.mix(face,wing,roll))
            dark=g.mix(socket,dark,roll)
            bright=g.mix(socket,bright,g.mix(.19,roll,'ffdfad'))
        else:
            fill=g.mix(g.remap(nx,-.47,.94,True),'5763a0','b8aaba')
            shade=g.times(socket,g.remap(z,-30.5,-31.06,True))
            dark=g.mix(shade,dark,fill)
            bright=g.mix(shade,bright,g.mix(.16,fill,'e2c5ad'))
            thread=g.times(socket,g.times(g.remap(z,-31.52,-31.32,True),g.remap(z,-30.94,-31.14,True)))
            dark=g.mix(thread,dark,'a7c5ff')
            bright=g.mix(thread,bright,'eadce1')
    fill=g.add(atmosphere,g.scale(dark,visibility))
    direct=g.vec('MAXIMUM',g.vec('SUBTRACT',bright,dark),0.)
    if road:
        direct=g.scale(direct,g.minus(1.,frontal))
    incidence=g.math('MAXIMUM',nl,.046)
    direct=g.scale(direct,g.over(visibility,g.times(6.,incidence)))
    return g.finish(g.shader(g.glow(fill),g.diffuse(direct)))
def palette(road=False):return {k:build_shader(k,road) for k in paint}
def vault_material():
    g=Graph('天穹  /  Clear sky','5b97ce')
    x,y,z=g.split(g.incoming)
    u=g.over(x,y)
    v=g.over(z,y)
    win=g.n('TexCoord').outputs['Window']
    xx,yy,_=g.split(win)
    h=g.minus(1.,yy)
    sky=g.ramp(h,[(y/720.,c) for y,c in [(0,'274183'),(45,'2a4587'),(95,'2b4d8e'),(145,'305e9f'),(195,'3570ab'),(245,'3e83bd'),(270,'4993ca'),(299,'579ed2'),(356,'77b4e4'),(396,'abe4fd'),(452,'c6e5fa'),(500,'c5def4'),(720,'cedded')]],'天顶 · 天际线','LINEAR')
    west=g.times(g.remap(xx,.375,-.055,True),g.remap(h,.411,.245,True))
    east=g.times(g.remap(xx,.525,1.,True),g.remap(h,.555,.342,True))
    sky=g.add(sky,g.scale(g.mix(g.remap(h,0.,.252,True),(.006,.025,.055),(.036,.088,.115)),west))
    sky=g.add(sky,g.scale((.077,.123,.061),east))
    return g.finish(g.glow(sky))
def vault(col,cam):
    from math import sin,cos
    vs=[];fs=[]
    steps=48;bands=24
    for i in range(bands+1):
        la=pi*(i/bands-.5)*.9999
        for j in range(steps):
            az=2*pi*j/steps
            vs.append((18000.*cos(az)*cos(la),18000.*sin(az)*cos(la),18000.*sin(la)))
            if i>0:
                a=(i-1)*steps+j;b=(i-1)*steps+(j+1)%steps
                fs.append((a,a+steps,b+steps,b))
    mesh=bpy.data.meshes.new('苍穹  /  Hemisphere')
    mesh.from_pydata(vs,[],fs);mesh.materials.append(vault_material())
    ob=bpy.data.objects.new('九重霄  /  Atmosphere',mesh);col.objects.link(ob)
    ob.visible_shadow=False;ob.hide_select=True
    ob.display_type='WIRE'
    anchor=ob.constraints.new('COPY_LOCATION');anchor.target=cam
    return ob
