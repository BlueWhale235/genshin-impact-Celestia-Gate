"""Stone carving primitives. All distances are in scene units."""
from math import sin,cos,pi,hypot,atan2,sqrt
import bpy
T=2*pi
def place(c,name,mesh,x=0,y=0,z=0,scale=1,angle=0):
    a=bpy.data.objects.new(name,mesh)
    c.objects.link(a)
    a.location=(x,y,z)
    a.scale=(scale,)*3 if isinstance(scale,(float,int)) else scale
    a.rotation_euler.z=angle
    return a
class Quarry:
    def __init__(s):
        s.v=[];s.f=[];s.m=[];s.slots=[];s.smooth=[]
    def material(s,m):
        if m not in s.slots:s.slots.append(m)
        return s.slots.index(m)
    def append(s,vs,fs,m,smooth=False):
        base=len(s.v)
        s.v.extend(vs)
        s.f.extend([tuple(i+base for i in face) for face in fs])
        if isinstance(m,list):
            s.m.extend([s.material(k) for k in m])
        else:s.m.extend([s.material(m)]*len(fs))
        if isinstance(smooth,list):s.smooth.extend(smooth)
        else:s.smooth.extend([smooth]*len(fs))
    def mesh(s,name,mats):
        me=bpy.data.meshes.new(name)
        me.from_pydata(s.v,[],s.f)
        for m in s.slots:me.materials.append(mats[m])
        me.polygons.foreach_set('material_index',s.m)
        me.polygons.foreach_set('use_smooth',s.smooth)
        me.update()
        return me
    def lathe(s,profile,m='stone',n=64,x=0,y=0,phase=0,flutes=0,amp=0,caps=True):
        # Entries are z, radius and an optional course-specific stone.
        # Duplicate critical edges so normal interpolation stays within the course.
        vs=[];fs=[];mm=[];sm=[]
        a=[phase+T*j/n for j in range(n)]
        def row(p):
            z,r=p[:2]
            return [(x+(r+amp*cos(flutes*u))*cos(u),y+(r+amp*cos(flutes*u))*sin(u),z) for u in a]
        low=row(profile[0])
        if caps:
            vs.extend(low);fs.append(tuple(reversed(range(n))));mm.append(m);sm.append(False)
        for k in range(len(profile)-1):
            p,q=profile[k:k+2]
            d=len(vs)
            high=row(q)
            vs.extend(low);vs.extend(high)
            smooth=abs(p[0]-q[0])>1e-6 and n>16
            for j in range(n):
                u=d+j;v=d+(j+1)%n
                fs.append((u,v,v+n,u+n))
            mm.extend([p[2] if len(p)>2 else m]*n)
            sm.extend([smooth]*n);low=high
        if caps:
            d=len(vs);vs.extend(low);fs.append(tuple(range(d,d+n)));mm.append(m);sm.append(False)
        s.append(vs,fs,mm,sm)
    def ring(s,z,r,h,m='stone',b=.16,n=64):
        b=min(b,h*.38)
        if b>0:s.lathe([(z,r-b),(z+b,r),(z+h-b,r),(z+h,r-b)],m,n)
        else:s.lathe([(z,r),(z+h,r)],m,n)
    def relief(s,path,r,d,m='stone',a=0,origin=(0.,0.),sides=None):
        # Profile in the X / Z plane, carved from a slab from r-d to r.
        path=list(path)
        if sum(x*w-z*u for (x,z),(u,w) in zip(path,path[1:]+path[:1]))<0:path=path[::-1]
        n=len(path);sa=sin(a);ca=cos(a)
        vs=[(origin[0]+x*ca+radius*sa,origin[1]+x*sa-radius*ca,z) for radius in [r,r-d] for x,z in path]
        fs=[tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        s.append(vs,fs,m if not sides else [m,m]+[sides]*n)
    def block(s,x,r,z,w,d,h,m='stone',a=0,origin=(0.,0.),sides=None):
        s.relief([(x-w*.5,z-h*.5),(x+w*.5,z-h*.5),(x+w*.5,z+h*.5),(x-w*.5,z+h*.5)],r+.5*d,d,m,a,origin,sides)
    def sleeve(s,x,z,r,w,h,d,m,a=0,origin=(0.,0.),b=.12):
        b=min(b,min(w,h)*.45)
        s.relief([(x-w/2+b,z),(x+w/2-b,z),(x+w/2,z+b),(x+w/2,z+h-b),(x+w/2-b,z+h),(x-w/2+b,z+h),(x-w/2,z+h-b),(x-w/2,z+b)],r,d,m,a,origin)
    def arch(s,x,z,base,ri,ro,r,d,m='pearl',a=0,n=12,origin=(0.,0.),aspect=1.,ogive=0):
        def arc(rad):
            def pt(q):
                t=q*pi/n
                return (x+rad*cos(t),z+aspect*rad*sin(t)*(1-ogive*abs(cos(t))))
            return [(x+rad,base)]+[pt(i) for i in range(n+1)]+[(x-rad,base)]
        s.relief(arc(ro)+arc(ri)[::-1],r,d,m,a,origin)
    def lance(s,x,z,w,h,r,d,m,a=0,origin=(0.,0.)):
        s.relief([(x-w/2,z),(x,z-h*.5),(x+w/2,z),(x,z+h*.5)],r,d,m,a,origin)
    def strand(s,points,r,width,d,m,a=0,origin=(0.,0.)):
        left=[];right=[]
        for j,(x,z) in enumerate(points):
            x0,z0=points[max(0,j-1)]
            x1,z1=points[min(len(points)-1,j+1)]
            nx,nz=z0-z1,x1-x0
            a1=width*.5/(hypot(nx,nz)+.000001)
            left.append((x+nx*a1,z+nz*a1));right.append((x-nx*a1,z-nz*a1))
        s.relief(left+right[::-1],r,d,m,a,origin)
