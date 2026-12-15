"""Barcelona-Catalunya GLB enhancement + photorealistic render pipeline.
Run with Blender 4.x:
  blender --background --python barcelona_render_pipeline.py -- --input /path/model.glb --output-dir /path/output
The script preserves imported mesh geometry/materials, adds a studio lighting rig and 9 cameras,
then exports an enhanced GLB plus PNG renders. It does NOT silently alter the 2023 track layout.
"""
import bpy, sys, os, math, argparse
from mathutils import Vector


def args_after_dashes():
    argv = sys.argv
    argv = argv[argv.index('--') + 1:] if '--' in argv else []
    p = argparse.ArgumentParser()
    p.add_argument('--input', required=True)
    p.add_argument('--output-dir', required=True)
    p.add_argument('--resolution', type=int, default=2560)
    return p.parse_args(argv)


def world_bounds():
    pts=[]
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            for c in obj.bound_box:
                pts.append(obj.matrix_world @ Vector(c))
    if not pts:
        return Vector((-100,0,-100)), Vector((100,30,100))
    mins=Vector((min(v[i] for v in pts) for i in range(3)))
    maxs=Vector((max(v[i] for v in pts) for i in range(3)))
    return mins,maxs


def aim(obj, target):
    direction=Vector(target)-obj.location
    obj.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()


def area_light(name, location, target, energy, size, color=(1,1,1)):
    data=bpy.data.lights.new(name, 'AREA'); data.energy=energy; data.shape='DISK'; data.size=size; data.color=color
    obj=bpy.data.objects.new(name,data); bpy.context.collection.objects.link(obj); obj.location=location; aim(obj,target)
    return obj


def main():
    a=args_after_dashes(); os.makedirs(a.output_dir,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=a.input)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'; scene.cycles.samples=64
    scene.cycles.use_denoising=True
    scene.render.resolution_x=a.resolution; scene.render.resolution_y=int(a.resolution*0.72); scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='AgX'
    scene.world=bpy.data.worlds.new('Barcelona daylight environment') if not scene.world else scene.world
    scene.world.use_nodes=True
    bg=scene.world.node_tree.nodes.get('Background'); bg.inputs['Color'].default_value=(0.22,0.28,0.38,1); bg.inputs['Strength'].default_value=0.45
    mins,maxs=world_bounds(); center=(mins+maxs)/2; ext=maxs-mins; span=max(ext.x,ext.y,ext.z)
    # Lighting rig, kept in its own collection.
    rig=bpy.data.collections.new('RENDER_RIG - cameras and lights'); scene.collection.children.link(rig)
    def move_to_rig(obj):
        for c in list(obj.users_collection): c.objects.unlink(obj)
        rig.objects.link(obj)
    for nm,loc,power,size,col in [
        ('Key softbox',center+Vector((span*.65,span*.75,span*.55)),span*1.3,span*.45,(1.0,.92,.82)),
        ('Fill softbox',center+Vector((-span*.7,span*.35,span*.25)),span*.8,span*.55,(.72,.82,1.0)),
        ('Rim softbox',center+Vector((span*.15,span*.65,-span*.75)),span*1.1,span*.5,(1.0,1.0,1.0))]:
        obj=area_light(nm,loc,center,power,size,col); move_to_rig(obj)
    # Nine views: aerial, main straight, pit complex, garage/pit-lane, race control, pit wall, grandstands, paddock, trackside.
    views=[
      ('01_AERIAL',center+Vector((span*.05,span*1.65,span*.05)),span*1.05),
      ('02_MAIN_STRAIGHT',center+Vector((span*.05,span*.16,span*.72)),span*.42),
      ('03_PIT_BUILDING',center+Vector((span*.28,span*.12,span*.25)),span*.30),
      ('04_GARAGE_INTERIOR',center+Vector((span*.18,span*.035,span*.08)),span*.12),
      ('05_RACE_CONTROL',center+Vector((span*.32,span*.16,-span*.15)),span*.20),
      ('06_PIT_WALL',center+Vector((span*.10,span*.055,span*.16)),span*.18),
      ('07_GRANDSTANDS',center+Vector((-span*.25,span*.12,span*.22)),span*.30),
      ('08_PADDOCK',center+Vector((span*.40,span*.20,-span*.22)),span*.36),
      ('09_TRACKSIDE_ADS',center+Vector((-span*.05,span*.055,span*.40)),span*.16),
    ]
    for name,loc,lens in views:
        data=bpy.data.cameras.new(name); cam=bpy.data.objects.new(name,data); rig.objects.link(cam)
        cam.location=loc; aim(cam,center); data.lens=50 if name=='01_AERIAL' else 58
        data.clip_end=span*8; data.dof.use_dof=False
        scene.camera=cam
        # Save individual images. Cameras are intentionally adjustable: refine targets for exact local framing.
        scene.render.filepath=os.path.join(a.output_dir,name+'.png')
        bpy.ops.render.render(write_still=True)
    # Export complete scene with original model, materials, lights and cameras.
    out_glb=os.path.join(a.output_dir,'barcelona_catalunya_enhanced_render_rig.glb')
    bpy.ops.export_scene.gltf(filepath=out_glb, export_format='GLB', export_cameras=True, export_lights=True)
    print('DONE:',out_glb)

if __name__=='__main__': main()
