"""Resume the 1080p workprint. This command cannot request a UHD image."""
from pathlib import Path
import subprocess as sp,sys,os,json,time,struct,hashlib
root=Path(__file__).resolve().parents[1]
os.chdir(root)
b=root/'work/blender-5.3.1-windows-x64/blender.exe'
scene=root/'Celestiacity72.blend'
dest=root/'work/hd72'
out=root/'out'
out.mkdir(exist_ok=True)
assert scene.is_file() and dest.is_dir()
audio=root/'World/Chimes.wav'
assert audio.is_file()
SAMPLES=8
os.environ.update(DAWN_OFFSET='0',SAMPLES=str(SAMPLES),PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as src:
        for chunk in iter(lambda:src.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
settings=dict(project=scene.name,scene_sha256=sha(scene),audio_sha256=sha(audio),
              setup_sha256=sha(root/'World/hd_preview_settings.py'),
              render_sha256=sha(root/'World/render.py'),samples=SAMPLES,
              render_size=[1920,1080],fps=30,frames=3600,kind='workprint')
source=dest/'settings.json'
if source.exists():assert json.loads(source.read_text('utf8'))==settings
else:source.write_text(json.dumps(settings,indent=2),'utf8')
def valid(frame):
    p=dest/('%04d.png'%frame)
    if not p.is_file() or p.stat().st_size<4000:return False
    with p.open('rb') as s:
        if s.read(8)!=b'\x89PNG\r\n\x1a\n':return False
        s.seek(16)
        if struct.unpack('>II',s.read(8))!=(1920,1080):return False
        s.seek(-8,2)
        return s.read()==b'IEND\xaeB\x60\x82'
def groups(nums):
    seq=[]
    for f in nums:
        if seq and seq[-1][1]+1==f:seq[-1][1]=f
        else:seq.append([f,f])
    return ['%d-%d'%(a,z) if z!=a else str(a) for a,z in seq]
def render(a,z,token):
    frames=range(a,z+1)
    for attempt in range(3):
        miss=[f for f in frames if not valid(f)]
        if not miss:return
        runs=groups(miss)
        print(time.ctime(),'REVIEW',token,len(miss),runs[:6],flush=True)
        with (root/'work'/('hd72_'+token+'.log')).open('ab') as log:
            r=sp.run([str(b),'-b',str(scene),'--python-exit-code','1','-P','World/hd_preview_settings.py','-P','World/render.py','--',dest.name,*runs],stdout=log,stderr=sp.STDOUT)
        if r.returncode:print('BLENDER RETURNED',r.returncode,flush=True)
    assert all(map(valid,frames)),[f for f in frames if not valid(f)][:20]
def verify(p,count):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
    v,a=meta['streams']
    assert (v['width'],v['height'],int(v['nb_frames']))==(1920,1080,count)
    assert v['avg_frame_rate']=='30/1' and v['pix_fmt']=='yuv420p' and v.get('color_space')=='bt709'
    assert abs(float(v['duration'])-count/30)<.01 and abs(float(a['duration'])-count/30)<.04
    assert a['channels']==2 and int(a['sample_rate'])==48000
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(p),'-f','null','-'],check=True)
    return meta
def encode(a,z,stem):
    assert all(valid(i) for i in range(a,z+1))
    path=out/(stem+'.mp4')
    count=z-a+1
    if not path.exists():
        temp=dest/(stem+'.part.mp4')
        print(time.ctime(),'ENCODING',path,flush=True)
        sp.run(['ffmpeg','-nostdin','-v','warning','-y','-framerate','30','-start_number',str(a),
              '-i',str(dest/'%04d.png'),'-ss','%.8f'%((a-1)/30),'-i',str(audio),
              '-map','0:v:0','-map','1:a:0','-t','%.8f'%(count/30),'-vf',
              'scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p',
              '-c:v','libx264','-threads','9','-crf','14','-preset','fast','-g','60',
              '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
              '-c:a','aac','-ar','48000','-b:a','320k','-movflags','+faststart',str(temp)],check=True)
        meta=verify(temp,count)
        temp.replace(path)
    else:
        meta=verify(path,count)
    meta['format']['filename']=str(path)
    meta['sha256']=sha(path)
    (dest/(stem+'.json')).write_text(json.dumps(meta,indent=2,ensure_ascii=False),'utf8')
    print(time.ctime(),'VERIFIED',path,path.stat().st_size,flush=True)
if __name__=='__main__':
    task=sys.argv[1]
    if task=='tail':
        render(3361,3600,'gate_resume')
        encode(3361,3600,'Celestia-72-Gate-8s-1080p')
    elif task=='body':
        render(1,3360,'body')
    elif task=='full':
        render(1,3600,'resume')
        encode(1,3600,'Celestia-72-Preview-120s-1080p')
    else:raise ValueError(task)
