"""Receding towers. Independent closed colonnades beyond the outer walkway."""
from masonry import Quarry,place
from enamel import Graph
def build(col):
    b=Quarry()
    rows=[(-1360,46),(-8,46)]
    for block in range(5):
        z=block*128
        for h,r in [(-7,46),(0,54),(6,54),(7,52),(9,46),(24,46),(26,48),(30,58),(34,58),(40,46),(99,46),(100,50),(103,50),(104,45),(118,45),(122,49)]:
            rows.append((z+h,r))
    rows+= [(640,49),(644,57),(650,57),(654,53),(658,57),(662,57),(666,51),(679,50),(684,66),(694,66),(694.5,0.)]
    b.lathe(rows,'stone',72)
    g=Graph('远城 • 群青','83b5da')
    z=g.split(g.incoming)[2]
    shade=g.mix(g.remap(z,-.23,.048,True),'74afda','86b8e0')
    c=g.mix(g.remap(z,-.047,.059,True),shade,'d1e4f4')
    m=b.mesh('天际线 • 远塔',{'stone':g.finish(g.glow(c))})
    # The far lanterns, seen across the ravine between the two arcades.
    s=Quarry()
    s.lathe([(-210.,4.5),(-102.,4.5),(-101.,5.8),(-97.,5.8),(-97.,4.4),
             (-47.,4.4),(-46.,6.3),(-44.,6.3),(-43.,4.4),(-11.,4.4),
             (-10.,8.5),(-8.,8.5),(-7.,5.),(-3.,7.),(0.,7.),(.1,0.)],'stone',24)
    gg=Graph('天际线 • 玉色','cee6fc')
    nx=gg.split(gg.norm)[0]
    y=gg.split(gg.pos)[2]
    light=gg.mix(gg.remap(nx,-.28,.17,True),'89b1de','e1e6ef')
    light=gg.mix(gg.remap(y,80.,-90.,True),light,'c4e5fa')
    cap=s.mesh('远亭 • 细柱',{'stone':gg.finish(gg.glow(light))})
    for i,(x,y,h,r) in enumerate([(-47,5220,60,.73),(-36,5628,57,.68),
                                  (11,6450,53,.78),(-109,5690,103,.73)]):
        if i==3:continue
        p=place(col,'天际线 • 亭柱 %d'%i,cap,x,y,h,(r,r,1.))
        p.visible_shadow=False
    # Gilded open lantern above the thin western post.
    q=Quarry()
    q.lathe([(55.,4.9),(62.,5.8),(62.7,8.2),(64.,8.2),(64.2,5.8)],'stone',36)
    for u in (-5.6,5.6):q.block(u,0,70.,1.65,2.,12.2,'stone')
    q.lathe([(75.9,8.1),(77.,9.5),(78.9,9.5),(79.3,8.9)],'stone',36)
    h=Graph('远亭 • 冠檐','aecde8')
    nx,ny,nz=h.split(h.norm)
    light=h.mix(h.remap(h.plus(nx,nz),-.55,.41,True),'819bc6','c4e5f9')
    crown=q.mesh('远亭 • 三柱亭',{'stone':h.finish(h.glow(light))})
    place(col,'天际线 • 悬灯',crown,-47,5220,0.).visible_shadow=False
    # Distant city ring. Shadows and foreground geometry occlude these towers.
    for k in range(1):
        for i,(x,y,h,s) in enumerate([(-1630,3950,1.097,1.34),(-243,3540,.426,.54),(-139,3799,.316,.419),(519,3682,.651,.806),(883,3652,.797,1.02),(1178,3774,.831,1.06),(48,3860,.201,.19)]):
            if i==1:continue  # The next loop already provides this drum.
            obj=place(col,'远城  /  %d · %d'%(i+51,k),m,x,y+3004,0.,(s,s,h))
            obj.visible_shadow=False
