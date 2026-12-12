"""Real-ESRGAN realesr-animevideov3 (SRVGGNetCompact, x4) sur CPU : python upscale.py in.mp4 out.mp4 [taille_finale_largeur]"""
import sys, torch, torch.nn as nn, numpy as np, cv2, subprocess
class SRVGG(nn.Module):
    def __init__(self, nf=64, nc=16, up=4):
        super().__init__(); self.up = up
        b = [nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)]
        for _ in range(nc): b += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        b += [nn.Conv2d(nf, 3 * up * up, 3, 1, 1)]
        self.body = nn.ModuleList(b); self.ps = nn.PixelShuffle(up)
    def forward(self, x):
        o = x
        for m in self.body: o = m(o)
        return self.ps(o) + nn.functional.interpolate(x, scale_factor=self.up, mode='nearest')
def charger(p='/home/user/esrgan/animev3.pth'):
    m = SRVGG(); sd = torch.load(p, map_location='cpu'); sd = sd.get('params', sd.get('params_ema', sd))
    m.load_state_dict(sd); m.eval(); return m
if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]; m = charger(); torch.set_num_threads(int(sys.argv[3]) if len(sys.argv) > 3 else 4)
    cap = cv2.VideoCapture(src); fps = cap.get(5); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    h, w = fr[0].shape[:2]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w*4}x{h*4}', '-r', str(fps), '-i', '-',
                          '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv444p', dst], stdin=subprocess.PIPE)
    with torch.no_grad():
        for f in fr:
            x = torch.from_numpy(f[..., ::-1].copy()).permute(2, 0, 1).float()[None] / 255
            y = m(x)[0].clamp(0, 1).permute(1, 2, 0).numpy()[..., ::-1]
            p.stdin.write((y * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
