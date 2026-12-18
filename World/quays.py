"""A 25-bay articulated causeway. Horizontal masonry, pilaster supports
and inlays have their own timings, repeated in world coordinates every lap.
Recorded moulding heights are controls for the actual 3D lift curves."""
from bisect import bisect_left
from levitation import cubic,smooth

# These are developed widths along the cut, not image or UV offsets.
cuts={
    'slab':(), 'steps':(-2.30,-1.48,-.73,1.48),
    'keystone':(-3.82,3.82),'overlap':(-4.94,1.48,2.48,3.45),
    'stagger':(-4.94,-.19,3.98),'reveal':(-3.822,-2.896),
    'shoulder':(-2.3,),'quoin':(1.74,),'plinth':(-2.15,1.95)
}
# Each record specifies travel along a flight at a measured dolly distance,
# followed by the elevation of each independently cut slab, left to right.
# A separate left and right cantilever carries the full width of each bay.
studies={
    20:('stagger',78.29,[0.,0.,0.,0.]),
    21:('shoulder',95.43,[.15,.16]),
    22:('slab',112.57,[2.24]),
    23:('reveal',129.71,[-.02,-.08,-.08]),
    24:('steps',103.82,[.44,.67,.42,.41,.50]),
    25:('keystone',120.96,[1.44,2.59,1.51]),
    26:('reveal',95.59,[.23,.25,.25]),
    27:('steps',112.73,[1.60,1.73,1.84,2.04,2.89]),
    28:('keystone',129.87,[1.98,2.17,1.93]),
    29:('quoin',135.0,[.46,.22]),
    30:('steps',84.88,[.0,.0,.0,.0,.0]),
    31:('overlap',102.02,[2.65,2.31,2.84,3.42,2.84]),
    32:('shoulder',119.16,[2.65,2.16]),
    33:('keystone',136.3,[-.05,-.41,-.06]),
    34:('slab',111.,[2.19]),
    35:('steps',80.88,[0.,0.,0.,0.,0.]),
    36:('quoin',98.02,[.56,1.35]),
    37:('keystone',115.16,[1.48,1.11,1.67]),
    38:('reveal',132.30,[-.12,-.13,-.13]),
    39:('stagger',98.60,[2.47,2.06,1.72,1.38]),
    40:('stagger',115.74,[1.93,1.68,1.87,2.02]),
}
def style(k):
    t=k%100
    if t in studies:return studies[t][0]
    if k%4==0:return ('quoin','stagger','plinth','shoulder')[(k%100//4)%4]
    return ('steps','slab','reveal','keystone','shoulder','overlap','stagger','steps')[(t+t//4*3)%8]

def curve(k,i):
    phase=k%100
    peak=2.31+(((phase*23+i*5)%11)-5)*.049
    bias=((phase*31+23)%15-7)*.47
    offset=((i*27+phase*23)%9-4)*.79
    if style(k)=='steps':offset=(-5.,-3.7,-2.3,-.86,3.)[i]
    if style(k)=='stagger':offset=(4.7,1.9,-.8,-4.)[i]
    if style(k)=='reveal':offset=(-3.,3.4,3.4)[i]
    crest=111.2+bias-offset
    rest=crest-26.1
    m=0.
    if phase in studies:
        layout,d,heights=studies[phase]
        h=heights[i]
        if d<90.:
            rest=max(90.,rest)
        elif d<115.:
            # Invert the smooth settling arc. Keep the peak within the
            # natural limits, including the narrow treads cut on the east.
            peak=max(h+.045,peak)
            lo,hi=0.,1.
            for _ in range(20):
                u=(lo+hi)*.5
                if u*u*(3.-2.*u)<h/peak:lo=u
                else:hi=u
            crest=d+(1.-u)*25.2
            rest=crest-25.2
            if h<.21 and crest>118.:
                crest=116.75
                rest=d-3.4
        else:
            peak=max(h+.023,peak)
            crest=d-((peak-h)/.01255)**.5
            rest=crest-26.
    return rest,crest,peak

def elevation(d,p):
    rest,crest,peak=p
    if d<=rest:return 0.
    if d<=crest:return peak*smooth(rest,crest,d)
    return peak-.01255*(d-crest)**2

def ascend(ob,cam,anchor,p):
    first=max(0,bisect_left(cam,anchor-p[1]-79.)-1)
    last=min(len(cam)-1,bisect_left(cam,anchor-p[0])+1)
    if last<=0 or first>=len(cam):return
    if first>0:
        # A single continuous run under the clouds. Its resting depth is
        # derived from the ray to the bottom of the frame at that distance.
        ob.location.z=-.402*(anchor-cam[0]+26.)-37.
        ob.keyframe_insert(data_path='location',index=2,frame=1)
        if first>1:
            ob.location.z=elevation(anchor-cam[first-2],p)
            ob.keyframe_insert(data_path='location',index=2,frame=first-1)
    for i in range(first,last+1):
        ob.location.z=elevation(anchor-cam[i],p)
        ob.keyframe_insert(data_path='location',index=2,frame=i+1)
    for layer in ob.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for key in fc.keyframe_points:key.interpolation='LINEAR'

def make(col,mats,root,path,i,j,y,cache):
    import causeway as w,stepcast
    k=4*i+j
    t=style(k)
    # At expanded piers the projecting buttresses rise independently
    # of the running strips. The flat-sided bays use integral copings.
    l=w.X_RAIL if j==0 else w.X_EDGE
    bounds=(-l,)+cuts[t]+(l,)
    anchor=y+w.FLIGHT*j
    for idx,(a,b) in enumerate(zip(bounds,bounds[1:])):
        key=(j,t,idx)
        if key not in cache:
            cache[key]=stepcast.finish(mats,0,idx,w.FLIGHT,j,1.,a,b,False)
        name='Way | %03d.%d | Procession %d'%(i,j,idx)
        ob=w._object(col,name,cache[key],root,w.FLIGHT*j)
        ob['front_station']=float(k)
        ob['transverse_center']=(a+b)/2
        ob['cut_order']=t
        ascend(ob,path,anchor,curve(k,idx))
    if j==0:
        for side in (-1,1):
            if side not in cache:
                b=w._Stonework()
                w._abutment(b,side,w.FLIGHT)
                for idx,face in enumerate(b.faces):
                    pts=[b.verts[u] for u in face]
                    if max(abs(p[0]) for p in pts)>=8.58 and min(p[2] for p in pts)<-.11 and max(p[1] for p in pts)<5.11:
                        b.ids[idx]=w.MATERIALS.index('fascia')
                b.verts=[(x,u,z-w.GRADE_DROP+.022) for x,u,z in b.verts]
                cache[side]=w.marquetry.register(b.mesh('Way | Corbel %d'%side,mats),0,w.FLIGHT)
            name='Way | %03d.0 | '%i+('West' if side<0 else 'East')
            ob=w._object(col,name,cache[side],root,0.)
            ob['front_station']=float(k)
            phase=36+(i-36)%25
            if side<0:
                dt,scale=w.BAY_TIMING[phase]
            else:
                dt,scale=6.76-(phase%2)*5.85,.988
            if phase==56:dt+=(-3.35 if side<0 else -5.3)
            if phase==57:dt+=(-1.23 if side<0 else -13.2)
            if phase==58:dt+=(-.08 if side<0 else -8.5);scale=1.04 if side<0 else 1.13
            if phase==59:dt+=(-2.15 if side<0 else -11.75)
            if phase==60:dt+=(-3.45 if side<0 else -5.9)
            w._animate(ob,path,anchor+w.SPLAY+dt,travel=scale)
