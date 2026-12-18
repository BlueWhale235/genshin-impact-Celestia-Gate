"""Dolly calibration. The 3600 images correspond to source indices 642..4241."""
from math import sqrt,pi,atan
CX,CY=974.6,692.38
FOC=sqrt((CY-540)*(14778+540))
TAN=(CY-540)/FOC
FX=FOC*sqrt(1+TAN**2)
FZ=FX*sqrt(1+TAN**2)
END=4230.
OFF=641
PERIOD=1714.
def sample(pairs,t):
    # Shape-preserving cubic Hermite. Never causes a backward jolt at rest.
    if t<=pairs[0][0]:return pairs[0][1]
    if t>=pairs[-1][0]:return pairs[-1][1]
    i=next(i for i in range(len(pairs)-1) if pairs[i+1][0]>=t)
    def slope(u):
        a,b=pairs[u],pairs[u+1]
        return (b[1]-a[1])/(b[0]-a[0])
    def tangent(j):
        if j<=0:return slope(0)
        if j>=len(pairs)-1:return slope(j-1)
        a,b=slope(j-1),slope(j)
        if a*b<=0:return 0.
        da=pairs[j][0]-pairs[j-1][0];db=pairs[j+1][0]-pairs[j][0]
        return 3*(da+db)/((2*db+da)/a+(2*da+db)/b)
    dt=pairs[i+1][0]-pairs[i][0]
    k=(t-pairs[i][0])/dt
    f=k*k*(3.-2.*k)
    return (1.-f)*pairs[i][1]+f*pairs[i+1][1]+dt*k*(1-k)*((1.-k)*tangent(i)-k*tangent(i+1))
def route():
    y=[(3920,3920),(3945,3945),(3952,3952.1),(3960,3962),(3970,3974.5),(3980,3987.6),(3990,4000.1),(4000,4012.7),(4020,4038),(4040,4061.3),(4050,4072.1),(4065,4088.3),(4080,4103.3),(4090,4112),(4100,4119.65),(4120,4130.88),(4150,4140.66),(4170,4143.73),(4200,4146.),(4213,4146.51),(4215,4147.01)]
    y+=list(enumerate([4148.67,4151.42,4151.42,4153.54,4155.96,4158.83,4166.75,4172.31,4179.31,4183.39,4192.67,4198.89,4206.,4214.03,4221.6,4226,4230,4234,4238,4242,4246,4250,4254,4258,4262,4266],4216))
    return [float(t) if t<3945 else sample(y,t) for t in range(642,4242)]
def build(sc,col,path):
    import bpy
    data=bpy.data.cameras.new('天镜  /  %.3f mm'%(FOC*36/1920))
    data.type='PERSP'
    data.sensor_fit='HORIZONTAL'
    data.sensor_width=36
    data.lens=FOC*36/1920
    data.clip_start=.028;data.clip_end=60000.
    data.display_size=4.
    data.shift_x=(960-CX)/1920
    data.shift_y=0.
    cam=bpy.data.objects.new('行云  /  The Pilgrim',data)
    col.objects.link(cam)
    cam.rotation_euler=(pi/2+atan(TAN),0,0)
    sc.camera=cam
    for i,t in enumerate(path):
        if 0<i<1714:continue
        cam.location=(0,t,0)
        cam.keyframe_insert('location',frame=i+1,index=1)
    for la in cam.animation_data.action.layers:
        for s in la.strips:
            for bag in s.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    for i,name in [(1,'向天 · 远行'),(1715,'循环 · 第二周'),(3312,'缓行'),(3399,'唤门'),(3434,'合拢'),(3575,'启门'),(3581,'越界'),(3589,'白昼')]:
        sc.timeline_markers.new(name,frame=i)
    return cam
