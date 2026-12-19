import bpy, math, sys
from mathutils import Vector

OUT = 'workspace/output/frames/frame_'
for i, arg in enumerate(sys.argv):
    if arg == '--' and i + 1 < len(sys.argv):
        OUT = sys.argv[i + 1]

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
scene.display.shading.light = 'STUDIO'
scene.display.shading.color_type = 'MATERIAL'
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.display.shading.cavity_type = 'WORLD'
scene.display.shading.curvature_ridge_factor = 1.8
scene.display.shading.curvature_valley_factor = 1.2
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.fps = 60
scene.frame_start = 1
scene.frame_end = 1800
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = OUT
scene.world = bpy.data.worlds.new('CutBlox Cinematic World')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.018, 0.025, 0.045, 1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.35
scene.view_settings.look = 'AgX - Medium High Contrast'

# Materials are intentionally graphic but textured by bevels, cavity and real geometry.
def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Roughness'].default_value = 0.72
    return m

teal = mat('Hero hoodie color', (0.02, 0.48, 0.62))
teal_dim = mat('Hero hoodie drained', (0.16, 0.18, 0.22))
yellow = mat('Skin', (0.95, 0.64, 0.28))
blue = mat('Brother bright hoodie', (0.06, 0.30, 0.92))
black = mat('Monster shadow', (0.003, 0.005, 0.012))
white = mat('Monster eye glow', (1.0, 0.88, 0.18))
green = mat('Grass', (0.035, 0.23, 0.10))
road = mat('Road', (0.045, 0.055, 0.085))
brick = mat('House brick', (0.38, 0.12, 0.08))
wood = mat('Fence wood', (0.26, 0.10, 0.035))
iron = mat('Gate iron', (0.07, 0.09, 0.13))
metal = mat('Latch metal', (0.58, 0.62, 0.68))
red = mat('Danger red', (0.78, 0.025, 0.018))
leaf = mat('Leaf', (0.02, 0.18, 0.06))


def cube(name, loc, scale, material, bevel=0.06):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new('rounded block edge', 'BEVEL'); mod.width = bevel; mod.segments = 2
    o.data.materials.append(material)
    return o


def sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    return o


def key(o, prop, frame):
    o.keyframe_insert(prop, frame=frame)


def loc_key(o, frame, xyz):
    o.location = xyz; key(o, 'location', frame)


def rot_key(o, frame, xyz):
    o.rotation_euler = xyz; key(o, 'rotation_euler', frame)

# ------------------------- detailed town set -------------------------
ground = cube('Town ground', (0, 1, -0.65), (15, 24, 0.55), green, 0.12)
road_obj = cube('Curved-looking road base', (0, -1, -0.02), (14, 7.0, 0.08), road, 0.02)
sidewalk_l = cube('Left sidewalk', (-7.4, -1.0, 0.10), (1.0, 7.0, 0.12), metal, 0.03)
sidewalk_r = cube('Right sidewalk', (7.4, -1.0, 0.10), (1.0, 7.0, 0.12), metal, 0.03)
# A house facade and windows make the opening feel like a real town rather than a wall.
house = cube('Suburban house', (0, 8.5, 3.2), (8.0, 1.25, 3.8), brick, 0.12)
roof = cube('House roof', (0, 8.0, 7.0), (8.5, 1.8, 0.35), wood, 0.08)
for x in (-5.3, -1.8, 2.0, 5.3):
    cube('Window frame', (x, 7.1, 4.0), (1.15, 0.10, 1.05), metal, 0.03)
    cube('Window glow', (x, 6.96, 4.0), (0.85, 0.03, 0.75), yellow, 0.02)
# trees and foreground leaves for wipe-like occlusion/depth
for x, y, s in [(-10, 5, 1.8), (10, 3, 1.5), (-11, -7, 1.4), (11, -5, 1.6), (-6, 13, 1.7), (7, 14, 1.5)]:
    cube('Tree trunk', (x, y, 2.0), (0.35, 0.35, 2.2), wood, 0.06)
    sphere('Tree canopy', (x, y, 5.0), (s, s, s * 1.15), leaf)

# Garden gate is an actual barred gate with a visible gap and latch.
gate_y = 4.0
for x in (-4.6, 4.6):
    cube('Gate post', (x, gate_y, 2.4), (0.32, 0.38, 2.6), wood, 0.08)
gate_parts = []
for x in (-3.7, -2.45, -1.2, 1.2, 2.45, 3.7):
    gate_parts.append(cube('Iron gate bar', (x, gate_y, 2.25), (0.10, 0.12, 2.1), iron, 0.03))
gate_top = cube('Gate top rail', (0, gate_y, 4.1), (4.2, 0.15, 0.14), iron, 0.03)
gate_low = cube('Gate bottom rail', (0, gate_y, 0.55), (4.2, 0.18, 0.15), iron, 0.03)
latch = cube('Gate latch', (4.35, gate_y - 0.28, 2.45), (0.32, 0.10, 0.12), metal, 0.02)
latch_handle = cube('Latch handle', (4.63, gate_y - 0.28, 2.18), (0.07, 0.07, 0.38), metal, 0.02)
# gate opens during the climax by swinging around a visible side rail
for o in gate_parts + [gate_top, gate_low]:
    o.rotation_mode = 'XYZ'
    rot_key(o, 1, (0, 0, 0)); rot_key(o, 1560, (0, 0, 0)); rot_key(o, 1660, (0, -0.55, 0))
rot_key(latch, 1, (0, 0, 0)); rot_key(latch, 1530, (0, 0, 0)); rot_key(latch, 1570, (0, 0, -0.9))
rot_key(latch_handle, 1, (0, 0, 0)); rot_key(latch_handle, 1530, (0, 0, 0)); rot_key(latch_handle, 1570, (0, 0, -0.9))

# ------------------------- characters -------------------------
def character(prefix, x, y, body_mat, h=1.0):
    p = {}
    p['body'] = cube(prefix+' torso', (x, y, 1.55*h), (0.68, 0.44, 0.82*h), body_mat, 0.12)
    p['head'] = cube(prefix+' head', (x, y, 2.75*h), (0.58, 0.50, 0.52*h), yellow, 0.12)
    p['eyeL'] = cube(prefix+' eye left', (x-0.22, y-0.49, 2.84*h), (0.085, 0.03, 0.10), black, 0.025)
    p['eyeR'] = cube(prefix+' eye right', (x+0.22, y-0.49, 2.84*h), (0.085, 0.03, 0.10), black, 0.025)
    p['mouth'] = cube(prefix+' expressive mouth', (x, y-0.505, 2.55*h), (0.18, 0.025, 0.045), black, 0.015)
    p['armL'] = cube(prefix+' arm left', (x-0.88, y, 1.62*h), (0.20, 0.30, 0.68*h), body_mat, 0.08)
    p['armR'] = cube(prefix+' arm right', (x+0.88, y, 1.62*h), (0.20, 0.30, 0.68*h), body_mat, 0.08)
    p['legL'] = cube(prefix+' leg left', (x-0.34, y, 0.46*h), (0.26, 0.34, 0.56*h), black, 0.06)
    p['legR'] = cube(prefix+' leg right', (x+0.34, y, 0.46*h), (0.26, 0.34, 0.56*h), black, 0.06)
    return p

hero = character('Hero', -1.7, -4.5, teal, 1.0)
brother = character('Brother', 1.5, 4.9, blue, 0.75)
# Hero material state: colorful -> drained -> color returns after truth.
for f, c in [(1, (0.02,0.48,0.62,1)), (240, (0.02,0.48,0.62,1)), (330, (0.16,0.18,0.22,1)), (720, (0.16,0.18,0.22,1)), (1500, (0.16,0.18,0.22,1)), (1760, (0.02,0.48,0.62,1)), (1800, (0.02,0.48,0.62,1))]:
    teal.diffuse_color = c
    teal.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = c
    key(teal, 'diffuse_color', f)
    key(teal.node_tree.nodes['Principled BSDF'].inputs['Base Color'], 'default_value', f)

# Hero walk across town, then crouch and reach toward the latch.
for f, x, y in [(1,-2.0,-4.5),(210,-0.5,-2.5),(390,1.4,-0.5),(570,3.0,1.5),(720,3.0,2.8),(870,1.3,3.2),(1080,-0.7,3.2),(1260,-2.5,3.4),(1440,-1.0,3.7),(1620,0.5,3.5),(1800,2.0,2.4)]:
    for name, dx, dz in [('body',0,0),('head',0,1.2),('armL',-0.88,0),('armR',0.88,0),('legL',-0.34,-1.1),('legR',0.34,-1.1),('eyeL',-0.22,1.3),('eyeR',0.22,1.3),('mouth',0,1.0)]:
        o=hero[name]; loc_key(o,f,(x+dx,y,o.location.z if name in ('body','armL','armR') else (o.location.z if name in ('legL','legR') else o.location.z)))
    # natural running arm swing and final reach
    rot_key(hero['armL'], f, (0.30*math.sin(f/18),0,0)); rot_key(hero['armR'], f, (-0.30*math.sin(f/18),0,0))
rot_key(hero['armR'], 1440, (0.0, -0.35, -0.9)); rot_key(hero['armR'], 1560, (0.0, -0.35, -1.3))
# brother trapped, reaches through bars, then steps forward when gate opens
for f, y, x in [(1,4.9,1.5),(900,4.9,1.5),(1260,4.9,1.5),(1560,4.9,1.5),(1740,3.4,1.5),(1800,2.4,1.5)]:
    for name, dx, zoff in [('body',0,0),('head',0,0.9),('armL',-0.9,0),('armR',0.9,0),('legL',-0.35,-1.1),('legR',0.35,-1.1),('eyeL',-0.22,1.0),('eyeR',0.22,1.0),('mouth',0,0.75)]:
        loc_key(brother[name],f,(x+dx,y,brother[name].location.z))
rot_key(brother['armL'], 1260, (0.0,0.0,-1.0)); rot_key(brother['armL'], 1500, (0.0,0.0,-1.3))

# ------------------------- four monsters with readable silhouettes -------------------------
monsters=[]
for i, (x, y) in enumerate([(-5.3,-3.0),(-3.8,-1.8),(4.6,-2.4),(5.5,0.0)]):
    body=sphere('Monster %d body'%i,(x,y,2.0),(0.90,0.62,1.45),black)
    eye1=sphere('Monster %d eye L'%i,(x-0.25,y-0.57,2.35),(0.13,0.06,0.15),white)
    eye2=sphere('Monster %d eye R'%i,(x+0.25,y-0.57,2.35),(0.13,0.06,0.15),white)
    arm=sphere('Monster %d reaching arm'%i,(x+0.85,y-0.15,1.6),(0.22,0.22,0.85),black)
    monsters.append((body,eye1,eye2,arm))
    for o in (body,eye1,eye2,arm):
        o.hide_render=True; key(o,'hide_render',1); o.hide_render=False; key(o,'hide_render',180)
# monsters trail hero and converge around gate
for idx,(body,e1,e2,arm) in enumerate(monsters):
    sx=body.location.x; sy=body.location.y
    loc_key(body, 240, (sx,sy,2.0)); loc_key(body, 390, (sx*0.7, -0.4+idx*0.5,2.0)); loc_key(body, 720, (1.8+idx*0.7,2.5+idx*0.22,2.0)); loc_key(body, 1200, (3.0+idx*0.45,3.0+idx*0.2,2.0))
    loc_key(e1,1200,(body.location.x-0.25,body.location.y-0.57,2.35)); loc_key(e2,1200,(body.location.x+0.25,body.location.y-0.57,2.35))
    loc_key(arm, 1200, (body.location.x+0.85,body.location.y-0.15,1.6))
# Special monster squeezes under the gate with visible scale/position path.
special = monsters[0]
for o in special: o.hide_render=False; key(o,'hide_render',1200)
for o in special:
    o.scale = (1,1,1); key(o,'scale',1320)
    o.scale = (0.72,0.72,0.48); key(o,'scale',1480)
    o.scale = (0.90,0.90,1.0); key(o,'scale',1600)
loc_key(special[0],1320,(0.0,4.7,1.5)); loc_key(special[0],1480,(2.0,4.25,0.38)); loc_key(special[0],1600,(3.6,4.0,1.6))
for eye in special[1:3]:
    loc_key(eye,1320,(special[0].location.x + (-0.25 if eye is special[1] else 0.25),4.13,1.85)); loc_key(eye,1480,(2.0 + (-0.18 if eye is special[1] else 0.18),3.7,0.55)); loc_key(eye,1600,(3.6 + (-0.25 if eye is special[1] else 0.25),3.43,1.95))
loc_key(special[3],1320,(0.85,4.55,1.3)); loc_key(special[3],1480,(2.2,4.1,0.4)); loc_key(special[3],1600,(4.3,3.9,1.5))

# ------------------------- camera storyboard: 9 distinct compositions -------------------------
bpy.ops.object.camera_add(location=(0,-18,5.5))
cam=bpy.context.object; cam.name='Cinematic CutBlox Camera'; scene.camera=cam
cam.data.lens=48

def look_at(obj, point):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()

def cam_key(frame, loc, target, lens=48, roll=0.0):
    cam.location=loc; look_at(cam,target); cam.data.lens=lens; cam.rotation_euler.rotate_axis('Z', roll)
    key(cam,'location',frame); key(cam,'rotation_euler',frame); key(cam.data,'lens',frame)

# Shot 1 hook: high angle surrounded by four monsters
cam_key(1,(0,-15,7.8),(-1,-2,2.0),42,0.03); cam_key(120,(0,-12,6.2),(-1,-2,2.0),48,-0.02)
# Shot 2 color theft: aggressive side push toward reaching monster
cam_key(180,(6,-9,4.0),(0,-2,2.0),58,-0.04); cam_key(300,(3,-6,3.0),(-0.2,-2,1.7),70,0.02)
# Shot 3 tracking walk / overhead
cam_key(360,(-8,-2,3.0),(0,-0.5,1.5),45,0.00); cam_key(480,(0,2,11.0),(0,0,0),52,0.00)
# Shot 4 brother in sun through tree foreground
cam_key(540,(-8,0,4.5),(1.5,4.6,2.0),52,0.05); cam_key(690,(-5,3,3.3),(1.5,4.8,2.0),62,-0.03)
# Shot 5 profile barrier two-shot
cam_key(720,(9,0,3.7),(1.0,4.0,2.0),55,0.0); cam_key(900,(6,2,2.4),(1.0,4.0,1.7),60,0.0)
# Shot 6 worried hero close-up / eyes and drained hoodie
cam_key(960,(-4,-1,3.0),(-0.7,3.0,2.5),72,0.02); cam_key(1080,(-3,0,2.7),(-0.7,3.1,2.6),78,-0.02)
# Shot 7 low gate / monster enters frame
cam_key(1140,(8,1,1.0),(1.0,4.1,1.5),45,-0.04); cam_key(1320,(5,3,0.75),(1.8,4.1,0.75),54,0.04)
# Shot 8 latch insert and squeeze-under action
cam_key(1440,(4.8,3.0,2.4),(4.35,3.7,2.4),85,0.0); cam_key(1560,(3.0,2.5,0.65),(2.0,4.0,0.45),58,-0.02)
# Shot 9 payoff: gate opens, color returns, upward relief
cam_key(1620,(-5,-1,3.2),(1.0,3.4,2.0),50,0.02); cam_key(1800,(1,-8,6.5),(1.2,1.5,2.1),48,-0.01)

# Render gates and save source scene.
scene.render.film_transparent=False
scene.render.image_settings.color_mode='RGB'
scene.render.filepath=OUT
bpy.ops.wm.save_as_mainfile(filepath='workspace/output/cutblox_scene.blend')
bpy.ops.render.render(animation=True)
print('CUTBLOX_RENDER_OK', OUT)
