import bpy,sys,os,time
from pathlib import Path
sc=bpy.context.scene
root=Path(__file__).resolve().parent.parent
prefs=bpy.context.preferences.addons['cycles'].preferences
def select_device():
 requested=os.environ.get('DAWN_DEVICE','AUTO').upper()
 for api in (['OPTIX','CUDA','HIP','METAL','ONEAPI'] if requested=='AUTO' else [requested]):
  if api=='CPU':break
  try:
   prefs.compute_device_type=api
   devices=prefs.get_devices_for_type(api)
   if not any(d.type==api for d in devices):continue
   for d in devices:d.use=(d.type==api)
   sc.cycles.device='GPU'
   return api
  except (TypeError,RuntimeError,ValueError):
   continue
 sc.cycles.device='CPU'
 return 'CPU'
print('CYCLES DEVICE',select_device(),flush=True)
sc.cycles.samples=int(os.environ.get('SAMPLES',sc.cycles.samples))
sc.render.resolution_percentage=int(os.environ.get('PCT','100'))
args=sys.argv[sys.argv.index('--')+1:]
folder=root/'work'/args[0]
folder.mkdir(exist_ok=True,parents=True)
offset=int(os.environ.get('DAWN_OFFSET','0'))
for a in args[1:]:
 r=a.split('-')
 for f in (range(int(r[0]),1+int(r[1])) if len(r)>1 else [int(a)]):
  dest=folder/('%04d.png'%f)
  if not sc.frame_start<=f-offset<=sc.frame_end:
   raise ValueError('Frame index out of range: '+str(f))
  sc.frame_set(f-offset)
  sc.render.filepath=str(dest)
  t=time.perf_counter()
  bpy.ops.render.render(write_still=True)
  print('FINISHED',f,round(time.perf_counter()-t,3),flush=True)
