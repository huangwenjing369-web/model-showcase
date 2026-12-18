"""Run in a fresh Blender process via -M --factory-startup --disable-autoexec <copy.blend> -P capture.py -- proof|full."""
import bpy as b, json, sys, traceback, math
from pathlib import Path
from mathutils import Vector, Matrix
from bpy_extras.view3d_utils import location_3d_to_region_2d
w=Path(__file__).resolve().parent
s=b.context.scene
win=b.context.window
area=max((a for a in win.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height)
region=next(r for r in area.regions if r.type=='WINDOW')
sp=area.spaces.active
v=sp.region_3d
v.view_perspective='ORTHO'
sp.overlay.show_overlays=True
sp.overlay.show_relationship_lines=False
sp.overlay.show_extras=False
sp.overlay.show_outline_selected=True
sh=sp.shading
sh.type='SOLID'
initial_flat=sh.light=='FLAT'
sh.background_type='THEME'
sh.show_specular_highlight=False
s.render.image_settings.file_format='PNG'
s.render.image_settings.compression=12
if b.app.background or '--' not in sys.argv or sys.argv[-1] not in {'proof','full'}:raise RuntimeError('Use an isolated process with -- proof or -- full')
proof='proof' in sys.argv
directory=w/('proof' if proof else 'viewport')
directory.mkdir(exist_ok=False)
frames=[1,18,44,73,107,146,190,227,259,291,329,365,390,420,450,481,504] if proof else range(1,505)
def smooth(t):
 t=max(0,min(1,t))
 return t*t*(3-2*t)
def corners(o):return [o.matrix_world@Vector(p) for p in o.bound_box]
def limits(points):
 return tuple(Vector(fn(a) for a in zip(*points)) for fn in (min,max))
def init():
 global parts,center,diam,plan,bounds
 plan=json.loads((w/'plan.json').read_text(encoding='utf-8-sig')) if (w/'plan.json').exists() else {}
 sh.show_backface_culling=plan.get('cull',sh.show_backface_culling)
 dg=b.context.evaluated_depsgraph_get()
 objects=list(b.context.visible_objects)
 candidates=[o for o in objects if o.type in {'MESH','CURVE','SURFACE','FONT'} and not o.hide_render and o.name not in plan.get('exclude',[])]
 if not candidates:raise RuntimeError('No visible geometry in the active view layer')
 parts=[]
 for src in candidates:
  ev=src.evaluated_get(dg)
  me=b.data.meshes.new_from_object(ev,depsgraph=dg)
  if not len(me.vertices):continue
  me.transform(ev.matrix_world)
  obj=b.data.objects.new('Show · '+src.name,me)
  s.collection.objects.link(obj)
  lo,hi=limits(corners(obj));pivot=(lo+hi)*.5
  me.transform(Matrix.Translation(-pivot))
  obj.location=pivot
  parts.append((src.name,obj,pivot,(hi-lo).length))
 for o in objects:o.hide_set(True)
 b.context.view_layer.update()
 lo,hi=limits([p for _,obj,_,_ in parts for p in corners(obj)])
 center=(lo+hi)*.5
 diam=max(.0001,(hi-lo).length)
 sp.clip_start=diam*.0001
 sp.clip_end=diam*100
 parts.sort(key=lambda row:-row[3])
 table={}
 for i,(name,obj,pivot,size) in enumerate(parts):
  t=i/max(1,len(parts)-1)
  table[name]=[1+int(300*t**1.5),163+int(216*t)]
 for name,pair in plan.get('timing',{}).items():
  if name not in table or not 1<=pair[0]<=pair[1]<=414:raise ValueError('Invalid part timing '+name)
  table[name]=pair
 (w/'schedule.json').write_text(json.dumps(table,ensure_ascii=False,indent=2),encoding='utf8')
 bounds=(win.width,win.height,region.x,region.y,region.width,region.height)
 for name,obj,pivot,size in parts:
  obj['birth'],obj['paint']=table[name]
  obj.color=(.64,.63,.67,1)
  if not obj.material_slots:obj.data.materials.append(b.data.materials.new('Clay'))
  for slot in obj.material_slots:
   if slot.material and slot.material.use_nodes:
    tex=next((n for n in slot.material.node_tree.nodes if n.type=='TEX_IMAGE' and n.image),None)
    if tex:slot.material.node_tree.nodes.active=tex
  obj['rest']=list(pivot)
 s.frame_start=1;s.frame_end=504
def prep(f):
 if bounds!=(win.width,win.height,region.x,region.y,region.width,region.height):raise RuntimeError('Viewport resized during capture')
 s.frame_set(f)
 sp.overlay.show_floor=sp.overlay.show_axis_x=sp.overlay.show_axis_y=f<421
 sp.overlay.show_cursor=f<100
 sh.light='STUDIO' if f<161 or not plan.get('flat',initial_flat) else 'FLAT'
 sh.color_type='OBJECT' if f<161 else plan.get('color','TEXTURE')
 ranked=[]
 for i,(name,o,pivot,size) in enumerate(parts):
  birth,paint=o['birth'],o['paint']
  o.hide_set(f<birth)
  if f<birth:continue
  u=smooth((f-birth)/22)
  o.scale=(.09+.91*u,)*3
  o.location=pivot+(1-u)*((pivot-center)*.3+Vector((0,0,diam*.08)))
  if f<paint:
   if 'grey' not in o:
    original=[slot.material for slot in o.material_slots]
    materials[o]=original
    for slot in o.material_slots:slot.material=clay
    o['grey']=True
  elif o in materials:
   for slot,mat in zip(o.material_slots,materials.pop(o)):slot.material=mat
  age=min(abs(f-birth),abs(f-paint))
  o.show_wire=age<9 and len(o.data.polygons)<18000
  o.select_set(age<9)
  if age<9:b.context.view_layer.objects.active=o
  ranked.append((age,i,name,o))
 b.context.view_layer.update()
 a=math.radians(plan.get('front',0)+23*math.sin(f/61)*(1-smooth((f-380)/40))+360*smooth((f-420)/77))
 e=math.radians(plan.get('elevation',8))
 v.view_rotation=Vector((-math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),-math.sin(e))).to_track_quat('-Z','Y')
 v.view_location=center
 v.view_distance=diam*region.width/region.height*plan.get('distance',.78)
 v.update()
 def project(pt):
  p=location_3d_to_region_2d(region,v,pt)
  return p.x+region.x,win.height-region.y-p.y
 pos={'width':win.width,'height':win.height,'bounds':[region.x,win.height-region.y-region.height,region.width,region.height],'focus':[]}
 for age,i,name,o in sorted(ranked)[:8]:
  xs,ys=zip(*(project(p) for p in corners(o)))
  pos['focus'].append([min(xs),min(ys),max(xs),max(ys)])
 (directory/('%04d.json'%f)).write_text(json.dumps(pos),encoding='utf8')
 for ar in win.screen.areas:ar.tag_redraw()
materials={}
clay=b.data.materials.new('Process clay')
clay.diffuse_color=(.65,.63,.69,1)
index=0;capture=False
def loop():
 global index,capture
 try:
  if index>=len(frames):
   b.ops.wm.quit_blender();return
  if index==0 and not capture:init()
  f=frames[index]
  if not capture:
   prep(f);capture=True;return .12 if index==0 else .045
  b.ops.screen.screenshot(filepath=str(directory/('%04d.png'%f)))
  capture=False;index+=1;return .01
 except Exception:
  (w/'viewport-error.log').write_text(traceback.format_exc(),encoding='utf8')
  b.ops.wm.quit_blender();return
b.app.timers.register(loop,first_interval=1.2)

