"""Five nested arch profiles, stone wakes, moving double leaves and emissive carvings."""
import bpy,math,random,doorlight
from mathutils import Vector
from math import sin,cos,pi,radians
def css(s):
    def lin(v):
        v=v/255
        return ((v+.055)/1.055)**2.4 if v>.04045 else v/12.92
    return tuple(lin(v) for v in bytes.fromhex(s.lstrip('#')))
def interp(points,steps=5):
    p=[Vector(v) for v in points]
    p=[p[0]]+p+[p[-1]]
    q=[]
    for i in range(len(p)-3):
        a,b,c,d=p[i:i+4]
        for k in range(steps):
            t=k/steps
            q.append(tuple(.5*((2*b)+t*((c-a)+t*((2*a-5*b+4*c-d)+t*(3*b-a-3*c+d))))))
    return q+[points[-1]]
def keys(sock,points):
    for f,value in points:
        sock.default_value=value
        sock.keyframe_insert('default_value',frame=f-641)
def attr(o,prop,points):
    for f,v in points:
        setattr(o,prop,v)
        o.keyframe_insert(prop,frame=f-641)
from dolly import END,FX,FZ,CX,CY,TAN
from crystal import S,Z,material
def build(sc,collection,mats):
    stone=collection('06  /  逐层拱券  •  Vault')
    doors=collection('07  /  门扉与铰链  •  Iris')
    metals=collection('08  /  刻金与银丝  •  Inlay')
    effects=collection('09  /  门扉的光  •  Aurora')
    marble=material('汉白玉','white','fff1db')
    umbra=material('券底','reveal','b99fb0')
    sunlit=material('斜拱','lintel','a68d99')
    sunk=material('拱心阴影','keystone','a48d9b')
    plinth=material('石阶','base','f5d3bc')
    brass=material('金饰','gold','dfac79')
    inlay=material('螺钿','linen','fff1cc')
    east=material('右门芯','panel','ffe7cf')
    west=east
    liner=material('玉线','liner','fee3ca')
    keystone=marble
    edges=material('侧切面','lit','fff0d6')
    shade=material('背光面','soffit','debfb5')
    dusk=shade
    amethyst=shade
    reflected=edges
    gold=brass
    light=material('光门','light','eaffff')
    sepia=material('阴刻','engraved','926e7e')
    bright_edge=material('日辉','rim','ffefd9')
    bedmat=material("石底","basalt","67394c")
    fine=material('浅金刻痕','shallow','bc9481')
    line=inlay
    carving={-1:inlay,1:inlay}
    constant=None
    def obj(name,data,c,p=None):
        a=bpy.data.objects.new(name,data)
        c.objects.link(a)
        if p:a.parent=p
        return a
    def empty(name,c,p=None):
        o=obj(name,None,c,p)
        o.empty_display_type='CUBE'
        o.empty_display_size=6
        return o
    def rise(o,pts):
        attr(o,'location',[(f,(0,0,-drop)) for f,drop in pts])
    def pt(x,t,y):
        # Isometric drawing in the rest camera, expanded back out to real depth.
        # Inverse projection of the sculpted elevation at camera rest,
        # taking the height, pitch and the setback of every rib into account.
        d=84.+y*S
        z=(CY-t)*d/(FZ-(CY-t)*TAN)
        if abs(t-851.)<1e-4:z=-8.27
        return Vector((x*(d+z*TAN)/(FX*S),y,(z-Z)/S))
    def poly(name,points,depth,back,m=marble,side=edges,c=stone,p=None,mirror=1,offset=(0,0,0),bevel=.6):
        xy=[(s*mirror,t) for s,t in points]
        if sum(x*t-a*y for (x,y),(a,t) in zip(xy,xy[1:]+xy[:1]))<0:xy.reverse()
        k=len(xy)
        vs=[pt(x,t,depth)-Vector(offset) for x,t in xy]
        verts=vs+[a+Vector((0,back-depth,0)) for a in vs]
        fs=[tuple(reversed(range(k))),tuple(range(k,2*k))]+[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
        me=bpy.data.meshes.new(name)
        me.from_pydata(verts,[],fs);me.materials.append(m);me.materials.append(side)
        layer=me.uv_layers.new(name='Stone')
        detail=doorlight.uv(name,xy,depth,m.name)
        for idx,loop in enumerate(me.loops):
            layer.data[idx].uv=detail[loop.vertex_index%k]
        for face in me.polygons:face.material_index=int(face.index!=0)
        o=obj(name,me,c,p)
        if bevel>0:
            md=o.modifiers.new('磨边   /   arris','BEVEL')
            md.width=bevel*.52;md.segments=3;md.limit_method='ANGLE';md.angle_limit=.32
            md.material=0
            md.use_clamp_overlap=True
        return o
    def trace(name,points,y,width,p,sgn,offset=(0,0,0),m=line,smooth=True):
        if offset[0] and m==line:m=carving[sgn]
        cu=bpy.data.curves.new(name,'CURVE')
        cu.dimensions='3D'
        cu.bevel_depth=width;cu.bevel_resolution=2
        cu.resolution_u=4;cu.use_fill_caps=True
        path=interp(points,5) if smooth else points
        s=cu.splines.new('POLY');s.points.add(len(path)-1)
        for k,(x,t) in enumerate(path):
            q=pt(x*sgn,t,y)-Vector(offset)
            s.points[k].co=(*q,1)
        cu.materials.append(m)
        return obj(name,cu,metals,p)
    def slab(name,x1,x2,y1,y2,front,back,mat=plinth,p=None,bev=1):
        return poly(name,[(x1,y1),(x2,y1),(x2,y2),(x1,y2)],front,back,mat,edges,stone,p,bevel=bev)
    arch=empty('The Gate   /   门庭总控',stone)
    arch.location=(0.,END,Z)
    arch['foundation_z']=-8.27
    arch['threshold_y']=END
    arch['rest_frame']=4076-641
    attr(arch,'scale',[(4039,(0.,0.,0.)),(4040,(S,S,S))])
    foot=empty('Plinth   /   门槛',stone,arch)
    rise(foot,[(4034,116),(4040,78),(4045,38),(4050,15),(4058,4),(4064,0)])
    slab('一级台口',-157.6,157.6,840,851,-39,25,p=foot)
    slab('台口 · 下缘返光',-96.,96.,847.1,851,-49.85,-39.,plinth,foot,.32)
    slab('台口 · 落地缝',-96.,96.,849.35,851,-50.45,-49.85,sepia,foot,.15)
    slab('二级台口',-98,98,820,841,-27,23,p=foot)
    slab('踏石',-89,89,809,821,-13,28,p=foot)
    # The three arrises of the threshold catch the eastern light separately.
    for i,(x,y,d,r) in enumerate([(65,809,-13,.81),(94.8,820,-27,1.2),(96.5,841,-39,1.64)]):
        slab('踏步 · 迎光 %d'%i,-x,x,y,y+r,d-.97,d+.3,bright_edge,foot,.28)
        if i==2:slab('踏步 · 阴口 %d'%i,-x,x,839.35,840.18,d-.89,d+.49,plinth,foot,.21)
    slab('双扇 · 中线',-.55,.55,809,819,-13.38,-12.91,fine,foot,.16)
    slit=poly('白昼   /   Beyond',[(-87,456),(-56,402),(0,378),(56,402),(87,456),(87,821),(-87,821)],33,35,light,light,effects,arch,bevel=0)
    attr(slit,'scale',[(4221,(0,0,0)),(4222,(1,1,1))])
    spine=poly('锁舌  /  Recessed tongue',[(-12,465),(0,448),(12,462),(12,802),(-12,802)],20,31,dusk,dusk,stone,arch)
    rise(spine,[(4043,521),(4051,326),(4055,245),(4057,228),(4059,196),(4062,151),(4064,105),(4066,37),(4068,-14),(4070,16)])
    attr(spine,'scale',[(4051,(.001,.001,.001)),(4053,(1,1,1)),(4062,(1,1,1)),(4066,(.88,1,1)),(4069,(.45,1,1)),(4071,(0,0,0))])
    # Catch and pivot. Fold back through the joint as the last stone seats.
    latch=empty('门闩 · 回扣',stone,arch)
    mount=pt(0,652,-9)
    latch.location=mount+Vector((-7.,0.,22.))
    from enamel import Graph
    shadow=Graph('锁片  /  Amethyst','a28298')
    catch=shadow.finish(shadow.glow('99788f'))
    poly('合页 · 锁片',[(-22,661),(-13,654),(-4,645),(2,642),(2,673),(-17,679),(-24,670)],-9,-6,catch,shade,stone,latch,offset=mount,bevel=.6)
    attr(latch,'scale',[(4063,(0,0,0)),(4065,(.44,.72,.62)),(4067,(1,1,1)),(4069,(.51,1,.81)),(4071,(0,0,0))])
    attr(latch,'rotation_euler',[(4064,(0,0,1.28)),(4067,(0,0,0)),(4071,(0,0,-1.4))])
    lining=poly('嵌板  /  Shoulder slip',[(17,378),(52,396),(83,433),(97,451),(97,613),(42,628)],29,38,reflected,shade,stone,arch)
    rise(lining,[(4052,465),(4059,291),(4062,181),(4064,139),(4066,81),(4068,27),(4071,5),(4075,0)])
    attr(lining,'scale',[(4052,(0,0,0)),(4055,(1,1,1)),(4076,(1,1,1)),(4077,(0,0,0))])
    outer=interp([(0,325),(28,332),(59,346),(84,363),(114,388)],5)+[(108,403),(108,413),(132,435),(148,454),(138,467),(130,480)]
    arch1=interp([(0,362),(23,369),(46,380),(66,394),(81,405)],5)+[(81,431),(97,442),(107,452),(102,466),(102,480)]
    arch2=interp([(0,379),(25,387),(46,399),(64,413)],5)+[(64,446),(78,455),(86,465),(86,480)]
    arch3=interp([(0,394),(17,400),(37,410),(54,424)],5)+[(54,454),(68,462),(75,471),(75,480)]
    for sg in (-1,1):
        left=sg<0
        label='西   ·   ' if left else '东   ·   '
        def part(name,ps,d,b,m,side,p,bev=.6):
            return poly(label+name,ps,d,b,m,side,stone,p,sg,bevel=bev)
        column=empty(label+'执柱  /  Jamb',stone,arch)
        rise(column,[(4042,413),(4044,319),(4046,238),(4050,148),(4055,108),(4056,101),(4060,59),(4064,16),(4068,2),(4072,0)] if left else
                     [(4039,216),(4041,153),(4045,59),(4050,-6),(4054,-5),(4058,2),(4060,0)])
        attr(column,'rotation_euler',[(f,(0,sg*radians(a),0)) for f,a in
          ([(4043,-8),(4047,-6),(4050,-5),(4055,0)] if left else [(4038,6),(4043,6),(4048,4.5),(4054,1.2),(4058,0)])])
        if not left:
            for f,x in [(4039,-4),(4045,.3),(4050,2.9),(4054,6.3),(4059,4.8),(4068,1.4),(4075,0),(4215,.0)]:
                column.location.x=x;column.keyframe_insert('location',frame=f-641,index=0)
        jambtop=472 if left else 596
        part('门柱  /  Upright',[(101,jambtop),(130,jambtop+3),(130,737),(133,752),(143,770),(145,838),(101,838)],-24,27,marble,dusk,column)
        if left:
            shoulder=part('折光  /  Sunlit shoulder',[(120,479),(130,485),(157,567),(157,619),(125,621),(112,602)],-17,30,reflected,edges,column)
            attr(shoulder,'scale',[(4044,(.82,1,.73)),(4050,(1,1,.73)),(4057,(1,1,.91)),(4064,(1,1,.87)),(4067,(.76,1,.86)),(4071,(0,0,0))])
        part('棱面  /  Outer rib',[(117,jambtop),(130,jambtop+3),(130,741),(136,758),(140,775),(127,787),(120,740)],-29,-22,marble,edges,column)
        part('柱心  /  Rebate',[(85,jambtop-3),(102,jambtop),(102,838),(85,838)],-13,23,umbra,amethyst,column)
        part('金线  /  Reed',[(74,jambtop),(86,jambtop),(86,820),(76,816),(68,810),(66,798),(66,707),(74,693)],-8,22,liner,edges,column)
        heel=empty(label+'锚脚  /  Heel',stone,arch)
        if left:
            attr(heel,'location',[(4040,(-11.,-48.,-184.)),(4045,(-8.,-82.,-32.)),(4050,(-8.,-52.,18.)),(4053,(-1.,-12.,-6.)),(4056,(0.,0.,-2.)),(4060,(0.,0.,0.))])
        else:rise(heel,[(4040,139),(4045,35),(4050,0),(4060,0)])
        attr(heel,'rotation_euler',[(f,(radians(a),sg*radians(b),0)) for f,a,b in ([(4042,-27,-3),(4046,-8,1),(4050,-7,1),(4053,-9,-2),(4055,-1,0),(4058,0,0)] if left else [(4042,-5,3),(4050,0,0)])])
        part('莲座',[(102,752),(126,737),(133,755),(152,777),(152,839),(101,840)],-32,14,marble,shade,heel)
        footdetail=interp([(103,808),(106,827),(117,837),(129,832),(138,815),(133,801),(121,797),(132,790),(144,795),(138,780),(145,768),(157,778)],4)
        part('卷叶  /  Volute',footdetail+[(158,851),(89,851),(102,837)],-40,15,brass,gold,heel,0.)
        if left:
            # The western shoe has a vertical shaded return on its outer edge.
            part('脚侧阴刻',[(156.55,777),(158.35,778),(159.45,844.),(159.4,847.6),(156.05,847.6)],-41.8,-38.85,sepia,shade,heel,.26)
        trace(label+'莲缘',[(110,836),(125,840),(139,831),(144,814),(139,800),(128,793)],-41,.8,heel,sg,m=gold)
        if left:
            # Recessed basalt bed whose underside is visible as the western
            # support rolls up to the edge of the white marble landing.
            bed=empty('西 · 座底翻石',stone,arch)
            attr(bed,'location',[(4039,(-126.,-32.,-343.)),(4045,(-148.,-155.,-145.)),(4050,(-135.,-157.,-121.)),(4053,(-127.,-107.,-144.)),(4057,(-125.,-17.,-199.)),(4060,(-125.,6.,-202.))])
            attr(bed,'rotation_euler',[(4040,(0.,-.18,0.)),(4045,(0.,-.19,0.)),(4050,(0.,-.202,0.)),(4057,(0.,0.,0.))])
            attr(bed,'scale',[(4039,(.83,1.,1.)),(4045,(.84,1.,1.)),(4050,(.94,1.,1.)),(4052,(.91,1.,1.)),(4057,(.01,.01,.01)),(4058,(0.,0.,0.))])
            poly('座底  /  Bed',[(-33,660),(33,660),(33,726),(-33,726)],-19,31,bedmat,shade,stone,bed,bevel=1.1)
        def rock(name,keys):
            rock=empty(label+name,stone,arch)
            attr(rock,'location',[(f,(sg*x,y,-d)) for f,d,x,y,ax,ay,az in keys])
            attr(rock,'rotation_euler',[(f,(radians(ax),sg*radians(ay),sg*radians(az))) for f,d,x,y,ax,ay,az in keys])
            return rock
        crown=rock('拱顶 / Keystone',[(4055,562,0,56,0,0,4),(4063,347,0,55,0,0,4),(4066,83,0,52,0,0,2),(4068,47,0,39,0,0,0),(4070,13,0,22,0,0,0),(4072,-2,0,0,0,0,0),(4076,0,0,0,0,0,0),(4079,0,0,0,0,0,0)])
        # The two halves have separate stops. The west half overtakes the
        # east half at the top of the arc before dropping into its seat.
        if left:
            attr(crown,'location',[(f,(u,y,-d)) for f,u,y,d in
                 [(4055,0,56,562),(4063,0,55,347),(4066,1,51,97),(4068,-2,34,54),
                  (4070,2,16,16),(4072,2,1,-3),(4074,1,0,-6),(4076,0,0,-3),(4077,0,0,-1),(4079,0,0,0)]])
        else:
            attr(crown,'location',[(f,(u,y,-d)) for f,u,y,d in
                 [(4055,0,56,562),(4063,0,55,347),(4066,0,52,97),(4068,1,39,59),
                  (4070,4,22,28),(4072,15,3,17),(4074,9,0,6),(4076,4,0,1),(4077,1,0,0),(4079,0,0,0)]])
        wing=rock('拱肩  /  Spring stone',
             [(4042,521,4,48,-6,8,-15),(4046,422,6,27,-8,6,-4),(4050,321,5,11,-10,1,-4),(4055,268,0,14,-7,0,-7),
              (4058,178,4,19,-7,0,-6),(4062,116,8,20,-7,0,-6),(4066,49,5,10,-4,0,-4),(4069,11,3,2,-2,0,-2),(4073,-11,4,0,0,0,0),(4076,-7,3,0,0,0,0),(4081,0,0,0,0,0,0)] if left else
             [(4054,547,16,60,-3,6,3),(4059,344,17,60,1,6,3),(4061,188,6,58,7,6,3),(4062,146,6,58,7,6,3),(4064,84,2,55,10,6,0),
              (4066,66,6,40,6,5,0),(4068,33,10,12,3,2,0),(4069,21,5,8,2,1,0),(4070,15,4,7,1,1,0),(4072,-1,3,3,1,1,0),(4074,-1,1,1,1,.5,0),(4078,0,0,0,0,0,0)])
        # Closed limestone tenons rotate into recesses behind the jambs.
        # Their darker underside remains visible when the pieces roll up.
        tenon=empty(label+'拱肩榫石',stone,arch)
        stops=([(4050,947,116,4),(4053,833,121,7),(4056,715,134,8),
                (4061,614,133,7),(4065,566,129,7),(4068,495,119,4),
                (4071,458,110,0),(4076,450,108,0)] if left else
               [(4056,953,121,4),(4059,801,125,8),(4061,673,141,10),
                (4064,600,140,9),(4067,559,110,9),(4070,475,131,8),
                (4072,465,116,3),(4076,458,106,0)])
        attr(tenon,'location',[(f,(sg*x,((-83 if left else -41) if f<4068 else 2.),660-t)) for f,t,x,a in stops])
        attr(tenon,'rotation_euler',[(f,(radians(-a),sg*radians(-a*.27),sg*radians(a*.3))) for f,t,x,a in stops])
        attr(tenon,'scale',[(stops[0][0]-1,(0,0,0)),(stops[0][0],(1,1,1)),(4063 if left else 4061,(1,1,1)),(4071 if left else 4066,(.12,.3,.14)),(4075,(0,0,0))])
        part('拱榫 · 石面',[(-19,575),(-9,572),(18,656),(-17,664)],-23,22,marble,shade,tenon)
        part('拱榫 · 底面',[(-17,663),(18,655),(6,700),(-14,710)],-26,22,bedmat,shade,tenon)
        if not left:
            # The sunward return of the keystone rolls up from the outer flank.
            cap=empty('东 · 迎光楔',stone,arch)
            stops=[(4055,91,1030,0),(4058,108,880,4),(4061,115,713,5),
                   (4064,124,642,8),(4066,126,612,9),(4067,130,575,10),(4069,125,520,6),
                   (4071,118,473,4),(4074,114,456,0)]
            attr(cap,'location',[(f,(x,-65,660-t)) for f,x,t,a in stops])
            attr(cap,'rotation_euler',[(f,(radians(-.32*a),radians(-a),radians(-a))) for f,x,t,a in stops])
            attr(cap,'scale',[(4055,(0,0,0)),(4058,(.43,.42,.54)),(4062,(.77,1,.8)),(4067,(1,1,.915)),(4069,(.77,.94,.89)),(4073,(0,0,0))])
            part('迎光斜面',[(-27,441),(0,449),(19,462),(36,502),(31,603),(29,660),(-4,654),(-8,553),(-26,526)],-13,25,marble,shade,cap)
            part('迎光回边',[(-4,654),(29,660),(27,676),(-4,673)],-13,25,umbra,shade,cap)
        cut=(.74 if left else .29)
        def split(path):
            h=(len(path)-6)*cut
            n=int(h)
            p=tuple((1-(h-n))*a+(h-n)*b for a,b in zip(path[n],path[n+1]))
            return [*path[:n+1],p],[p,*path[n+1:]]
        def segmented(name,p1,p2,z,back,m,side):
            a,b=split(p1);q,d=split(p2)
            part(name+' I',a+q[::-1],z,back,sunk if m==sunlit else m,side,crown,.42)
            part(name+' II',b+d[::-1],z,back,m,side,wing,.42)
        segmented('弧冠  /  Vault',outer,arch1,-24,23,marble,amethyst)
        segmented('内券  /  Reveal',arch1,arch2,-13,19,sunlit,amethyst)
        segmented('金弧  /  Leaf stop',arch2,arch3,-8,20,liner,liner)
        for p,path in zip((crown,wing),split(arch2)):
            stroke=trace(label+'弧底折光',path,-14,.87,p,sg,m=light,smooth=False)
            attr(stroke,'scale',[(4221,(0,0,0)),(4222,(1,1,1))])
        if not left:
            sidepiece=rock('耳石 / Voussoir',[(4051,450,19,73,0,9,4),(4058,276,10,54,4,7,6),(4061,206,2,36,4,6,2),
                 (4064,120,2,17,4,3,1),(4067,41,0,8,2,1,0),(4070,5,0,3,1,0,0),(4076,-2,0,0,0,0,0),(4081,0,0,0,0,0,0)])
            part('肩台',[(101,472),(130,472),(130,604),(101,603)],-24.083,27,marble,amethyst,sidepiece,.076)
            part('边镶',[(117,472),(130,472),(130,604),(117,604)],-29.083,-22,marble,edges,sidepiece,.075)
            part('影壁',[(85,472),(102,472),(102,604),(85,603)],-13.14,23,umbra,amethyst,sidepiece)
            part('饰边',[(74,472),(86,472),(86,604),(74,604)],-8.14,22,liner,edges,sidepiece)
        profile=interp([(0,325),(30,333),(62,348),(90,368),(114,388)],5)+[(108,403),(108,413),(132,435),(148,454),(138,467),(130,480)]
        inner=interp([(0,335),(30,342),(58,356),(79,369),(103,390)],5)+[(98,402),(98,419),(119,438),(135,455),(125,467),(117,480)]
        segmented('冠顶棱',profile,inner,-29,-23,marble,edges)
        if left:
            part('左隅 · 菱刻',interp([(85,448),(79,444),(84,439),(92,436),(98,438),(106,444),(102,447),(94,451),(89,450)],3),-15.5,-12.9,sepia,fine,wing,.3)
            trace(label+'回折',[(64,446),(75,452),(83,460)],-14.14,1.07,wing,sg,m=fine)
        else:
            trace(label+'琥珀线',[(117,480),(117,513),(118,518),(110,523),(109,528),(108,550),(108,584),(108,602)],-29.65,.74,sidepiece,sg,m=fine)
            trace(label+'阴刻',[(85.5,478),(85.5,525),(85.5,604)],-13.54,.62,sidepiece,sg,m=sepia)
            trace(label+'内镶',[(74,478),(74,527),(74,604)],-8.54,.57,sidepiece,sg,m=sepia)
            trace(label+'转角',[(74,599),(74,690),(66,707),(66,795),(70,808),(84,815)],-8.74,.93,column,sg,m=sepia)
        trace(label+'弧冠金丝',[(13,345),(39,353),(65,368),(91,389)],-25,.42,crown,sg)
        # Hairline chisel cuts stay on their respective stones during the rise.
        for iy,(path,which,dep,thick) in enumerate([(arch3,sepia if sg==1 else fine,-8.45,1.08),(arch2,sepia if sg==1 else fine,-13.47,.56),(arch1,bright_edge,-24.62,.92),(inner,sepia if sg==1 else edges,-29.78,.27)]):
            for cap,ps in zip((crown,wing),split(path)):
                trace(label+'刻线 %d'%iy,ps,dep,thick,cap,sg,m=which,smooth=False)
        trace(label+'门柱雕线',[(109 if sg>0 else 118,jambtop+2),(109 if sg>0 else 118,714),(110 if sg>0 else 119,741),(115 if sg>0 else 124,752),(118 if sg>0 else 129,763)],-29.55,.61,column,sg,m=sepia if sg==1 else edges)
        trace(label+'框底线',[(86,jambtop),(86,766),(86,795),(88,806),(96,812)],-13.56,.91,column,sg,m=sepia if sg==1 else edges)
        part('楔饰',[(0,333),(7,335),(11,344),(19,345),(24,352),(11,351),(8,361),(0,364)],-30,-22,keystone,edges,crown)
        trace(label+'星冠刻线',[(0,335),(6,338),(10,345),(18,345),(22,349),(20,352),(17,355),(23,359),(45,369)],-30.7,.38,crown,sg,m=sepia if sg==1 else edges)
        trace(label+'心棱',[(0,346),(5,347),(9,350),(7,354),(8,359),(12,364)],-30.91,.41,crown,sg,m=sepia if sg>0 else fine)
        part('叶眉',[(0,345),(6,348),(7,354),(10,361),(0,360)],-30.74,-29,marble,edges,crown)
        part('侧楔饰',[(126,435),(136,443),(139,454),(129,455),(126,451),(119,445),(119,436)],-31,-20,marble,edges,wing)
    make_doors(sc,empty,poly,trace,arch,doors,metals,effects,marble,brass,inlay,east,west,gold,edges,sepia,line,constant)
    # Lit motes lifted off the jambs by the first rush of air.
    import random
    rng=random.Random(908)
    for i in range(74):
        x=rng.gauss(6.,23.)
        t=rng.uniform(405.,798.)
        d=rng.uniform(-44.,-14.)
        r=.34+1.22*rng.random()**3
        k=rng.uniform(1.,1.92)
        center=pt(x,t,d)
        mote=poly('流萤 %02d'%i,[(x-r,t),(x,t-k*r),(x+r,t),(x,t+k*r)],d,d+.32,light,light,effects,arch,offset=center,bevel=0)
        mote.visible_shadow=False
        start=rng.randint(4218,4222)
        attr(mote,'location',[(start,center),(start+7,center+Vector((x*.38,-rng.uniform(18.,66.),rng.uniform(7.,42.))))])
        attr(mote,'scale',[(start,(0,0,0)),(start+2,(1,1,1)),(start+6,(0,0,0))])
    doorlight.output()

def make_doors(sc,empty,poly,trace,arch,doors,metals,effects,marble,brass,inlay,east,west,gold,edges,dusk,line,constant):
    for sg in (-1,1):
        left=sg<0
        label='西扇   ·   ' if left else '东扇   ·   '
        hinge=empty(label+'合页  /  Hinge',doors,arch)
        pivot=(sg*74,1,0)
        hinge.location=pivot
        attr(hinge,'rotation_euler',[(f,(0,0,-sg*radians(angle))) for f,angle in
            [(4221,0),(4222,7),(4223,13),(4224,19),(4225,24),(4226,28),(4227,34),(4228,41),(4229,53),(4231,84),(4233,96)]])
        lower=empty(label+'下半扇  /  Lower',doors,hinge)
        upper=empty(label+'上半扇  /  Upper',doors,hinge)
        def fly(o,points):
            attr(o,'location',[(f,(x*sg,dy,-drop)) for f,drop,x,dy in points])
        fly(lower,[(4041,225,11,3),(4043,132,15,2),(4045,55,6,-1),(4047,34,12,-2),(4050,4,6,0),(4054,4,1,0),(4058,0,0,0)] if left else
                  [(4043,165,16,0),(4046,67,14,0),(4050,44,7,1),(4053,33,5,1),(4057,0,1,1),(4060,0,0,0)])
        attr(lower,'rotation_euler',[(f,(radians(a),sg*radians(b),sg*radians(z))) for f,a,b,z in
             ([(4043,-10,2,8),(4048,-4,2,5),(4055,0,0,0)] if left else [(4043,5,1,19),(4050,4,2,9),(4056,0,0,0)])])
        fly(upper,[(4050,520,0,22),(4055,298,1,22),(4056,291,0,22),(4057,223,1,22),(4059,185,3,21),(4061,99,4,16),(4062,70,7,16),(4065,26,6,12),(4066,27,8,10),(4067,17,8,3),(4068,5,5,0),(4070,1,1,0),(4073,0,0,0)] if left else
                  [(4051,480,5,24),(4055,256,5,20),(4056,258,1,18),(4057,190,1,18),(4059,167,1,15),(4060,156,1,14),(4061,138,1,13),(4062,115,3,13),(4065,48,5,6),(4068,6,1,2),(4070,1,1,0),(4073,0,0,0)])
        attr(upper,'rotation_euler',[(f,(radians(ax),sg*radians(ay),sg*radians(az))) for f,ax,ay,az in
            [(4051,4,1,15),(4058,4,1,6),(4062,3,0,5),(4067,1,0,1),(4070,0,0,0)]])
        top=interp([(0,393),(13,398),(35,409),(54.5,424)],5)+[(54.5,453),(69,461),(75.5,470)]
        join=([(75.5,684),(43,678),(12,657),(0,663)] if left else [(75.5,654),(32,679),(0,684)])
        base=join[::-1]+[(75.5,694),(67,707),(67,799),(71,809),(81,816),(.0,816)]
        panel=west if left else east
        if left:
            # A short tongue fits over the irregular break in the lower
            # leaf until the upper fillet slides over the joint.
            tongue=empty('西扇 · 接榫',doors,hinge)
            fly(tongue,[(4050,133,7,14),(4053,53,4,12),(4056,0,2,11),
                        (4058,4,1,10),(4060,29,0,10),(4062,63,0,10)])
            attr(tongue,'scale',[(4049,(0,0,0)),(4050,(1,1,1)),(4058,(1,1,1)),(4062,(0,0,0))])
            poly('接榫 · 西扇',[(0,641),(18,645),(52,654),(75,664),(75,704),(0,697)],-.1,3.1,panel,dusk,doors,tongue,sg,pivot,.24)
        else:
            # Fold the angled upper rebate into the right-hand leaf.
            wedge=empty('东扇 · 斜榫',doors,hinge)
            fly(wedge,[(4051,214,4,14),(4054,79,4,12),(4056,0,1,13),(4058,4,1,15),(4060,32,0,15)])
            attr(wedge,'scale',[(4050,(0,0,0)),(4051,(1,1,1)),(4058,(1,1,1)),(4061,(0,0,0))])
            poly('接榫 · 东扇',[(0,632),(33,607),(56,584),(75,597),(75,689),(0,696)],-.1,3.1,panel,dusk,doors,wedge,sg,pivot,.24)
        def part(name,ps,d,b,p,mat=panel,side=dusk,c=doors,bevel=.35):
            return poly(label+name,ps,d,b,mat,side,c,p,sg,pivot,bevel)
        part('尖拱门芯',top+join,.12,14,upper,side=panel,bevel=.0)
        part('锁板',base,0,14,lower,side=panel,bevel=.0)
        part('门楣  /  Chamfer',interp([(0,393),(18,400),(37,409),(54.4,424)],4)+[(54.4,454),(68,462),(75,470),(75,604),(69,597),(69,473),(49.6,457),(49,426),(35,416),(14,404),(0,400)],-2,.5,upper,side=panel)
        # Hairline shadow of the locking leaves.
        trace(label+'内侧斜边',[(66.9,665),(64.3,703),(64.3,785),(66.3,798),(70.6,805),(80.7,808)],-2.46,1.07,lower,sg,pivot,m=dusk)
        trace(label+'门缝',[(.11,407),(.11,580),(.11,657)],-.24,.22,upper,sg,pivot,m=panel,smooth=False)
        trace(label+'门缝下',[(.11,686),(.11,816)],-.26,.22,lower,sg,pivot,m=panel,smooth=False)
        # Pearlescent inlaid copper, split at the lock between two interlocking sculpted leaves.
        def stroke(name,ps,p,r=.96,z=-3.4,smooth=True,mat=line):
            trace(label+name+' · 嵌线',[(q-1.37*sg,qz+1.79) for q,qz in ps],z+1.39,r*1.22,p,sg,pivot,m=dusk,smooth=smooth)
            return trace(label+name,ps,z,r*1.99,p,sg,pivot,m=mat,smooth=smooth)
        stroke('上叶轮廓',[(0,450),(6,439),(12,424),(19,423),(26,430),(34,447),(43,446),(39,466),(51,472),(60,484),(59,496),(49,515),(38,533),(20,553),(12,568),(7,579),(9,597)],upper,1.15)
        stroke('上叶辅线',[(48,516),(59,524),(64,536),(64,596)],upper,.86)
        stroke('上叶下缘',[(0,540),(4,550),(10,558),(16,564),(21,561)],upper,1.35)
        stroke('锁扣上缘',[(9,597),(16,610),(25,619),(19,622),(8,631),(0,630)],upper,1.5)
        stroke('长直肋',[(64,596),(64,623),(59,634),(63,651),(62,669),(57,679)],upper,1.17)
        stroke('长直肋下',[(57,679),(53,689),(47,699),(39,705)],lower,1.17)
        stroke('下叶轮廓',[(39,704),(48,720),(56,741),(59,756),(58,770),(54,782),(46,791),(33,798),(19,795),(10,788),(5,779),(7,769)],lower,1.37)
        stroke('花蕊',[(0,769),(4,773),(7,772),(10,764),(16,763),(18,757),(22,756),(21,753),(17,751),(13,752),(12,756),(9,757),(6,752)],lower,1.27)
        stroke('叶结',[(39,704),(48,699),(54,688),(57,698),(62,706),(54,709),(48,715),(39,704)],lower,1.31,smooth=False)
        stroke('锁心轻纹',[(0,633),(9,640),(16,648),(22,652),(19,654),(13,653),(9,650),(6,652),(8,657),(10,660),(6,661),(3,660),(3,672)],upper,1.28)
        def jewel(name,coords,p):
            part(name,coords,-5.8,-.45,p,inlay,gold,metals,.42)
        jewel('锁心',[(0,619),(6,628),(17,624),(11,633),(16,638),(12,641),(12,645),(18,650),(12,651),(8,647),(5,651),(6,657),(4,662),(0,686)],upper)
        jewel('荷苞',[(0,714),(6,726),(9.4,738),(9.2,743),(6,748),(6.3,752),(10,756),(15,755),(20,753),(16,761),(10,762),(7,773),(3,767),(4.7,762),(1.3,758),(0,751)],lower)
        jewel('心印',[(0,772),(4,777),(0,789)],lower)
        jewel('星蕊',[(0,411),(6,418),(0,424)],upper)
        jewel('雪绫',[(0,441),(6,451),(0,463)],upper)
        jewel('垂饰',[(0,540),(7,553),(16,560),(13,565),(0,554)],upper)
        jewel('边饰',[(63,626),(65,632),(62,638),(57,633)],upper)
        # Shallow recessed rails ride in the door instead of remaining on the wall.
        part('立面垫边',[(68,684),(75,684),(75,694),(66.4,705),(66.4,795),(64,800),(64,702),(71,690)],-2.1,.4,lower,side=panel)

