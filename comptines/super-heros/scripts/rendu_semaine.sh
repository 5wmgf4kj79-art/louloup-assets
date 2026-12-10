#!/bin/bash
# Rendu de toutes les vidéos de la semaine (sauf la Chanson seule, déjà faite)
cd /tmp/claude-0/s/647836074828/scratchpad/super-heros/scripts && source env.sh
W=..
# Chanson + quiz
python3 render_quiz2.py audio $W/quiz.wav
python3 render_quiz2.py $W/q1.mp4 0 118 > $W/q1.log 2>&1 & python3 render_quiz2.py $W/q2.mp4 118 236 > $W/q2.log 2>&1 & wait
python3 render_quiz2.py $W/q3.mp4 236 > $W/q3.log 2>&1
printf "file q1.mp4\nfile q2.mp4\nfile q3.mp4\n" > $W/lq.txt
(cd $W && ffmpeg -y -v error -f concat -i lq.txt -i quiz.wav -vf "ass=quiz.ass:fontsdir=$HOME/.fonts" -c:v libx264 -preset veryfast -crf 19 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest J3_Chanson_quiz.mp4)
echo "QUIZ $(ffprobe -v error -show_entries format=duration -of csv=p=0 $W/J3_Chanson_quiz.mp4)"
# Jeu (décor de la rue)
export LOULOUP_DECOR_FOND=decor_ombres.png
python3 render_ombres.py audio $W/jeu.wav
T=$(python3 render_ombres.py info | head -1 | awk '{print $2}'); M=$(python3 -c "print(round($T/2*24)/24)")
python3 render_ombres.py $W/o1.mp4 0 $M > $W/o1.log 2>&1 & python3 render_ombres.py $W/o2.mp4 $M > $W/o2.log 2>&1 & wait
printf "file o1.mp4\nfile o2.mp4\n" > $W/lo.txt
(cd $W && ffmpeg -y -v error -f concat -i lo.txt -i jeu.wav -c:v copy -c:a aac -b:a 192k -shortest J5_Jeu_Qui_se_cache.mp4)
echo "JEU $(ffprobe -v error -show_entries format=duration -of csv=p=0 $W/J5_Jeu_Qui_se_cache.mp4)"
# Shorts ombres (décor de la rue)
python3 render_shorts_ombres.py 0 & python3 render_shorts_ombres.py 1 & wait
python3 render_shorts_ombres.py 2 & python3 render_shorts_ombres.py 3 & wait
# Shorts quiz (décor du toit)
export LOULOUP_DECOR_FOND=decor_quiz.png
python3 render_shorts.py 0 & python3 render_shorts.py 1 & wait
python3 render_shorts.py 2 & python3 render_shorts.py 3 & wait
for f in $W/short_*.mp4; do echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)"; done
grep -il traceback $W/*.log
echo FINI
