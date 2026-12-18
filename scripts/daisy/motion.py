import bpy as b, os, math,sys
from pathlib import Path
from mathutils import Vector
D=b.data;s=b.context.scene;w=Path(__file__).parent
os.chdir(w)
if not b.app.background or (w/'Daisy_Process.blend').exists():raise RuntimeError('Use a new isolated job')
s.name="Daisy  |  制作过程"
s.render.engine='CYCLES';s.render.fps=24;s.frame_start=1;s.frame_end=504;s.cycles.samples=6;s.cycles.use_denoising=False
s.render.resolution_x=800;s.render.resolution_y=800;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=12;s.render.use_persistent_data=True
s.render.filepath='//frames/'
root=next(o for o in s.objects if o.name.startswith('Daisy  |'))
def key(o,n,f,v):
 setattr(o,n,v);o.keyframe_insert(data_path=n,frame=f)
def bind(group,obs,center,start,dt,offset=(0,0,.8),twist=0,shrink=.06):
 if not obs:return
 p=D.objects.new(group,None);root.users_collection[0].objects.link(p);p.empty_display_size=.08;p.parent=root;p.location=center
 for o in obs:
  o.parent=p;o.location-=Vector(center)
 for f,k,q in [(start,shrink,1),(start+dt*.8,1.027,-.04),(start+dt,1,0)]:
  key(p,'scale',f,(k,k,k));key(p,'location',f,Vector(center)+q*Vector(offset));key(p,'rotation_euler',f,(0,0,twist*q))
 for o in obs:
  key(o,'hide_render',start-1,True);key(o,'hide_render',start,False)
def objects(i):return list(next(c for c in D.collections if c.name.startswith('%02d '%i)).objects)
face=objects(1);pants=objects(2);coat=objects(4);hair=objects(5);phones=objects(6)
bind('01 · 头部',[o for o in face if '手' not in o.name and '指' not in o.name and '领口' not in o.name],(0,0,4.8),1,26,(0,0,.6),.33)
bind('02 · 上衣',[o for o in coat if not any(t in o.name for t in ['袖','肩线','背缝','拉','滑块','细齿'])]+[o for o in face if '领口' in o.name],(0,0,2.97),14,23,(0,0,-.8),-.45)
for side in [-1,1]:
 for label,items,cen,st,off in [
 ('裤腿',[o for o in pants if '兔子' in o.name],(.4*side,0,1.44),30,(.48*side,0,-.7)),
 ('袖口',[o for o in coat if '袖' in o.name]+[o for o in face if '手' in o.name or '指' in o.name],(.7*side,0,2.82),41,(.84*side,0,.18)),
 ('鞋袜',objects(3),(.48*side,-.2,.24),55,(side*.52,-.25,-.36))]:
  bind(label,[o for o in items if o.parent==root and o.location.x*side>0],cen,st+side*3,22,off,side*.35)
bind('裤腰',[o for o in pants if '兔子' not in o.name],(0,0,2),25,18,(0,0,-.42))
bind('衣缝',[o for o in coat if '肩线' in o.name or '背缝' in o.name],(0,0,2.85),75,12,(0,0,0))
bind('拉锁',[o for o in coat if any(t in o.name for t in ['拉','滑块','细齿'])],(0,-.56,2.92),232,20,(0,-.5,0))
bind('发顶',[o for o in hair if '发顶' in o.name or '刘海' in o.name],(0,0,5.09),90,23,(0,0,.85),-.25)
for i in range(21):
 bind('发束%02d'%i,[o for o in hair if o.name in ('发尾 / %02d'%(i+1),'墨线 / %02d'%i,'发尾 · 铅笔留白 %02d'%i)],(0,0,4.99),102+abs(i-10)*2,20,(0,0,.44),0,.8)
bind('发丝',[o for o in hair if o.parent==root],(0,0,5.1),145,13,(0,0,.15),0,.92)
bind('头梁',[o for o in phones if '头梁' in o.name or '发箍' in o.name],(0,0,5.3),333,19,(0,0,.87),.2,.84)
for side in [-1,1]:
 for flower in [False,True]:
  bind('雏菊' if flower else '耳罩',[o for o in phones if o.location.x*side>0 and ('花' in o.name or '菊' in o.name)==flower and o.parent==root],(side,-.12,4.52), (364 if flower else 344)+side*3,21,(side*.68,-.23,.08),side*.25,.55 if not flower else .86)
bind('耳罩描线',[o for o in phones if o.parent==root],(0,0,4.53),367,9,(0,0,0),0,.96)
for i,o in enumerate(objects(7)):
 key(o.data,'bevel_factor_end',385+i*4,0);key(o.data,'bevel_factor_end',408+i*4,1)
for m in D.materials:
 if '墨边' in m.name or '标注' in m.name:continue
 nodes=m.node_tree.nodes;links=m.node_tree.links;em=next(n for n in nodes if n.type=='EMISSION')
 src=em.inputs[0];mix=nodes.new('ShaderNodeMixRGB');mix.location=(-90,420);mix.label='白模 → 手绘'
 mix.inputs[1].default_value=(.74,.72,.79,1)
 if src.is_linked:links.new(src.links[0].from_socket,mix.inputs[2])
 else:mix.inputs[2].default_value=src.default_value[:]
 links.new(mix.outputs[0],src)
 f=next((j for k,j in [('杏桃',183),('杏仁',173),('短铅',148),('横织',209),('竖织',214),('棉布',258),('橘子',282),('肉桂',280)] if k in m.name),135)
 key(mix.inputs[0],'default_value',f,0.);key(mix.inputs[0],'default_value',f+16,1.)
for o in s.objects:
 for mod in o.modifiers:
  if mod.type=='SOLIDIFY':
   val=mod.thickness
   key(mod,'thickness',81,val*.12);key(mod,'thickness',110,val)
cam=s.camera
MOVES=[(1,-23,6,4.26,5.7),(34,-10,3,3.35,6.38),(76,21,6,2.95,7.06),(95,27,6,3.06,7.3),(145,-16,4,3.2,7.08),(168,-6,3,3.44,6.5),(185,0,1,4.55,3.77),(205,7,1,4.6,3.72),(231,21,3,3.26,3.66),(256,15,4,2.34,3.84),(285,-18,5,1.38,3.52),(298,-22,6,1.4,3.64),(330,-12,3,3.04,7.05),(353,6,3,4.16,5.4),(383,48,5,4.39,4.35),(407,32,6,3.37,6.45),(423,23,4,2.95,7),(463,-159,6,2.95,7.12),(498,-360,2,2.95,6.99),(504,-360,2,2.95,6.99)]
rig=D.objects.new('镜头 · 环绕',None);s.collection.objects.link(rig);cam.parent=rig;cam.location=(0,-22,0);cam.rotation_euler=(math.pi/2,0,0)
for f,ang,el,target,scale in MOVES:
 key(rig,'rotation_euler',f,(-math.radians(el),0,math.radians(ang)));key(rig,'location',f,(0,0,target));key(cam.data,'ortho_scale',f,scale)
for f,name in [(1,'比例与白模'),(90,'分层发束'),(169,'蜡笔上色'),(233,'织物纹理'),(333,'头戴耳机'),(423,'成品环绕')]:s.timeline_markers.new(name,frame=f)
s.frame_set(504)
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(w/'Daisy_Process.blend'),compress=True)
for f in [79,165,210,261,377,504]:
 s.frame_set(f);s.render.filepath=str(w/f'test{f}.png');b.ops.render.render(write_still=True)



