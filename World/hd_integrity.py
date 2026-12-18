"""Inspect the encoded workprint in presentation order, including its soundtrack.
No changes to the blend or movies, and no substitution for the UHD gauge."""
from pathlib import Path
import cv2 as cv,sys,subprocess as sp,json,hashlib,os
import numpy as np
root=Path(__file__).resolve().parents[1]
os.chdir(root)
dest=Path('work/hd72')
cv.setNumThreads(2)
def check(stem,first,last):
    movie=Path('out')/(stem+'.mp4')
    meta=json.loads((dest/(stem+'.json')).read_text('utf8'))
    sha=hashlib.sha256()
    with movie.open('rb') as src:
        for packet in iter(lambda:src.read(1024*1024),b''):sha.update(packet)
    assert sha.hexdigest()==meta['sha256']
    # Check packet timestamps and display order separately. B-frames are expected.
    pts=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','json',str(movie)]))
    stamps=np.sort([float(row['pts_time']) for row in pts['packets']])
    assert len(stamps)==last-first+1
    dt=float(abs(stamps-np.arange(len(stamps))/30.).max())
    assert dt<1.e-5,dt
    cap=cv.VideoCapture(str(movie))
    keyframes={first,last,2,97,315,501,668,842,1053,1226,1400,1580,1714,1715,1716,1916,2091,2264,2460,2718,2899,3043,3108,3161,3239,3318,3357,3361,3373,3384,3397,3398,3399,3404,3409,3415,3420,3426,3431,3434,3442,3463,3506,3543,3574,3575,3577,3579,3580,3581,3582,3583,3584,3585,3586,3587,3590}
    moments=[];previous=None;anchors={};black=[];white=[];ranges=[]
    for f in range(first,last+1):
        ok,a=cap.read()
        assert ok and a.shape==(1080,1920,3),f
        tiny=cv.cvtColor(cv.resize(a,(320,180),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY)
        if f in keyframes:
            ref=cv.imread(str(dest/('%04d.png'%f)))
            err=cv.absdiff(a,ref)
            anchors[f]={'mean_error':round(float(err.mean()),4),'max_channel_mean':round(float(err.mean(axis=(0,1)).max()),4)}
        hi=int(tiny.max());lo=int(tiny.min())
        if hi<18:black.append(f)
        if lo>242:white.append(f)
        m=float(tiny.mean())
        if previous is not None:
            change=cv.absdiff(tiny,previous)
            local=cv.resize(change,(20,12),interpolation=cv.INTER_AREA)
            moments.append([f,round(float(change.mean()),4),int(local.max()),round(m,3)])
        previous=tiny
    assert not cap.grab()
    cap.release()
    audio=sp.check_output(['ffmpeg','-v','error','-nostdin','-i',str(movie),'-map','0:a:0','-ar','48000','-ac','2','-f','f32le','-'])
    a=np.frombuffer(audio,'<f4').reshape((-1,2))
    assert abs(len(a)/48000-(last-first+1)/30.)<.06 and np.isfinite(a).all()
    lvl=(20*np.log10(1e-10+np.sqrt(np.mean(a**2,axis=0)))).tolist()
    assert max(lvl)>-60
    freezes=[]
    for i,d,l,m in moments:
        if d>=.026:continue
        if freezes and freezes[-1][1]+1==i:freezes[-1][1]=i
        else:freezes.append([i-1,i])
    report=dict(start=first,end=last,frames=len(stamps),size=[1920,1080],fps=30,duration=round(len(stamps)/30,3),
                rate_timing_max_error=dt,audio_dbfs=lvl,black=black,white=white,soft_holds=[r for r in freezes if r[1]-r[0]>=4],
                scene_change_peaks=sorted((q for q in moments if q[0]<3574),key=lambda q:-q[1])[:8],
                extremes=sorted(moments,key=lambda q:-q[1])[:8],checks=anchors)
    assert not black and (not white or min(white)>=3582)
    (dest/(stem+'_inspection.json')).write_text(json.dumps(report,indent=1),'utf8')
    np.savetxt(dest/(stem+'_motion.csv'),np.array(moments),delimiter=',',header='frame,delta_Y,max_block_delta,Y',fmt=['%d','%.4f','%d','%.3f'],comments='')
    print(stem,report['frames'],'pts',dt,'db',lvl,'black',len(black),'white',white[:2],white[-2:])
    print('holds',report['soft_holds'][:8],'change',report['scene_change_peaks'][:3],'avg peak codec MAE',max(r['mean_error'] for r in anchors.values()))
if __name__=='__main__':
    if sys.argv[1]=='tail':check('Celestia-72-Gate-8s-1080p',3361,3600)
    elif sys.argv[1]=='full':check('Celestia-72-Preview-120s-1080p',1,3600)
    else:raise ValueError(sys.argv[1])
