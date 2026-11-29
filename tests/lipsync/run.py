import subprocess, os, sys
def sh(c):
    print('>>', c, flush=True)
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    print((r.stdout + r.stderr)[-3000:], flush=True)
    return r.returncode
W = '/kaggle/working'
B = 'https://raw.githubusercontent.com/5wmgf4kj79-art/louloup-assets/main/tests/lipsync/'
os.chdir(W)
sh(f'wget -q {B}ls_in.mp4 -O in.mp4 && wget -q {B}ls_in.wav -O in.wav')
if not os.path.exists('LatentSync'):
    sh('git clone -q https://github.com/bytedance/LatentSync.git')
os.chdir(W + '/LatentSync')
req = [(l.split('==')[0]+'\n' if l.lower().startswith(('mediapipe','onnxruntime','numpy')) else l) for l in open('requirements.txt') if not l.lower().startswith(('torch', 'torchvision', 'torchaudio', '--'))]
open('req2.txt', 'w').writelines(req)
for l in req:
    l=l.strip()
    if not l or l.startswith('#'): continue
    if sh(f'pip install -q "{l}"'):
        sh(f'pip install -q "{l.split("==")[0]}"')
sh('hf download ByteDance/LatentSync-1.5 latentsync_unet.pt whisper/tiny.pt --local-dir checkpoints')
code = sh('python -m scripts.inference --unet_config_path configs/unet/stage2.yaml --inference_ckpt_path checkpoints/latentsync_unet.pt '
          '--inference_steps 25 --guidance_scale 1.5 --enable_deepcache --video_path ../in.mp4 --audio_path ../in.wav --video_out_path ../out.mp4')
print('CODE', code)
if os.path.exists('../out.mp4'):
    os.chdir(W)
    sh('ffmpeg -y -v error -i out.mp4 -vf "fps=2,scale=320:-1,tile=4x2" -frames:v 1 planche.png')
    print('FINI_OK')
