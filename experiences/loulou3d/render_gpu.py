# Rendu GPU (Kaggle) : python render_gpu.py  (variables : L3D, SAMPLES, OUTDIR)
import bpy, os, time
W = os.environ.get('L3D', '.')
OUT = os.environ.get('OUTDIR', os.path.join(W, 'frames'))
bpy.ops.wm.open_mainfile(filepath=os.path.join(W, 'loulou.blend'))
sc = bpy.context.scene
pr = bpy.context.preferences.addons['cycles'].preferences
dev = 'CPU'
for kind in ('OPTIX', 'CUDA'):
    try:
        pr.compute_device_type = kind
        pr.get_devices()
        gpus = [d for d in pr.devices if d.type == kind]
        if gpus:
            for d in pr.devices:
                d.use = d.type == kind
            dev = kind
            break
    except Exception as e:
        print('device', kind, e)
print('DEVICE', dev, [d.name for d in pr.devices if d.use])
sc.cycles.device = 'GPU' if dev != 'CPU' else 'CPU'
sc.cycles.samples = int(os.environ.get('SAMPLES', '128'))
sc.cycles.adaptive_threshold = 0.02
sc.cycles.max_bounces = 6
sc.cycles.diffuse_bounces = 3
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.4
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT, f'f_{f:03d}.png')
    bpy.ops.render.render(write_still=True)
    if f % 20 == 0:
        print(f'frame {f} {time.time() - t0:.0f}s', flush=True)
print('RENDER OK', round(time.time() - t0), 's')
