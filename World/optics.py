"""Daybreak. Atmospheric forward scatter and the final aperture bloom."""
from math import sin,cos,pi
import bpy
from ribbon import PHASE,ZOOM,OX,OY
from enamel import Graph
from dolly import OFF
def cel(g,pts):
    # Sun periodically disappears behind the near eastern belfries.
    return g.key('向光  /  Azimuth',[(f+k*1714-PHASE,v) for k in range(4) for f,v in pts if f+k*1714-PHASE<=4241])
def atmosphere(sc):
    g=Graph('天光  /  Lens scatter','fff3e7')
    a=g.n('TexCoord')
    u,v,_=g.split(a.outputs['Window'])
    x=g.mad(u,1920./ZOOM,974.6-OX/ZOOM)
    y=g.mad(v,-1080./ZOOM,692.38+(1080.-OY)/ZOOM)
    def bell(q,b=1.):return g.math('EXPONENT',g.times(g.times(q,q),-b))
    def area(ux,vy,dx,dy):
        return g.times(bell(g.mad(x,1/dx,-ux/dx)),bell(g.mad(y,1/dy,-vy/dy)))
    # A radial angular spread in the direction of the obscured sun. The
    # low-frequency term is separate from the narrow cream bands.
    phase=cel(g,[(0,.046),(160,.18),(268,.49),(340,.86),(445,1.),(603,.93),(679,.62),(742,.1),(817,.05),(988,.10),(1130,.29),(1224,.18),(1306,.093),(1582,.08),(1686,.036)])
    dx=g.minus(1870.,x)
    dy=g.plus(224.,y)
    ang=g.math('ARCTAN2',dx,dy)
    def lobe(a,w):return bell(g.mad(ang,1./w,-a/w))
    base=area(1663.,152.,628.,851.)
    energy=g.times(phase,g.plus(g.times(.247,base),g.times(.153,area(1650.,87.,253.,405.))))
    shafts=g.times(lobe(.744,.04),.057)
    for centre,spread,amp in [(.823,.081,.065),(.875,.023,.016),(.937,.173,.041),(.529,.09,.035),(.528,.013,.019),(1.155,.054,.017)]:
        shafts=g.plus(shafts,g.times(amp,lobe(centre,spread)))
    shafts=g.times(phase,g.times(g.plus(.37,g.times(.63,area(1378,279.,682.,790.))),shafts))
    sun=g.times(g.remap(phase,.09,.56,True),g.plus(g.times(.397,energy),g.times(.88,shafts)))
    # A broad pearly penumbra spills over the gate as it rises.
    aura=g.key('晨雾',[(642,0.),(3880,0.),(3960,.003),(4037,.011),(4100,.024),(4180,.021),(4215,.021),(4224,.015),(4228,0.)])
    sun=g.plus(sun,g.times(aura,area(991.,406.,278.,268.)))
    sun=g.plus(sun,g.times(.51,g.times(aura,area(1126.,293.,445.,299.))))
    # Light through the crown cuts a slanting band across the eastern pier.
    streak=g.plus(x,g.times(.96,y))
    rays=g.plus(g.times(.068,bell(g.mad(streak,1./19.,-1697./19.))),g.times(.11,bell(g.mad(streak,1./74.,-1733./74.))))
    strength=g.key('斜照',[(642,0.),(4012,0.),(4042,1.58),(4072,1.36),(4102,.47),(4195,.12),(4217,0.)])
    sun=g.plus(sun,g.times(strength,g.times(rays,area(1152.,527.,202.,198.))))
    # Soft spill from the east arcade during the last approach.
    gleam=g.times(strength,g.times(area(1094.,599.,194.,212.),bell(g.mad(streak,1./31.,-1648./31.))))
    sun=g.plus(sun,g.times(.085,gleam))
    # Low-contrast sky reflected by the front element and water vapour.
    down=g.remap(y,311.,962.,True)
    sea=g.times(g.times(down,.051),g.remap(g.abs(g.minus(x,974.6)),217.,712.,True))
    horizon=g.times(area(952.,674.,321.,217.),.026)
    fade=g.plus(g.plus(.007,horizon),g.plus(sea,sun),True)
    trans=g.minus(1.,g.times(fade,.775))
    lum=g.add(g.add(g.scale('dfedff',sea),g.scale((.61,.965,1.41),horizon)),g.scale('ffefe5',sun))
    lum=g.add(lum,g.scale('6a8ecd',.008))
    # Moisture in the sunlit side of the valley and low-level blue fill.
    bank=g.times(g.remap(y,535.,897.,True),g.remap(g.abs(g.minus(x,978.)),117.,591.,True))
    bank=g.times(bank,.157)
    lum=g.add(lum,g.scale((.657,.824,1.01),bank))
    trans=g.times(trans,g.minus(1.,bank))
    # Near-forward scatter around the central axis of the outer colonnade.
    mist=g.times(area(957.,632.,60.,87.),g.key('西风',[(642,.093),(3969,.093),(4041,.19),(4064,.144),(4095,.014),(4120,0.),(4241,0.)]))
    trans=g.times(trans,g.minus(1.,g.times(mist,.49)))
    lum=g.add(lum,g.scale((.71,1.12,1.31),mist))
    # As the light reaches the lens the film turns pale, then enters a white hold.
    flash=g.key('启门  /  Flare',[(4215,.0),(4216,.036),(4217,.102),(4218,.10),(4219,.153),(4220,.209),(4221,.261),(4222,.37),(4223,.44),(4224,.521),(4225,.579),(4226,.63),(4227,.689),(4228,.759),(4229,.91),(4230,.95),(4236,1.),(4241,1.)])
    gate=g.remap(g.abs(g.minus(x,975.)),114.,252.,True)
    suppression=g.key('青光  /  Beam separation',[(4221,0.),(4222,1.),(4224,1.),(4226,.89),(4227,.64),(4228,.19),(4229,0.)])
    roof=g.key('拱顶 · 光晕',[(4221,316.),(4222,282.),(4223,235.),(4224,176.),(4225,117.),(4226,4.),(4227,-128.),(4228,-320.)])
    lift=g.mad(g.abs(g.minus(x,975.)),.53,roof)
    inside=g.times(g.remap(g.minus(y,lift),-26.,36.,True),g.remap(y,965.,872.,True))
    suppression=g.times(suppression,inside)
    # Sky transmits the blue channel longer than the pink reflected light of the floor.
    upper=g.remap(y,395.,65.,True)
    flash=g.times(flash,g.mad(upper,-.475,1.))
    f=g.times(flash,g.mix(suppression,1.,gate))
    f=g.split(f)[0]
    trans=g.times(trans,g.minus(1.,g.times(f,.66)))
    blue=g.ramp(f,[(0.,(.87,.99,1.29)),(.5,(.81,.94,1.08)),(1.,(.93,.98,1.))])
    blue=g.mul(blue,g.mix(upper,(1.,1.,1.),(.734,.985,1.302)))
    lum=g.add(lum,g.scale(blue,f))
    spill=g.key('门前漫射',[(4215,0.),(4216,.006),(4218,.052),(4220,.096),(4221,.104),(4222,.167),(4223,.244),(4225,.498),(4227,.87),(4229,.99)])
    spill=g.times(spill,g.remap(y,385.,870.,True))
    road=g.times(g.remap(y,770.,854.,True),g.remap(g.abs(g.minus(x,975.)),427.,194.,True))
    spill=g.times(spill,g.mad(road,-.614,1.))
    spill=g.times(spill,g.mad(suppression,-.94,1.))
    lum=g.add(lum,g.scale((1.,.989,.945),spill))
    pulse=g.key('流光',[(4035,0.),(4048,.011),(4066,.022),(4075,.071),(4112,.093),(4178,.105),(4215,.105),(4220,.129),(4222,.23),(4224,.117),(4226,0.)])
    peak=g.key('顶光轨迹',[(4040,722.),(4060,564.),(4074,468.),(4104,422.),(4123,388.),(4151,340.),(4178,326.),(4215,326.),(4222,231.),(4226,-20.)])
    halo=g.times(pulse,g.times(bell(g.mad(x,1/113.,-976./113.)),bell(g.times(g.minus(y,peak),1/61.))))
    # A diffused crescent follows the rising ridge of each shoulder.
    r=g.abs(g.minus(x,975.))
    polar=g.plus(peak,g.times(r,.58))
    shoulder=g.times(bell(g.times(g.minus(y,polar),1./53.)),bell(g.times(r,1./163.)))
    rim=g.times(shoulder,g.key('日冕',[(4030,0.),(4054,.012),(4074,.052),(4104,.079),(4151,.103),(4215,.103),(4218,0.)]))
    trans=g.times(trans,g.mad(rim,-.96,1.))
    lum=g.add(lum,g.scale((1.22,.89,.84),rim))
    lum=g.add(lum,g.scale((1.3,.88,.74),halo))
    spark=g.key('天隙',[(4221,0.),(4222,1.),(4223,.73),(4224,.32),(4226,0.)])
    nimbus=g.times(spark,g.times(area(975.,585.,14.,302.),g.remap(g.minus(y,roof),-46.,27.,True)))
    lum=g.add(lum,g.scale((.023,.415,.721),nimbus))
    # Delayed corona outside the arch. Spread grows with the apparent height
    # of the keystone and the proximity of the two returns.
    focal=g.key('门肩散射',[(4215,0.),(4216,.089),(4218,.097),(4221,.116),(4222,.154),(4223,.193),(4224,.244),(4225,.284),(4226,.648),(4227,.86),(4228,0.)])
    rx=g.key('内弧',[(4215,136.),(4216,139.),(4220,154.),(4221,161.),(4222,176.),(4223,195.),(4224,221.),(4225,246.),(4226,310.),(4227,402.)])
    top=g.key('穹光',[(4215,324.),(4216,314.),(4218,301.),(4220,280.),(4221,261.),(4222,202.),(4223,152.),(4224,80.),(4225,26.),(4226,-98.),(4227,-260.)])
    ax=g.abs(g.minus(x,974.6))
    yedge=g.minus(g.minus(y,top),g.times(ax,.403))
    edge=g.math('MAXIMUM',g.minus(ax,rx),g.times(yedge,-1.))
    ring=g.times(bell(g.times(g.minus(edge,11.),1./64.)),g.remap(edge,-19.,12.,True))
    skirt=g.times(bell(g.times(g.minus(ax,rx),1./190.)),g.remap(ax,g.times(rx,.92),g.times(rx,1.27),True))
    skirt=g.times(skirt,g.remap(y,113.,434.,True))
    glow=g.times(focal,g.times(g.remap(y,1049.,710.,True),g.plus(ring,g.times(skirt,.25))))
    lum=g.add(lum,g.mul(g.scale((1.,.848,.703),glow),g.mix(g.remap(y,161.,468.,True),(1.,1.,1.),(.507,1.19,1.49))))
    # The warm frame is reflected in the lower portion of the optical port.
    gold=g.key('地面余光',[(4215,0.),(4216,.015),(4218,.026),(4220,.056),(4222,.129),(4223,.158),(4224,.077),(4226,0.)])
    bounced=g.times(gold,g.times(g.remap(y,723.,856.,True),g.remap(ax,452.,135.,True)))
    lum=g.vec('MAXIMUM',g.vec('SUBTRACT',lum,g.scale((.052,.328,.856),bounced)),0.)
    near=g.key('日晕',[(4215,0.),(4216,.012),(4218,.024),(4220,.028),(4222,.019),(4223,.036),(4224,.055),(4225,.096),(4226,.053),(4227,0.)])
    front=g.times(near,g.times(bell(g.times(g.minus(y,top),1./123.)),bell(g.times(ax,1./201.))))
    lum=g.add(lum,g.scale((1.65,.8,.34),front))
    # The inner edge under the vault receives less direct illumination. Its
    # tangent follows the curvature of the cut stone instead of a V-shaped mask.
    throat=g.key('拱内切线',[(4215,363.),(4216,354.),(4218,339.),(4220,302.),(4221,281.),(4222,246.),(4223,194.),(4224,116.),(4225,67.),(4226,-33.),(4227,-217.)])
    cutline=g.mad(ax,g.mad(g.over(ax,rx),.412,.17),throat)
    fall=g.minus(y,cutline)
    shade=g.key('拱内渐暗',[(4215,0.),(4216,.021),(4218,.027),(4220,.095),(4221,.122),(4222,.155),(4223,.132),(4224,.145),(4225,.167),(4226,.064),(4227,0.)])
    band=g.times(shade,g.times(g.remap(fall,-4.,9.,True),g.remap(fall,85.,31.,True)))
    band=g.times(band,g.remap(g.over(ax,rx),.77,.46,True))
    lum=g.mul(lum,g.mix(band,1.,(.02,.04,.31)))
    trans=g.times(trans,g.minus(1.,band))
    # Sideways flare in the gap between the arch and surrounding pillars.
    haze=g.key('门外漫光',[(4215,0.),(4216,.112),(4218,.117),(4220,.115),(4221,.12),(4222,.141),(4223,.163),(4224,.162),(4225,.178),(4226,.271),(4227,.3),(4228,0.)])
    off=g.minus(ax,rx)
    side_haze=g.times(haze,g.times(g.remap(off,-4.,24.,True),bell(g.times(off,1./128.))))
    side_haze=g.times(side_haze,g.times(g.remap(y,854.,698.,True),g.remap(y,209.,503.,True)))
    lum=g.add(lum,g.scale((.94,.832,.61),side_haze))
    # A cool edge under the expanding upper arch and a pearl core at the slit.
    cyan=g.key('门内散射',[(4221,0.),(4222,.32),(4223,.473),(4224,.592),(4225,.634),(4226,.228),(4227,0.)])
    core=g.times(cyan,g.times(bell(g.times(ax,1./65.)),g.times(g.remap(fall,9.,40.,True),g.remap(fall,266.,122.,True))))
    lum=g.add(lum,g.scale((.008,.339,.51),core))
    trans=g.mul(trans,g.mix(core,1.,(.636,.989,1.)))
    # Very last light, including the brief cyan fringe to the right.
    white=g.key('白场',[(4225,0.),(4226,.24),(4227,.921),(4228,1.),(4241,1.)])
    opening=g.key('天光扩张',[(4225,7.),(4226,12.),(4227,22.),(4228,31.),(4229,58.),(4230,105.),(4231,164.),(4235,283.),(4241,430.)])
    fringe=g.key('蓝边衍射',[(4225,56.),(4226,72.),(4227,105.),(4228,111.),(4229,195.),(4230,248.),(4231,214.),(4235,202.),(4241,199.)])
    dist=g.over(g.minus(g.mad(u,640.,-320.),opening),fringe)
    aperture=g.ramp(dist,[(0.,'ffffff'),(.22,'d7fdff'),(.42,'cdf8ff'),(.56,'bfe9ff'),(.637,'b7e3ff'),(.753,'bce6ff'),(.862,'d1f1ff'),(1.,'ffffff')],interp='LINEAR')
    lum=g.mix(white,lum,aperture)
    trans=g.times(trans,g.minus(1.,white))
    t=g.n('BsdfTransparent')
    g.assign(t.inputs['Color'],trans)
    mat=g.finish(g.shader(g.glow(lum),t.outputs[0]))
    # A small curved optical element fixed inside the lens, no source textures.
    me=bpy.data.meshes.new('Filter  /  弧面镜片')
    vs=[];fs=[];n=24
    for j in range(n+1):
        for i in range(n+1):
            x=(i/n-.5)*.122;y=(j/n-.5)*.082
            vs.append((x,y,-.078+1.21*(x*x+y*y)))
            if i*j:
                a=j*(n+1)+i
                fs.append((a-n-2,a-n-1,a,a-1))
    me.from_pydata(vs,[],fs);me.materials.append(mat)
    ob=bpy.data.objects.new('镜内散射  /  Flare',me);sc.camera.users_collection[0].objects.link(ob)
    ob.parent=sc.camera
    ob.visible_shadow=False;ob.hide_select=True;ob.display_type='WIRE'
    ob.hide_set(True)
def build(sc):
    atmosphere(sc)
    sc.render.compositor_device='GPU'
    # A scattering pass belongs only to the atmosphere and the modeled cloud banks.
    # In particular the colonnades, door and stones never enter this filter.
    import os
    scatter=float(os.getenv('SCATTER','.64'))
    if scatter:
        mask=sc.view_layers[0].aovs.add();mask.name='WaterVapour';mask.type='VALUE'
        for mat in bpy.data.materials:
            if not (mat.name.startswith('云层  /') or mat.name.startswith('天穹  /')):continue
            a=mat.node_tree.nodes.new('ShaderNodeOutputAOV')
            a.aov_name='WaterVapour'
            a.inputs['Value'].default_value=1.
            a.location=(110,610)
    g=bpy.data.node_groups.new('昼光  /  Diffusion','CompositorNodeTree')
    sc.compositing_node_group=g
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    def node(t,x):
        o=g.nodes.new(t);o.location=(x,0);return o
    pic=node('CompositorNodeRLayers',-300)
    glow=node('CompositorNodeGlare',-36)
    glow.inputs['Type'].default_value='Fog Glow'
    glow.inputs['Quality'].default_value='Medium'
    glow.inputs['Size'].default_value=.61
    glow.inputs['Threshold'].default_value=.858
    glow.inputs['Smoothness'].default_value=.15
    for i,q in [(642,.101),(4020,.101),(4045,.15),(4074,.142),(4111,.116),(4200,.093),(4215,.107),(4220,.107),(4223,.074),(4226,.044),(4229,.0),(4241,.0)]:
        inp=glow.inputs['Strength'];inp.default_value=q;inp.keyframe_insert('default_value',frame=i-OFF)
    out=node('NodeGroupOutput',312)
    beauty=pic.outputs[0]
    if scatter:
        pos_x=pic.location.x=-1850
        def make(t,x,y):
            n=node(t,x);n.location.y=y;return n
        sky=pic.outputs['WaterVapour']
        def mix(x,y,op,a,b,w):
            n=make('ShaderNodeMixRGB',x,y)
            n.blend_type=op
            for i,t in enumerate([w,a,b]):
                if hasattr(t,'node'):g.links.new(t,n.inputs[i])
                else:n.inputs[i].default_value=t
            return n.outputs[0]
        def diffuse(x,y,i,r):
            n=make('CompositorNodeBlur',x,y)
            n.inputs['Size'].default_value=(r,r)
            g.links.new(i,n.inputs[0]);return n.outputs[0]
        # Normalise the spread by the amount of clear sky so silhouettes are clean.
        vapour=mix(-1590,-121,'MULTIPLY',beauty,sky,1.)
        blur=diffuse(-1340,15,vapour,7.9*scatter)
        support=diffuse(-1340,-446,sky,7.9*scatter)
        complete=mix(-1050,0,'DIVIDE',blur,support,1.)
        air=mix(-834,0,'MIX',beauty,complete,.797)
        beauty=mix(-547,0,'MIX',beauty,air,sky)
    g.links.new(beauty,glow.inputs[0]);g.links.new(glow.outputs[0],out.inputs[0])
