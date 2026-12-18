"""Closed 3D stone motions in dolly units. Coordinates of a contact are
measured at the lower moulding, 0.84 units below the horizontal top.
Each slab makes a single approach to the apex and eases onto its bearing.
"""
from bisect import bisect_right
from math import cos,pi
import numpy as np

def smooth(a,b,v):
    t=max(0.,min(1.,(v-a)/(b-a)))
    return t*t*(3.-2.*t)

def cubic(x,knots):
    if x<=knots[0][0]:return knots[0][1]
    if x>=knots[-1][0]:return knots[-1][1]
    i=bisect_right(knots,(x,float('inf')))-1
    def tangent(j):
        if j==0 or j==len(knots)-1:return 0.
        a,b,c=knots[j-1:j+2]
        u=(b[1]-a[1])/(b[0]-a[0])
        v=(c[1]-b[1])/(c[0]-b[0])
        return 0. if u*v<=0 else 2.*u*v/(u+v)
    a,b=knots[i:i+2]
    h=b[0]-a[0]
    t=(x-a[0])/h
    return a[1]+(b[1]-a[1])*t*t*(3.-2*t)+h*t*(1-t)*((1-t)*tangent(i)-t*tangent(i+1))

def columns(incoming,records):
    # Every longitudinal bearing has a common set of vertical measurements.
    return [incoming+[(x,v[j]) for x,*v in records] for j in range(len(records[0])-1)]

steps={
241:columns([(3966.,-76.),(3990.,-32.),(4007.,-8.2),(4016.,-2.5)],[
    (4024.,1.22,.64,.34,.97),(4033.,2.57,2.25,2.,2.39),
    (4040.,2.17,1.72,1.58,2.11),(4045.62,1.60,1.09,.78,1.49),
    (4049.45,1.09,.62,.38,1.06),(4055.,.23,.06,.03,.28),(4060.,0.,0.,0.,0.)]),
242:columns([(3986.,-69.),(4007.,-34.),(4025.,-8.),(4032.,-3.)],[
    (4041.,.21,.53),(4045.62,1.02,1.09),(4052.,2.14,2.23),(4056.93,1.99,2.48),
    (4062.84,1.23,2.39),(4068.44,.43,1.82),(4073.79,.02,1.12),
    (4079.,0.,.23),(4083.,0.,0.)]),
243:columns([(4003.,-71.),(4027.,-32.),(4044.,-9.)],[
    (4056.,-3.11,-.9),(4063.,-.09,1.05),(4068.44,.85,2.26),
    (4071.41,1.18,2.55),(4073.79,1.44,2.37),(4076.28,2.18,2.1),
    (4079.96,2.55,1.78),(4081.1,2.57,1.62),(4083.21,2.52,1.25),
    (4087.4,.89,.46),(4091.,.019,.02),(4094.,0.,0.)]),
243.5:columns([(4012.,-68.),(4034.,-36.),(4051.,-12.),(4066.,-4.2)],[
    (4074.,-.68,-.73,-.51,-.42,-.37),
    (4080.,1.89,1.97,2.02,2.03,2.19),
    (4083.21,2.,2.16,2.32,2.43,2.59),
    (4085.35,1.66,1.84,2.00,2.14,2.78),
    (4088.18,1.37,1.57,1.74,1.89,2.77),
    (4090.99,.87,1.09,1.31,1.43,2.51),
    (4093.67,.46,.67,.88,1.02,2.13),(4095.76,.21,.38,.52,.68,1.76),
    (4100.,.0,.03,.11,.26,1.02),(4106.,0.,0.,0.,.0,.18),(4110.,0.,0.,0.,0.,0.)]),
244:columns([(4024.,-68.),(4046.,-28.),(4061.,-6.)],[
    (4068.,-.82,-1.74,-2.33),(4074.,1.6,.8,.53),(4080.,2.72,1.88,1.51),
    (4084.,2.50,2.14,2.14),(4088.,1.97,1.88,2.36),(4091.,1.42,1.51,1.89),
    (4096.,1.03,.41,.94),(4100.,.97,.14,.79),(4104.,.26,.02,.34),(4109.,0.,0.,0.)]),
245:columns([(4034.,-72.),(4058.,-24.),(4068.,-9.)],[
    (4080.,-.9,-1.2,-1.6),(4086.,1.34,.72,.68),(4091.,1.98,1.34,1.31),
    (4095.76,2.30,.58,.85),(4098.80,2.18,.34,1.20),(4103.,1.58,.12,2.22),
    (4106.07,1.05,.03,2.03),(4111.,.3,0.,1.08),(4117.,0.,0.,.22),(4121.,0.,0.,0.)])
}
def part(k,x):
    stops={241:(-4.94,-.73,3.98),242:(-3.822,),243:(-2.30,),
           243.5:(-2.30,-1.48,-.73,1.48),244:(-3.822,3.822),245:(-2.15,1.95)}
    return bisect_right(stops[k],x)
def z(k,x,t):
    v=cubic(t,steps[k][part(k,x)])
    if k==244 and x>3.821:
        v+=.47*smooth(4061.,4068.,t)*smooth(4081.,4075.,t)
    if k==244 and x< -3.821:
        v+=.36*smooth(4080.,4085.,t)*smooth(4107.,4096.,t)
    return v

def rear(k,x,t):
    # A shallow ramp at the rear of each stone starts to bear on the
    # arriving one. It is disengaged while the nose is still in the mist.
    v=z(k,x,t)
    if k==245:return -v*smooth(4083.,4092.,t)
    next_k={243:243.5,243.5:244}.get(k,k+1)
    w=z(next_k,x,t)
    if k==241:
        # The first return disappears into the rising grade before the
        # neighbouring flight is fully seated.
        q=max(.0,w-.65)*smooth(4067.,4073.1,t)*smooth(4079.5,4074.,t)
        return q*min(1.,max(0.,(v+1.)*2.))
    if k==243:
        # The half-flight behind the two-piece front rises over the rear
        # of the previous running bond. Its projecting edge must stay visible.
        m=smooth(4078.5,4084.9,t)
        lift=(min(.34,w-1.59)-v)*m*smooth(4097.8,4092.,t)
        return lift+max(0.,w-.44)*smooth(4094.7,4098.,t)*smooth(4107.,4102.,t)
    if k==243.5:
        return (w-v)*smooth(4073.,4082.,t)*.78
    if k==244:
        return (w-v)*smooth(4078.,4086.,t)*.03-.92*smooth(4092.,4096.,t)*smooth(4112.,4106.5,t)
    if k==242:
        return (w-v)*smooth(4056.,4064.,t)*smooth(4082.,4073.,t)*.023
    return max(0.,w-v-2.02)*smooth(-1.,.05,v)

def key(ob,cam,k,x):
    from bisect import bisect_left
    start=max(0,bisect_left(cam,steps[k][0][0][0])-2)
    end=min(len(cam),bisect_left(cam,steps[k][0][-1][0]+36.)+2)
    ob['transverse_center']=x
    ob['front_station']=float(k)
    basis=ob.shape_key_add(name='Rest',from_mix=False)
    q=ob.shape_key_add(name='Settling grade',from_mix=False)
    q.slider_min=-1.
    q.slider_max=1.
    v=np.empty((len(q.data),3),'f')
    q.data.foreach_get('co',v.ravel())
    v[:,2]+=3.2*np.clip(v[:,1]/v[:,1].max(),0.,1.)
    q.data.foreach_set('co',v.ravel())
    if start>1:
        ob.location.z=-.416*(steps[k][0][0][0]-cam[0]+241.)
        ob.keyframe_insert(data_path='location',index=2,frame=1)
        ob.location.z=steps[k][0][0][1]
        ob.keyframe_insert(data_path='location',index=2,frame=start)
    for i in range(start,end):
        ob.location.z=z(k,x,cam[i])
        ob.keyframe_insert(data_path='location',index=2,frame=i+1)
        q.value=max(-.98,min(.98,rear(k,x,cam[i])/3.2))
        q.keyframe_insert(data_path='value',frame=i+1)
    for owner in (ob,q.id_data):
        for layer in owner.animation_data.action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for p in fc.keyframe_points:p.interpolation='LINEAR'
