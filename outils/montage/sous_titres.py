"""Fabrique le fichier .ass des paroles. Usage : python sous_titres.py lignes.json sortie.ass "Titre en haut à droite" fin_titre
lignes.json = [[début, fin, "texte"], ...] (temps en secondes, tirés de la transcription, texte = paroles exactes, « Louloup » avec p)."""
import sys, json
L = json.load(open(sys.argv[1])); out = sys.argv[2]; titre = sys.argv[3]; fin_titre = float(sys.argv[4])
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: P,Fredoka Light,78,&H00FFFFFF,&H00FFFFFF,&H006B3A1B,&H00000000,-1,0,0,0,100,100,0,0,1,7,0,2,120,120,40,1
Style: T,Fredoka Light,54,&H003FD2FF,&H003FD2FF,&H006B3A1B,&H00000000,-1,0,0,0,100,100,0,0,1,5,0,9,40,50,36,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = [f"Dialogue: 0,{ts(a)},{ts(b)},P,,0,0,0,,{t}" for a, b, t in L]
ev.append(f"Dialogue: 0,{ts(float(sys.argv[5]) if len(sys.argv) > 5 else L[0][0])},{ts(fin_titre)},T,,0,0,0,,{titre}")
open(out, 'w').write(hdr + "\n".join(ev) + "\n")
