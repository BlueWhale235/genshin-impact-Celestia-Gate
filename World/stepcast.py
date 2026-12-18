"""Independent sections of the last cut-stone flights."""
import numpy as np
import marquetry,levitation

def finish(mats,k,index,length,section,span,x0,x1,approach):
    import causeway as w
    a=w._Stonework()
    L,R=w.X_RAIL,w.X_SIDE
    relief0=section-int(section)
    # The crown and overhanging return are turned as one body. Each real
    # carving has its own buried back; mechanical splits never double it.
    l,r=max(-L,x0),min(L,x1)
    p=[(l+.0001,.005),(r-.0001,.005),(r-.0001,length-.005),(l+.0001,length-.005)]
    a.profile(p,[(-4.70,.101,'wall'),(-3.85,.03,'wall','fascia'),
                 (-1.12,.008,'wall','fascia'),(-1.075,.008,'wall','fascia'),
                 (-1.058,.023,'wall','fascia'),(-.877,.023,'wall','fascia'),
                 (-.842,0.,'wall','fascia'),(-.168,0.,'wall','fascia'),(-.165,.001,'rose','fascia')],'rose')
    if l< -R or r>R:
        for s in [-1,1]:
            m,n=sorted((s*l,s*r))
            u,v=max(R,m),min(L,n)
            if v-u<.005:continue
            a.block(s*(u+.0001),s*(v-.0001),.005,length-.005,-.1647,-.0622,
                    'rose','rose',.004,'sunstone','fascia')
            marquetry.carving(a,s,u,v,length,section,span)
    if l<R and r>-R:
        w._tile_bond(a,length,int(section),True,max(l,-R),min(r,R),False,relief0,span)
    count=len(a.verts)
    for s in (-1,1):
        if (s<0 and x0>=-L) or (s>0 and x1<=L):continue
        if section==0:w._abutment(a,s,length)
        else:
            a.block(s*(L+.006),s*w.X_EDGE,.006,length-.006,-4.14,-.024,
                    'rose','stone',.032,'stone','fascia')
            if s<0:a.block(-w.X_EDGE,-L-.006,.001,.004,-.88,-.046,'rose','rose',0.,'rose','rose')
            a.block(s*(L+.182),s*(w.X_EDGE-.18),.011,length-.011,-4.61,-4.139,
                    'rose','recess',.047,'trim')
            w._parapet(a,s,length)
    for j,face in enumerate(a.faces):
        if min(face)<count or a.ids[j]==w.MATERIALS.index('carving'):continue
        ps=[a.verts[u] for u in face]
        if max(abs(p[0]) for p in ps)>8.58 and min(p[2] for p in ps)<-.11 and max(p[1] for p in ps)<5.11:
            a.ids[j]=w.MATERIALS.index('fascia')
    a.verts=[(x,y,z-(w.GRADE_DROP-(.022 if abs(x)>=L-.0001 else 0.))*
            (1-y/length if approach else 1.)) for x,y,z in a.verts]
    mesh=marquetry.register(a.mesh('Way | Retracting ashlar %g/%d'%(k,index),mats),section,length,span)
    cap=mesh.attributes.new('cap','FLOAT','POINT')
    vals=np.zeros(len(a.verts),'f')
    vals[:count]=2. if (k==242 and index==1) or (k==0 and x0==-3.822 and x1==-2.896) else 1.
    cap.data.foreach_set('value',vals)
    return mesh

def approach(col,mats,root,cam,number,j,length,offset):
    import causeway as w
    breaks={241:(-4.94,-.73,3.98),242:(-3.822,-2.896),243:(-2.30,),243.5:(-2.30,-1.48,-.73,1.48),
            244:(-3.822,3.822),245:(-2.15,1.95)}
    for k in ((243,243.5) if number==243 else (number,)):
        span=.5 if number==243 else 1.
        section=j+(k-number)
        start=offset+(k-number)*length
        bounds=(-w.X_EDGE,)+breaks[k]+(w.X_EDGE,)
        for i,(x0,x1) in enumerate(zip(bounds,bounds[1:])):
            mesh=finish(mats,k,i,length*span,section,span,x0,x1,k==245)
            label=('Way | Landing joint ' if k==245 else 'Way | %03d.%d | Procession '%(number//4,number%4))
            ob=w._object(col,label+str(i+(10 if k>number else 0)),mesh,root,start)
            levitation.key(ob,cam,k,(x0+x1)*.5)
