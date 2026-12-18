import bpy as b, os, sys, math,time,json,traceback
from pathlib import Path
if b.app.background or '--' not in sys.argv or sys.argv[-1] not in {'proof','full'}:raise RuntimeError('Only launch a disposable Blender process')
from mathutils import Vector
from bpy_extras.view3d_utils import location_3d_to_region_2d
w=Path(__file__).parent;D=b.data;s=b.context.scene;win=b.context.window;cam=s.camera
area=next(a for a in win.screen.areas if a.type=='VIEW_3D');sp=area.spaces.active;v=sp.region_3d;region=next(r for r in area.regions if r.type=='WINDOW')
sp.overlay.show_relationship_lines=False;sp.overlay.show_overlays=True;sp.overlay.show_text=True;sp.overlay.show_extras=False;sp.overlay.show_cursor=True;sp.overlay.show_floor=True;sp.overlay.show_outline_selected=True
sp.overlay.show_axis_x=True;sp.overlay.show_axis_y=True;sp.overlay.show_axis_z=True;sp.show_gizmo=True
sp.shading.type='SOLID';sh=sp.shading;sh.background_type='THEME';sh.light='STUDIO';sh.show_specular_highlight=False;sh.show_backface_culling=True;sh.color_type='TEXTURE'
sp.clip_start=.01;v.view_perspective='ORTHO'
s.unit_settings.scale_length=1;s.render.image_settings.file_format='PNG';s.render.image_settings.compression=12
objs=[o for o in s.objects if o.type in ['MESH','CURVE']]
grey=D.materials.new('Clay');grey.diffuse_color=(.66,.655,.69,1)
black=D.materials.new('Ink');black.diffuse_color=(.012,.01,.012,1)
initial={o:o.data.materials[0] for o in objs}
frames=[1,12,25,40,67,82,115,148,180,215,255,279,326,353,380,408,448,504] if 'proof' in sys.argv else list(range(1,505))
directory=w/('proof' if 'proof' in sys.argv else 'viewport')
directory.mkdir(exist_ok=False)
face=next(o for o in objs if o.name.startswith('杏桃'))
face.shape_key_add(name='Round');cube=face.shape_key_add(name='Cube')
for p in cube.data:
 d=p.co.copy();d.z-=.10;d.y+=.05
 if d.length>.1:p.co=.8*d/max(abs(x) for x in d)
for fr,amount in [(1,1),(9,1),(27,0)]:cube.value=amount;cube.keyframe_insert(data_path='value',frame=fr)
def prep(f):
 s.frame_set(f)
 if f==1:
  for ar in win.screen.areas:
   if ar.type=="DOPESHEET_EDITOR":
    with b.context.temp_override(window=win,area=ar,region=next(r for r in ar.regions if r.type=="WINDOW")):
     try:b.ops.action.view_all()
     except:pass
 if f<23:
  fac=face.parent;fac.scale=(max(fac.scale.x,.43),)*3
 sh.light='STUDIO' if f<175 else 'FLAT'
 sp.overlay.show_cursor=f<82
 sp.overlay.show_floor=f<423
 sp.overlay.show_axis_x=sp.overlay.show_axis_y=sp.overlay.show_axis_z=f<423
 for o in objs:
  name=o.name;mat=initial[o];m=mat.name
  o.hide_set(o.hide_render or (o.type=='CURVE' and f<86) or ('下颌' in name and f<195))
  if o.hide_get():continue
  start=next((j for k,j in [('杏桃',187),('杏仁',173),('短铅',149),('横织',215),('竖织',219),('棉布',261),('橘子',285),('肉桂',280)] if k in m),130)
  o.data.materials[0]=mat if f>=start else grey
  if o.type=='MESH':
   o.show_wire=(o==face and f<26 or (32<=f<49 and '印花' in name) or (62<=f<81 and '拖鞋' in name) or (93<=f<108 and '发顶' in name) or (112<=f<139 and '发尾' in name) or (200<=f<215 and '外套' in name) or (249<=f<261 and '印花' in name) or (344<=f<359 and '耳罩' in name))
   for md in o.modifiers:
    if md.type=='SOLIDIFY':md.show_viewport=f>=90
  selected=any(lo<=f<=hi and part in name for lo,hi,part in [(1,27,'杏桃'),(28,42,'外套'),(43,55,'印花'),(56,68,'蓬袖'),(69,82,'拖鞋'),(91,109,'发顶'),(112,136,'发尾 /'),(142,153,'发顶'),(175,188,'杏桃'),(201,217,'外套'),(231,248,'拉链带'),(249,264,'印花'),(276,288,'拖鞋'),(333,348,'头梁'),(349,363,'耳罩外壳'),(368,382,'大雏菊'),(389,407,'耳机线')])
  o.select_set(selected)
  if selected:b.context.view_layer.objects.active=o
 b.context.view_layer.update()
 v.view_rotation=cam.matrix_world.to_quaternion();v.view_location=cam.parent.location
 v.view_distance=cam.data.ortho_scale*region.width/region.height*.735
 v.update()
 def project(pt):
  q=location_3d_to_region_2d(region,v,Vector(pt));return (round(q.x+region.x,2),round(win.height-region.y-q.y,2))
 positions={'width':win.width,'height':win.height,'bounds':[region.x,win.height-region.y-region.height,region.width,region.height],'origin':project((0,0,0)),'top':project((0,0,5.86))}
 for o in objs:
  if not o.hide_get() and o.type=='MESH':
   ps=[project(o.matrix_world@Vector(p)) for p in o.bound_box];xs,ys=zip(*ps)
   positions[o.name]=[min(xs),min(ys),max(xs),max(ys)]
 (directory/('%04d.json'%f)).write_text(json.dumps(positions,ensure_ascii=False),encoding='utf8')
 for ar in win.screen.areas:ar.tag_redraw()
index=0;capture=False
def loop():
 global index,capture
 try:
  if index>=len(frames):
   b.ops.wm.quit_blender();return
  f=frames[index]
  if not capture:
   prep(f);capture=True;return .084 if index==0 else .034
  b.ops.screen.screenshot(filepath=str(directory/('%04d.png'%f)))
  index+=1;capture=False
  return .006
 except Exception:
  (w/'viewport-error.log').write_text(traceback.format_exc());b.ops.wm.quit_blender();return
b.app.timers.register(loop,first_interval=1.1)


