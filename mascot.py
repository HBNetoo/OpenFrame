"""A little floating survey robot. Geometry and controls built entirely in Blender."""
import math
import bpy
from mathutils import Vector

def build(s, fps, length):
    def material(name, tint, metallic=0, glow=0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        m.cycles.emission_sampling = "NONE"
        p = m.node_tree.nodes.get("Principled BSDF")
        m.diffuse_color = (*tint, 1)
        p.inputs['Base Color'].default_value = m.diffuse_color
        p.inputs['Metallic'].default_value = metallic
        p.inputs['Roughness'].default_value = .32
        p.inputs['Emission Color'].default_value = m.diffuse_color
        p.inputs['Emission Strength'].default_value = .17
        if glow:
            p.inputs['Emission Color'].default_value = m.diffuse_color
            p.inputs['Emission Strength'].default_value = glow
        return m

    shell = material('Porcelain', (.84,.78,.62), .14)
    visor = material('Ink glass', (.006,.017,.038), .38)
    coral = material('Vermilion', (.91,.095,.022), .23)
    joint = material('Titanium', (.045,.087,.126), .6)
    well = material('Midnight', (.012,.024,.065), .09)
    blue = material('Iridescent', (.024,.28,.38), .45)
    cyan = material('Signal', (.07,.9,1), glow=3)
    gold = material('Pulse', (1,.25,.035), glow=3.5)
    def node(name, pos, parent=None):
        obj = bpy.data.objects.new(name,None)
        s.collection.objects.link(obj)
        obj.parent, obj.location = parent, pos
        obj.empty_display_size = .12
        return obj

    def part(name, pos, size, mat, parent=None, bevel=.025):
        bpy.ops.mesh.primitive_cube_add()
        o = bpy.context.object
        o.name, o.dimensions = name, size
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        o.parent, o.location = parent, pos
        o.data.materials.append(mat)
        b = o.modifiers.new("Round", 'BEVEL')
        b.width, b.segments = bevel, 6
        o.modifiers.new("Normals",'WEIGHTED_NORMAL')
        return o

    def keys(o, prop, axis, values):
        for at, value in values:
            getattr(o,prop)[axis] = value
            o.keyframe_insert(data_path=prop,index=axis,frame=1+round(at*fps))

    body = node('Float',(0,0,1.63))
    head = node('Head',(0,0,.47),body)
    part('Cap',(0,0,0),(1.54,1.06,1.13),shell,head,.30)
    part('Display',(0,-.436,0),(1.42,.35,.93),visor,head,.17)
    part('Mouth',(0,-.617,-.145),(.184,.022,.032),cyan,head,.01)
    part('Receiver',(.39,0,.67),(.048,.048,.33),joint,head)
    part('Beacon',(.39,0,.86),(.16,.16,.16),gold,head,.078)
    part('Motor',(0,0,-.53),(.98,.82,.72),coral,body,.22)
    part('Collar',(0,0,-.15),(.58,.52,.31),joint,body,.08)
    part('Core',(0,-.38,-.49),(.48,.14,.24),visor,body,.07)
    part('Power',(0,-.46,-.49),(.25,.022,.052),gold,body)
    part('Jet',(0,0,-.93),(.61,.57,.2),joint,body,.09)
    part('Thruster',(0,0,-1.045),(.39,.42,.08),cyan,body)
    for i in [-1,1]:
        eye = part('Eye',(i*.285,-.624,.07),(.097,.045,.23),cyan,head,.022)
        keys(eye,'scale',2,[(0,1),(.74,1),(.8,.065),(.89,1),(2.4,1),(2.47,.07),(2.55,1),(3.8,1),(3.87,.08),(3.97,1),(4.5,1.12)])
        part('Blush',(i*.42,-.616,-.109),(.109,.02,.029),coral,head)
        part('Ear',(i*.776,0,0),(.19,.55,.58),coral,head,.09)
        arm = node('Port arm' if i<0 else 'Starboard arm',(i*.595,0,-.36),body)
        part('Pivot',(0,0,0),(.26,.28,.26),joint,arm,.125)
        part('Sleeve',(0,0,-.25),(.235,.37,.44),shell,arm,.11)
        part('Glove',(0,-.016,-.55),(.253,.34,.24),blue,arm,.095)
        part('Tip',(0,-.04,-.69),(.178,.249,.052),cyan,arm)
    keys(body,'location',2,[(0,1.65),(.6,1.78),(1.5,1.63),(2.3,1.73),(3.2,1.64),(3.96,1.29),(4.46,2.47),(5,2.22),(5.4,2.28)])
    keys(body,'rotation_euler',2,[(0,.19),(1,-.1),(2.25,-.13),(3.4,.21),(4,0),(4.68,5.76),(5.38,6.69)])
    part('Floor',(0,0,-.15),(40,40,.3),well)
    part('Bay',(0,4,1),(30,1,22),well)
    for i in range(-6,7):
        part('Rib',(i*.82,3.39,2),(.76,.19,11),joint,None,.085)
        part('Slot',(i*.82,3.28,1.68),(.75,.12,.08),well)
        for z in [.35,4.35]:
            part('Rail',(i*.82,3.24,z),(.55,.08,.035),cyan)
    for radius, z, mat in [(1.4,.02,blue),(1.29,.04,cyan),(.95,.015,joint)]:
        bpy.ops.mesh.primitive_torus_add(major_radius=radius, minor_radius=.018,major_segments=96,minor_segments=10,location=(0,0,z))
        bpy.context.object.data.materials.append(mat)
    def aim(o, target):
        o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    def lamp(name, pos, color, power, size, target=(0,0,1.8)):
        d = bpy.data.lights.new(name,'AREA')
        d.color,d.energy,d.shape,d.size=color,power,'DISK',size
        o=bpy.data.objects.new(name,d)
        s.collection.objects.link(o)
        o.location=pos
        aim(o,target)
    lamp('Softbox',(-3,-3,5.5),(1,.78,.59),420,2)
    lamp('Sky',(3,-1,3.6),(.34,.66,1),175,1.5)
    lamp('Edge',(-1,2.5,4.6),(.16,.76,1),480,1.2)
    lamp('Glow',(0,-.1,.51),(.08,.78,1),48,.65,(0,0,0))
    s.world=bpy.data.worlds.new('Night')
    s.world.color=(.025,.055,.12)
    for name, pos, target, delta in [
        ('Portrait',(-.48,-5.7,2.33),(0,0,1.89),.69),
        ('Wide',(1.2,-7.1,2.73),(0,0,1.62),-1.8),
        ('Orbit',(1.75,-6.4,1.52),(0,0,2.09),-2.65)]:
        d=bpy.data.cameras.new(name)
        d.lens=44
        o=bpy.data.objects.new(name,d)
        s.collection.objects.link(o)
        for sec,step in zip({'Portrait':(0,2.1),'Wide':(2.1,4.1),'Orbit':(4.1,5.4)}[name],[0,delta]):
            o.location=(pos[0]+step,pos[1],pos[2])
            aim(o,target)
            for prop in ['location','rotation_euler']:
                o.keyframe_insert(data_path=prop,frame=1+round(sec*fps))
