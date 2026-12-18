import bpy, math, sys
from mathutils import Vector

out = 'workspace/output/frames/frame_'
for i, arg in enumerate(sys.argv):
    if arg == '--' and i + 1 < len(sys.argv):
        out = sys.argv[i + 1]

# Reset
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
# Workbench is Blender's real geometry renderer and is dramatically faster on
# CPU-only GitHub runners than software Eevee. Materials, bevels, animation,
# camera cuts and shadows remain real scene output; FFmpeg performs final HD
# delivery and caption/audio finishing.
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = 'WORLD'
scene.display.shading.curvature_ridge_factor = 1.5
scene.display.shading.curvature_valley_factor = 1.0
scene.render.resolution_x = 360
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 900
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = out
scene.world = bpy.data.worlds.new('CutBlox World')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.035, 0.055, 0.09, 1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25

# Color management
scene.view_settings.look = 'AgX - Medium High Contrast'


def mat(name, color, metallic=0.0, rough=0.65, emission=None):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metallic
    if emission:
        bs.inputs['Emission Color'].default_value = (*emission, 1)
        bs.inputs['Emission Strength'].default_value = 4
    return m

teal = mat('Hero teal hoodie', (0.03, 0.45, 0.52))
yellow = mat('Hero skin', (0.95, 0.63, 0.28))
blue = mat('Brother blue hoodie', (0.08, 0.24, 0.7))
black = mat('Monster void', (0.008, 0.01, 0.018), rough=0.95)
white = mat('Monster eyes', (1, 1, 1), emission=(1, 1, 1))
green = mat('Grass', (0.07, 0.28, 0.12))
brown = mat('Fence and gate', (0.22, 0.09, 0.03))
road = mat('Road', (0.09, 0.10, 0.13))
red = mat('Red accent', (0.8, 0.03, 0.02), emission=(0.8, 0.01, 0.01))


def cube(name, loc, scale, material, bevel=0.08):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new('soft block bevel', 'BEVEL'); mod.width = bevel; mod.segments = 2
    o.data.materials.append(material)
    return o


def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); o.data.materials.append(material); return o

# World
cube('Ground', (0, 0, -0.45), (8, 10, 0.4), green, 0.12)
cube('Road', (0, -1.8, -0.02), (8, 2.4, 0.08), road, 0.02)
for x in (-6.5, 6.5):
    cube('Town wall', (x, 2, 1.9), (0.4, 8, 2.3), brown, 0.08)
for x, y in [(-5, 3), (5, 4), (-6, -5), (5, -5)]:
    cube('Tree trunk', (x, y, 1.0), (0.22, 0.22, 1.5), brown, 0.05)
    sphere('Tree canopy', (x, y, 2.8), (1.2, 1.2, 1.3), green)

# Gate across the upper area with a visible gap
cube('Gate post L', (-3.1, 5.2, 1.5), (0.25, 0.3, 1.9), brown)
cube('Gate post R', (3.1, 5.2, 1.5), (0.25, 0.3, 1.9), brown)
cube('Gate panel', (0, 5.2, 2.15), (3.0, 0.22, 1.35), brown)
cube('Gate lower bar', (0, 5.2, 0.4), (3.0, 0.22, 0.18), brown)


def character(prefix, x, y, body_mat, height=1.0):
    parts = {}
    parts['body'] = cube(prefix+' body', (x, y, 1.55*height), (0.58, 0.38, 0.8*height), body_mat, 0.1)
    parts['head'] = cube(prefix+' head', (x, y, 2.72*height), (0.52, 0.44, 0.48*height), yellow, 0.1)
    parts['eyeL'] = cube(prefix+' eyeL', (x-0.18, y-0.43, 2.82*height), (0.07, 0.03, 0.08), black, 0.02)
    parts['eyeR'] = cube(prefix+' eyeR', (x+0.18, y-0.43, 2.82*height), (0.07, 0.03, 0.08), black, 0.02)
    parts['armL'] = cube(prefix+' armL', (x-0.78, y, 1.55*height), (0.18, 0.25, 0.65*height), body_mat)
    parts['armR'] = cube(prefix+' armR', (x+0.78, y, 1.55*height), (0.18, 0.25, 0.65*height), body_mat)
    parts['legL'] = cube(prefix+' legL', (x-0.3, y, 0.45*height), (0.24, 0.3, 0.55*height), black)
    parts['legR'] = cube(prefix+' legR', (x+0.3, y, 0.45*height), (0.24, 0.3, 0.55*height), black)
    return parts

hero = character('Hero', -2.0, -2.0, teal, 1.0)
brother = character('Brother', 1.7, 4.0, blue, 0.72)

# Monsters: silhouette bodies with luminous eyes
monsters = []
for i, x in enumerate([-5.2, -3.8, 3.8, 5.0]):
    m = sphere('Monster %d' % i, (x, -1.4 + 0.3*(i%2), 1.7), (0.85, 0.45, 1.25), black)
    e1 = sphere('Monster eye L %d' % i, (x-0.22, -1.82 + 0.3*(i%2), 2.0), (0.10,0.05,0.12), white)
    e2 = sphere('Monster eye R %d' % i, (x+0.22, -1.82 + 0.3*(i%2), 2.0), (0.10,0.05,0.12), white)
    monsters.append((m,e1,e2))

# Initially hide monsters and animate their arrival
for m, e1, e2 in monsters:
    for o in (m,e1,e2):
        o.hide_render = True; o.keyframe_insert('hide_render', frame=1)
        o.hide_render = False; o.keyframe_insert('hide_render', frame=150)

# Hero color drains after lies
for frame, col in [(1, (0.03,0.45,0.52,1)), (210, (0.03,0.45,0.52,1)), (300, (0.30,0.30,0.32,1)), (420, (0.12,0.12,0.14,1)), (660, (0.03,0.45,0.52,1))]:
    teal.diffuse_color = col; teal.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = col; teal.keyframe_insert('diffuse_color', frame=frame)

# Simple acting and movement
for f, x in [(1,-2.0),(180,-1.2),(360,-0.2),(540,0.8),(720,1.8),(900,1.8)]:
    hero['body'].location.x=x; hero['head'].location.x=x
    for key in ('armL','armR','legL','legR','eyeL','eyeR'):
        hero[key].location.x += x - hero['body'].location.x
    hero['body'].keyframe_insert('location', frame=f); hero['head'].keyframe_insert('location', frame=f)
# Fix all hero child x motion explicitly
for f, x in [(1,-2.0),(180,-1.2),(360,-0.2),(540,0.8),(720,1.8),(900,1.8)]:
    for key, dx in [('armL',-.78),('armR',.78),('legL',-.3),('legR',.3),('eyeL',-.18),('eyeR',.18)]:
        hero[key].location.x = x + dx; hero[key].keyframe_insert('location', frame=f)

# Brother unlock/action: rises and moves toward hero
for f, y, z in [(1,4.0,0),(420,4.0,0),(600,3.2,0),(750,2.2,0),(900,1.6,0)]:
    for key in brother:
        brother[key].location.y += y - brother['body'].location.y
    brother['body'].location.y=y; brother['head'].location.y=y
    brother['body'].keyframe_insert('location', frame=f); brother['head'].keyframe_insert('location', frame=f)

# Camera
bpy.ops.object.camera_add(location=(0,-17,5.0))
cam = bpy.context.object; cam.name='CutBlox Camera'; scene.camera=cam
cam.data.lens=52

def look_at(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
for f, loc, target in [(1,(0,-17,5.2),(-1,-1,1.8)),(90,(0,-13,4.2),(-1,-1,1.8)),(180,(5,-10,4.5),(0,0,1.8)),(300,(-4,-8,3.8),(-1,0,1.8)),(420,(0,-11,5.4),(0,4.5,1.6)),(540,(0,-10,2.6),(0,5,1.2)),(660,(3,-12,4.5),(1,1,1.8)),(780,(-2,-13,5.2),(0,0,1.8)),(900,(0,-16,5.2),(0,0,1.8))]:
    cam.location=loc; look_at(cam,target); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_euler',frame=f)

# Lighting
bpy.ops.object.light_add(type='AREA', location=(0,-6,9)); key=bpy.context.object; key.data.energy=1100; key.data.shape='DISK'; key.data.size=8
look_at(key,(0,0,1))
bpy.ops.object.light_add(type='AREA', location=(5,2,5)); fill=bpy.context.object; fill.data.energy=650; fill.data.size=5; look_at(fill,(0,2,1))
bpy.ops.object.light_add(type='POINT', location=(0,4,3)); rim=bpy.context.object; rim.data.energy=450; rim.data.color=(0.2,0.55,1.0)

# Render performance and motion
scene.render.film_transparent=False
scene.render.image_settings.color_mode='RGB'
scene.render.filepath=out
# Blender 5.3's layered Action API no longer exposes legacy action.fcurves.
# Newly inserted transform keys already use Blender's default BEZIER interpolation.

bpy.ops.wm.save_as_mainfile(filepath='workspace/output/cutblox_scene.blend')
bpy.ops.render.render(animation=True)
print('CUTBLOX_RENDER_OK', out)
