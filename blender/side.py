import sys; sys.argv=['x','none','1']; 
import bake, bpy, math
from bake import *
n=sys.stdin.readline().split()
def side(name,loc,rot,fn,ang=50):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=setup(24); k,ob,ro,mats=build(name)
    for m in mats:
        mm=mk_mat(m,None,bake=False); ob.data.materials.append(mm); ro.data.materials.append(mm)
    tr=track(k,name,bpy.data.images.new('q',4,4)); lights(k)
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); co.location=loc; co.rotation_euler=[math.radians(q) for q in rot]; cam.angle=math.radians(ang); s.camera=co
    s.render.resolution_x=700; s.render.resolution_y=500; s.cycles.use_denoising=True; s.render.filepath=fn; bpy.ops.render.render(write_still=True)
side(n[0],[float(q) for q in n[1:4]],[float(q) for q in n[4:7]],f'{OUT}/side_{n[0]}.png',float(n[7]))
