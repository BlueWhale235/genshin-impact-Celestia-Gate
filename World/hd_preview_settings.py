"""1080p review only. Keep Cycles lighting, the full scene, AOVs and glare.
The two compositor blur kernels are expressed in absolute pixels in the
native project. Scale only their pixel footprint for the half-size master.
"""
from pathlib import Path
import bpy,os
sc=bpy.context.scene
assert sc.render.engine=='CYCLES'
assert sc.frame_start==1 and sc.frame_end==3600 and sc.render.fps==30
assert (sc.render.resolution_x,sc.render.resolution_y)==(3840,2160)
sc.render.resolution_x=1920
sc.render.resolution_y=1080
sc.render.resolution_percentage=100
sc.render.use_compositing=True
sc.render.use_sequencer=False
sc.render.use_file_extension=True
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=8
os.environ['PCT']='100'
os.environ['DAWN_OFFSET']='0'
g=sc.compositing_node_group
assert g
chain=[o.bl_idname for o in g.nodes]
assert 'CompositorNodeGlare' in chain and chain.count('CompositorNodeBlur')==2
for nd in g.nodes:
    if nd.bl_idname=='CompositorNodeBlur':
        sock=nd.inputs['Size']
        sock.default_value=tuple(float(x)*.5 for x in sock.default_value)
assert any(a.name=='WaterVapour' for a in sc.view_layers[0].aovs)
assert len([o for o in sc.objects if o.type=='LIGHT' and o.data.type=='SUN'])>=1
print('REVIEW ONLY | 1920x1080 | 30 fps | SUN + cloud scattering + Fog Glow | samples',os.environ.get('SAMPLES'),flush=True)
