"""Build the self-contained 120-second 3D sequence in Blender."""
import bpy,sys,os,time,math,json
from pathlib import Path
project=Path(__file__).resolve().parent
root=project.parent
sys.path.insert(0,str(project))
os.chdir(root)
import dolly,enamel,masonry,belfries,causeway,spires
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name='云上之门   |   Celestia'
sc.render.engine='CYCLES'
sc.cycles.samples=16
sc.cycles.max_bounces=0
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False
sc.cycles.filter_width=1.37
sc.render.use_persistent_data=True
sc.render.resolution_x=3840
sc.render.resolution_y=2160
sc.render.resolution_percentage=100
sc.render.fps=30
sc.render.fps_base=1
sc.render.use_motion_blur=False
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode='RGB'
sc.render.image_settings.compression=8
sc.render.filepath='//work/production/'
sc.frame_start=1;sc.frame_end=3600
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.world=bpy.data.worlds.new('天空底色')
sc.world.color=(0.,0.,0.)
for node in sc.world.node_tree.nodes:
    if node.type=='BACKGROUND':
        node.inputs['Color'].default_value=(0.,0.,0.,1.)
        node.inputs['Strength'].default_value=0.
def collection(name):
    c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
def optional(name,func):
    if (project/(name+'.py')).exists():
        print('Building',name,flush=True)
        func(__import__(name))
import ribbon
path=ribbon.course()
rig=collection('00  /  镜头和太阳  •  Pilot')
cam=dolly.build(sc,rig,path)
sun=enamel.sun(rig)
atm=collection('01  /  天穹和云海  •  Skydome')
dome=enamel.vault(atm,cam)
optional('nimbus',lambda mod:mod.build(atm,cam))
mats=enamel.palette()
road=enamel.palette(True)
belfries.build(collection('02  /  天阙  •  Towers'),mats)
spires.build(collection('03  /  翼柱和断柱  •  Spires'),mats)
import patina
patina.set_islands(sc)
optional('arcade',lambda mod:mod.build(collection('04  /  连桥和高架廊  •  Galleries'),mats))
import skyline
skyline.build(collection('10  /  远城  •  Horizon'))
ribbon.register(sc,cam)
causeway.build(collection('05  /  升降石路  •  Causeway'),road,path,dolly.END,-8.27)
optional('portal',lambda mod:mod.build(sc,collection,mats))
optional('optics',lambda mod:mod.build(sc))
for o in sc.objects:
    if o.type=='MESH':
        o.visible_diffuse=False
        o.visible_glossy=False
track=sc.sequence_editor_create().strips.new_sound('天光  /  参考片同步原声',str(project/'Chimes.wav'),1,1)
sc.render.use_sequencer=False
sc.frame_set(3559)
for s in bpy.data.screens:
    for a in s.areas:
        if a.type=='VIEW_3D':
            v=a.spaces.active;v.clip_start=.11;v.clip_end=60000
            v.region_3d.view_distance=180
            v.region_3d.view_perspective='CAMERA'
            v.overlay.show_overlays=False
            v.shading.color_type='MATERIAL'
            v.shading.show_cavity=True
            v.shading.cavity_type='BOTH'
            v.shading.show_shadows=True
bpy.context.preferences.filepaths.save_version=0
if os.environ.get('PACK')=='1':bpy.ops.file.pack_all()
for f in list(bpy.data.sounds)+[im for im in bpy.data.images if im.source=='FILE' and im.filepath]:
    if f.filepath and os.path.isabs(f.filepath):f.filepath='//'+os.path.relpath(f.filepath,root).replace(chr(92),'/')
print('BUILT',len(sc.objects),'objects',len(bpy.data.meshes),'meshes',sum(len(m.vertices) for m in bpy.data.meshes),'unique vertices,',sum(len(m.polygons) for m in bpy.data.meshes),'unique faces',len(bpy.data.materials),'materials')
bpy.ops.wm.save_as_mainfile(filepath=str(root/os.getenv('PROJECT','Celestia.blend')),relative_remap=False,compress=True)
