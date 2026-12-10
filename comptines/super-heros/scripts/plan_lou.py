"""Enchaînement de clips entiers de Louloup (pose neutre -> pose neutre), lèvres calées sur la voix off."""
import numpy as np, cv2
import quiz_gfx as G

F0, F1 = 2, 118
TALK = {'5_chante': (14, 90), '7_parle_ecoute': (33, 90)}

class Plan:
    def __init__(self, t0=0.0):
        self.t = t0; self.items = []; self.voice = []
    def talk(self, clip, a, b, smin=0.75, smax=1.7):
        L, E = TALK[clip]; d = b - a; t = self.t
        s = min(smax, max(smin, (E - L) / (24 * d))); so = max(s, 1.3)
        t_in = (L - F0) / (24 * so); t_talk = (E - L) / (24 * s); t_out = (F1 - E) / (24 * so)
        k = [(t, F0), (t + t_in, L), (t + t_in + t_talk, E), (t + t_in + t_talk + t_out, F1)]
        self.voice.append((t + t_in, a, b)); self.items.append((t, k[-1][0], clip, k)); self.t = k[-1][0]
        return t + t_in, t + t_in + d
    def idle(self, clip, dur, f_from=F0, f_to=F1):
        t = self.t; self.items.append((t, t + dur, clip, [(t, f_from), (t + dur, f_to)])); self.t += dur
    def countdown(self, reveal):
        """Montre les réponses puis réfléchit ; le pouce se lève pile au ding."""
        avail = reveal - self.t; lead = 68 / 24
        if avail - lead >= 120 / (24 * 1.6):
            self.idle('2_montre', avail - lead); self.idle('3_reflechit_pouce', lead, F0, 70)
        else:
            self.idle('3_reflechit_pouce', max(avail, 0.5), F0, 70)
        self.idle('3_reflechit_pouce', (F1 - 70) / 24, 70, F1)
    def frame(self, tt):
        it = self.items
        k = next((n for n, p in enumerate(it) if p[0] <= tt < p[1]), len(it) - 1 if tt >= it[-1][0] else 0)
        t0, t1, clip, kp = it[k]
        f = float(np.interp(tt, [x[0] for x in kp], [x[1] for x in kp]))
        a, w = int(f), f - int(f)
        fr = G.lou_frames(clip)
        img = fr[a] if w < 0.05 or a >= 120 else cv2.addWeighted(fr[a], 1 - w, fr[a + 1], w, 0)
        if k > 0 and tt - t0 < 3 / 24:
            p = it[k - 1]; al = (tt - t0) / (3 / 24)
            img = cv2.addWeighted(G.lou_frames(p[2])[int(p[3][-1][1])], 1 - al, img, al, 0)
        return img
    def rgba(self, tt, h=640, mirror=False):
        G._lc['__tmp'] = [self.frame(tt)]
        return G.lou_rgba('__tmp', 0, h, mirror)
