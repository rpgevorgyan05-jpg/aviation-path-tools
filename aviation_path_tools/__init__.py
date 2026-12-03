# SPDX-License-Identifier: GPL-3.0-or-later
"""Aviation Path Tools: visual animation helpers, not flight physics."""

bl_info = {
    'name': 'Aviation Path Tools',
    'author': 'Aviation Path Tools contributors',
    'version': (0, 1, 0),
    'blender': (4, 3, 0),
    'location': '3D View > Sidebar > Aviation',
    'description': 'Animate an aircraft along a curve with a following camera',
    'category': 'Animation',
}

import bpy
from mathutils import Vector
from bpy.props import IntProperty, FloatProperty, EnumProperty, PointerProperty


class APT_Settings(bpy.types.PropertyGroup):
    start: IntProperty(name='First frame', default=1, min=1)
    duration: IntProperty(name='Duration (frames)', default=240, min=2)
    distance: FloatProperty(name='Path size', default=100, min=0.01)
    rise: FloatProperty(name='Climb height', default=20)
    forward: EnumProperty(name='Aircraft nose axis', items=[
        ('FORWARD_Y', '+Y', ''), ('FORWARD_X', '+X', ''),
        ('TRACK_NEGATIVE_Y', '-Y', ''), ('TRACK_NEGATIVE_X', '-X', '')],
        default='FORWARD_Y')
    path: PointerProperty(name='Path', type=bpy.types.Object,
                          poll=lambda self, obj: obj.type == 'CURVE')


class APT_OT_CreatePath(bpy.types.Operator):
    bl_idname = 'apt.create_path'
    bl_label = '1. Create Flight Path'
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        settings = context.scene.apt_settings
        data = bpy.data.curves.new('APT Flight Path', 'CURVE')
        data.dimensions = '3D'
        data.resolution_u = 32
        data.use_path = True
        spline = data.splines.new('BEZIER')
        spline.bezier_points.add(3)
        distance, rise = settings.distance, settings.rise
        points = [(0, 0, 0), (0, distance * .33, rise * .4),
                  (distance * .15, distance * .66, rise),
                  (distance * .35, distance, rise)]
        for point, coords in zip(spline.bezier_points, points):
            point.co = coords
            point.handle_left_type = point.handle_right_type = 'AUTO'
        obj = bpy.data.objects.new('APT Flight Path', data)
        context.collection.objects.link(obj)
        obj.location = context.scene.cursor.location
        obj.show_in_front = True
        settings.path = obj
        self.report({'INFO'}, 'Path created at the 3D cursor; edit its points as needed')
        return {'FINISHED'}


class APT_OT_BuildRig(bpy.types.Operator):
    bl_idname = 'apt.build_rig'
    bl_label = '2. Animate Selected Aircraft'
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        scene = context.scene
        settings = scene.apt_settings
        path = settings.path
        selected = set(context.selected_objects)
        if not path or not path.data.splines:
            self.report({'ERROR'}, 'Create or choose a nonempty curve first')
            return {'CANCELLED'}
        selected.discard(path)
        if not selected:
            self.report({'ERROR'}, 'Select only the aircraft objects first')
            return {'CANCELLED'}
        # Selecting a root includes its descendants without changing their parenting.
        roots = [o for o in selected if o.parent not in selected]
        if any(o.parent for o in roots):
            self.report({'ERROR'}, 'Include each selected object\'s top-level parent')
            return {'CANCELLED'}
        members = set(selected)
        for obj in roots:
            members.update(obj.children_recursive)
        if any(o.library or o.animation_data or o.constraints for o in members):
            self.report({'ERROR'}, 'Use a local, static aircraft copy without animation or constraints')
            return {'CANCELLED'}
        meshes = [o for o in members if o.type == 'MESH']
        if not meshes:
            self.report({'ERROR'}, 'Selection must include an aircraft mesh')
            return {'CANCELLED'}
        corners = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
        low = Vector(tuple(min(v[i] for v in corners) for i in range(3)))
        high = Vector(tuple(max(v[i] for v in corners) for i in range(3)))
        center = (low + high) * .5
        size = max((high - low).length, .1)
        controller = bpy.data.objects.new('APT Aircraft Controller', None)
        context.collection.objects.link(controller)
        controller.empty_display_type = 'ARROWS'
        controller.empty_display_size = size * .15
        # Keep relative object transforms; place the aircraft center on the curve.
        controller.location = center
        context.view_layer.update()
        for obj in roots:
            world = obj.matrix_world.copy()
            obj.parent = controller
            obj.matrix_parent_inverse = controller.matrix_world.inverted()
            obj.matrix_world = world
        controller.location = (0, 0, 0)
        follow = controller.constraints.new('FOLLOW_PATH')
        follow.name = 'APT Flight'
        follow.target = path
        follow.use_fixed_location = True
        follow.use_curve_follow = True
        follow.use_curve_radius = False
        follow.forward_axis = settings.forward
        follow.up_axis = 'UP_Z'
        first = settings.start
        last = first + settings.duration - 1
        follow.offset_factor = 0
        follow.keyframe_insert('offset_factor', frame=first)
        follow.offset_factor = 1
        follow.keyframe_insert('offset_factor', frame=last)
        # Blender creates Bezier keys by default. Vector handles make each
        # segment linear without relying on version-specific Action APIs.
        animation = controller.animation_data
        if animation and animation.action:
            action = animation.action
            if hasattr(action, 'fcurves'):
                curves = action.fcurves
            else:
                curves = []
                for layer in action.layers:
                    for strip in layer.strips:
                        bag = strip.channelbag(animation.action_slot, ensure=False)
                        if bag:
                            curves.extend(bag.fcurves)
            for curve in curves:
                for key in curve.keyframe_points:
                    key.interpolation = 'LINEAR'
        camera_data = bpy.data.cameras.new('APT Follow Camera')
        camera = bpy.data.objects.new('APT Follow Camera', camera_data)
        context.collection.objects.link(camera)
        camera.parent = controller
        forward = {'FORWARD_Y': Vector((0, 1, 0)),
                   'FORWARD_X': Vector((1, 0, 0)),
                   'TRACK_NEGATIVE_Y': Vector((0, -1, 0)),
                   'TRACK_NEGATIVE_X': Vector((-1, 0, 0))}[settings.forward]
        side = forward.cross(Vector((0, 0, 1)))
        camera.location = -forward * size * 1.8 + side * size * .8 + Vector((0, 0, size * .65))
        camera_data.lens = 40
        camera_data.clip_end = max(1000, settings.distance * 10, size * 100)
        track = camera.constraints.new('TRACK_TO')
        track.target = controller
        track.track_axis = 'TRACK_NEGATIVE_Z'
        track.up_axis = 'UP_Y'
        scene.camera = camera
        scene.frame_start, scene.frame_end = first, last
        scene.frame_set(first)
        self.report({'INFO'}, 'Rig created. Play the timeline; Ctrl+Z undoes the rig')
        return {'FINISHED'}


class APT_PT_Panel(bpy.types.Panel):
    bl_label = 'Aviation Path Tools'
    bl_idname = 'APT_PT_panel'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Aviation'

    def draw(self, context):
        layout = self.layout
        settings = context.scene.apt_settings
        layout.label(text='Visual animation, not flight simulation')
        layout.prop(settings, 'distance')
        layout.prop(settings, 'rise')
        layout.operator('apt.create_path')
        layout.prop(settings, 'path')
        layout.separator()
        layout.prop(settings, 'start')
        layout.prop(settings, 'duration')
        layout.prop(settings, 'forward')
        layout.label(text='Select aircraft parts only before building')
        layout.operator('apt.build_rig')


CLASSES = (APT_Settings, APT_OT_CreatePath, APT_OT_BuildRig, APT_PT_Panel)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.apt_settings = PointerProperty(type=APT_Settings)


def unregister():
    del bpy.types.Scene.apt_settings
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)


if __name__ == '__main__':
    register()
