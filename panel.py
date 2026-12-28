"""OpenFrame 0.2 · Native 3D View sidebar for Blender 4.3."""
from pathlib import Path
import json
import subprocess
import time

import bpy
from bpy.props import (BoolProperty, CollectionProperty, EnumProperty,
                       FloatProperty, IntProperty, PointerProperty, StringProperty)
from . import jobs

AXES = [(v,v,'Local scale axis') for v in 'XYZ']
TASK = None
STATUS = ''
FRACTION = 0.0


def resolve(value):
    if value.startswith('//') and not bpy.data.filepath:
        raise ValueError('Save the current file first or choose an absolute path.')
    return str(Path(bpy.path.abspath(value)).expanduser().resolve())


class OF_Cue(bpy.types.PropertyGroup):
    cue: StringProperty()
    speaker: EnumProperty(items=[('A','A','First mouth'), ('B','B','Second mouth'),
                                ('OFF','Off','Narration or silence')])


def preset(self, context):
    if self.quality == 'PREVIEW':
        self.scale, self.samples, self.bounces, self.denoise = 30, 6, 0, False
    elif self.quality == 'FINAL':
        self.scale, self.samples, self.bounces, self.denoise = 100, 16, 4, True


class OF_Settings(bpy.types.PropertyGroup):
    source: EnumProperty(name='Source', items=[
        ('DUET','Duet demo','Two robots with alternating dialogue'),
        ('SOLO','Solo demo','One robot with three shots'),
        ('SCENE','Saved scene','Use the camera and named mouth objects in a trusted .blend'),
        ('CUSTOM','JSON plan','Use a trusted OpenFrame shot plan')])
    plan: StringProperty(name='Plan',subtype='FILE_PATH')
    blend: StringProperty(name='Scene',subtype='FILE_PATH')
    voice: StringProperty(name='Voice',subtype='FILE_PATH')
    srt: StringProperty(name='SRT',subtype='FILE_PATH')
    lines: CollectionProperty(type=OF_Cue)
    index: IntProperty()
    second: BoolProperty(name='Second speaker')
    mouth_a: StringProperty(name='A',default='Mouth')
    mouth_b: StringProperty(name='B',default='Pip Mouth')
    axis_a: EnumProperty(name='Axis',items=AXES,default='Z')
    axis_b: EnumProperty(name='Axis',items=AXES,default='Z')
    gain_a: FloatProperty(name='Gain',default=6,min=.1,max=100,soft_max=10)
    gain_b: FloatProperty(name='Gain',default=6,min=.1,max=100,soft_max=10)
    width: IntProperty(name='W',default=1080,min=16,max=8192)
    height: IntProperty(name='H',default=1920,min=16,max=8192)
    fps: IntProperty(name='FPS',default=30,min=1,max=120)
    output: StringProperty(name='Job',subtype='DIR_PATH')
    quality: EnumProperty(name='Preset',items=[
        ('PREVIEW','Preview','30% · 6 samples · direct light'),
        ('FINAL','Final','100% · 16 samples · 4 bounces · denoising'),
        ('CUSTOM','Custom','Adjust the values below')],update=preset)
    scale: IntProperty(name='Scale %',min=1,max=100,default=30)
    samples: IntProperty(name='Samples',min=1,max=4096,default=6)
    bounces: IntProperty(name='Bounces',min=0,max=64,default=0)
    gpu: BoolProperty(name='OptiX',description='Requires a compatible NVIDIA GPU')
    denoise: BoolProperty(name='Denoise')


class OF_UL_cues(bpy.types.UIList):
    def draw_item(self, context, layout, data, item, icon, active_data, active_propname, index):
        _, _, words = json.loads(item.cue)
        split=layout.split(factor=.62,align=True)
        split.label(text=str(index+1)+'  '+words.replace('\n',' '))
        split.row(align=True).prop(item,'speaker',expand=True)


class OF_OT_read(bpy.types.Operator):
    bl_idname='openframe.read'
    bl_label='Read cues'
    bl_description='Reload the SRT. Matching lines keep their speaker assignments'

    def execute(self, context):
        cfg=context.scene.openframe
        try:
            cues=jobs.dialogue(resolve(cfg.srt))
        except Exception as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        previous={line.cue:line.speaker for line in cfg.lines}
        cfg.lines.clear()
        for cue in cues:
            row=cfg.lines.add()
            row.cue=json.dumps(cue)
            row.speaker=previous.get(row.cue,'A')
        cfg.index=0
        self.report({'INFO'},f'{len(cues)} cues loaded')
        return {'FINISHED'}


class OF_OT_use(bpy.types.Operator):
    bl_idname='openframe.use_saved'
    bl_label='Use saved file'
    bl_description='Reference the last saved version on disk. Does not save or replace anything'

    def execute(self,context):
        if not bpy.data.filepath:
            self.report({'ERROR'},'Save a copy of your base scene first.')
            return {'CANCELLED'}
        cfg=context.scene.openframe
        cfg.blend=bpy.data.filepath
        cfg.width=context.scene.render.resolution_x
        cfg.height=context.scene.render.resolution_y
        cfg.fps=context.scene.render.fps
        return {'FINISHED'}


def tail(job):
    with (job/'render.log').open('rb') as f:
        f.seek(max(0,f.seek(0,2)-6000))
        return f.read().decode('utf-8','replace').splitlines()


def tick():
    global TASK, STATUS, FRACTION
    if TASK is None:
        return None
    process, job, mode, total, start = TASK
    result=process.poll()
    try:
        lines=tail(job)
    except OSError:
        lines=[]
    if result is None:
        latest=next((s.split()[1] for s in reversed(lines)
                     if s.startswith('OpenFrame ') and len(s.split())>1 and '/' in s.split()[1]),'')
        if latest and latest.split('/')[0].isdigit():
            FRACTION=min(1,int(latest.split('/')[0])/total)
        elapsed=int(time.monotonic()-start)
        STATUS=f'{mode.title()}  {latest}  {elapsed//60}:{elapsed%60:02}'
        if (job/'.pause').exists():
            STATUS='Pausing after this frame…'
    else:
        TASK=None
        (job/'.openframe-lock').unlink(missing_ok=True)
        if result:
            reason=next((s for s in reversed(lines) if 'Error:' in s or 'error:' in s), '')
            STATUS='Failed · See render.log'
            if reason:
                STATUS+=' · '+reason[:100]
        elif 'OpenFrame paused' in lines:
            STATUS='Paused · Resume to continue'
        else:
            STATUS='Ready · scene.blend' if mode=='BUILD' else 'Ready · MP4 exported'
            FRACTION=1.0
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type=='VIEW_3D':
                area.tag_redraw()
    return .6 if TASK else None


class OF_OT_start(bpy.types.Operator):
    bl_idname='openframe.start'
    bl_label='Start local job'
    bl_description='Run Blender in the background. Build makes a new scene. Render also exports MP4. Resume continues a matching job'
    mode: EnumProperty(items=[('BUILD','Build',''),('RENDER','Render',''),('RESUME','Resume','')])

    def execute(self, context):
        global TASK, STATUS, FRACTION
        if TASK:
            self.report({'ERROR'},'A job is already running.')
            return {'CANCELLED'}
        try:
            job,cmd,count=jobs.prepare(context.scene.openframe,resolve,bpy.app.binary_path,self.mode)
            process=jobs.launch(job,cmd)
        except Exception as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        TASK=(process,job,self.mode,count,time.monotonic())
        STATUS='Starting Blender…'
        FRACTION=0.0
        if not bpy.app.timers.is_registered(tick):
            bpy.app.timers.register(tick,first_interval=.4,persistent=True)
        return {'FINISHED'}


class OF_OT_pause(bpy.types.Operator):
    bl_idname='openframe.pause'
    bl_label='Pause after frame'
    bl_description='Keep all finished PNGs. Use Resume to restart this render'

    def execute(self,context):
        if not TASK or TASK[2]=='BUILD':
            return {'CANCELLED'}
        (TASK[1]/'.pause').touch()
        return {'FINISHED'}


class OF_OT_open(bpy.types.Operator):
    bl_idname='openframe.open'
    bl_label='Open folder'
    result: BoolProperty(default=False)

    def execute(self,context):
        cfg=context.scene.openframe
        if not cfg.output:
            return {'CANCELLED'}
        try:
            job=Path(resolve(cfg.output))
            if self.result:
                scene=job/'output'/'scene.blend'
                if not scene.is_file():
                    raise ValueError('Build the scene first.')
                subprocess.Popen([bpy.app.binary_path,'--disable-autoexec',str(scene)],cwd=str(job))
            else:
                if not job.is_dir():
                    raise ValueError('Choose an existing folder.')
                bpy.ops.wm.path_open(filepath=str(job))
        except Exception as exc:
            self.report({'ERROR'},str(exc))
            return {'CANCELLED'}
        return {'FINISHED'}


class OF_PT_sidebar(bpy.types.Panel):
    bl_idname='OF_PT_sidebar'
    bl_label='OpenFrame   /   0.2'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='OpenFrame'

    def draw(self,context):
        cfg=context.scene.openframe
        layout=self.layout
        layout.use_property_decorate=False
        col=layout.column()
        col.enabled=TASK is None
        src=col.box()
        src.label(text='01   Scene',icon='SCENE_DATA')
        src.prop(cfg,'source',text='')
        if cfg.source=='CUSTOM':
            src.prop(cfg,'plan')
        elif cfg.source=='SCENE':
            src.prop(cfg,'blend')
            src.operator('openframe.use_saved',icon='FILE_BLEND')
            src.prop(cfg,'voice',text='WAV')
            src.prop(cfg,'srt')
            size=src.row(align=True)
            for attr in ('width','height','fps'):
                size.prop(cfg,attr)
            cast=col.box()
            cast.label(text='Dialogue',icon='SOUND')
            cast.prop(cfg,'second')
            for name in (['a','b'] if cfg.second else ['a']):
                cast.prop(cfg,'mouth_'+name)
                row=cast.row(align=True)
                row.prop(cfg,'axis_'+name,text='')
                row.prop(cfg,'gain_'+name)
            if cfg.srt:
                cast.operator('openframe.read',icon='FILE_REFRESH')
                if cfg.lines:
                    cast.template_list('OF_UL_cues','',cfg,'lines',cfg,'index',rows=4)
                    cast.label(text='Off = narration')
        else:
            src.label(text='2 speakers  /  4 shots  /  6 s' if cfg.source=='DUET' else '1 speaker  /  3 shots  /  5.4 s')
        target=col.box()
        target.label(text='02   Output',icon='OUTPUT')
        target.prop(cfg,'output')
        target.prop(cfg,'quality',expand=True)
        values=target.column(align=True)
        values.enabled=cfg.quality=='CUSTOM'
        values.prop(cfg,'scale',slider=True)
        row=values.row(align=True)
        row.prop(cfg,'samples')
        row.prop(cfg,'bounces')
        values.prop(cfg,'denoise')
        target.prop(cfg,'gpu')
        queue=layout.box()
        queue.label(text='03   Local job',icon='RENDER_ANIMATION')
        if TASK:
            queue.progress(factor=FRACTION,text=STATUS)
            if TASK[2]!='BUILD':
                queue.operator('openframe.pause',icon='PAUSE')
        else:
            controls=queue.column(align=True)
            controls.enabled=bool(cfg.output)
            controls.scale_y=1.3
            controls.operator('openframe.start',text='Build scene',icon='FILE_BLEND').mode='BUILD'
            row=controls.row(align=True)
            row.operator('openframe.start',text='Render',icon='RENDER_ANIMATION').mode='RENDER'
            row.operator('openframe.start',text='Resume',icon='PLAY').mode='RESUME'
            if STATUS:
                queue.label(text=STATUS,icon='ERROR' if STATUS.startswith('Failed') else 'INFO')
            else:
                queue.label(text='Choose an empty job folder.')
            row=queue.row(align=True)
            row.enabled=bool(cfg.output)
            row.operator('openframe.open',text='Folder',icon='FILE_FOLDER')
            row.operator('openframe.open',text='Open copy',icon='WINDOW').result=True


CLASSES=(OF_Cue,OF_Settings,OF_UL_cues,OF_OT_read,OF_OT_use,
         OF_OT_start,OF_OT_pause,OF_OT_open,OF_PT_sidebar)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.openframe=PointerProperty(type=OF_Settings)


def unregister():
    if hasattr(bpy.types.Scene, 'openframe'):
        del bpy.types.Scene.openframe
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
