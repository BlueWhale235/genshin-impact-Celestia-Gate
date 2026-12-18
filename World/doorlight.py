"""Unwrap the sculpted front facets, one UV island per piece of stone.
The layout is independent of animation. Curves, cut edges and backs are unpainted.
When REST_SURVEY=1, record the drafting elevations for the multi-view colour bake."""
from pathlib import Path
import os,json
here=Path(__file__).resolve().parent
material_map=here/'maps'/'PearlHD.png'
layout=here/'maps'/'PearlHD.json'
record=bool(int(os.getenv('REST_SURVEY','0')))
entries={}
atlas=json.loads(layout.read_text(encoding='utf8')) if layout.exists() and material_map.exists() and not record else {}
def uv(name,xy,depth,tag):
    if record:
        entries[name]=dict(p=xy,layer=depth,tag=tag.split('/')[-1].strip())
    chart=atlas.get(name)
    if chart:
        u,v,du,dv=chart
        return [(u+x*du,v-t*dv) for x,t in xy]
    return [(-.1,-.1) for p in xy]
def output():
    if not record:return
    root=here.parent/'work'/'survey'
    root.mkdir(exist_ok=True,parents=True)
    (root/'elevations.json').write_text(json.dumps(entries,ensure_ascii=False,indent=1),encoding='utf8')
def glaze(g,c,role):
    if not atlas:return c
    strength={'white':.83,'reveal':.84,'lintel':.89,'keystone':.78,'liner':.89,'panel':.901,'gold':.87,'base':.891}.get(role,0.)
    if strength==0:return c
    import patina
    tex=g.n('TexImage','逐件上釉  /  Stone albedo')
    tex.image=patina.texture('PearlHD.png');tex.extension='CLIP'
    tex.interpolation='Linear'
    tc=g.n('UVMap');tc.uv_map='Stone'
    g.link(tc.outputs['UV'],tex.inputs[0])
    w=g.times(tex.outputs[1],strength*float(os.getenv('IVORY','1.')))
    w=g.times(w,g.remap(g.split(g.norm)[1],-.71,-.98,True))
    return g.mix(w,c,tex.outputs[0])
