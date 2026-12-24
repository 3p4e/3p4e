cd /opt/bd_work/b1
python3 ../cutbuild.py /opt/h3/BIG_DOGMA_H3_part1/films_16x9/sector_wine_H3.mp4 vineyard_to_bottle_tmp.mp4 outro_16x9.mp4 1920 1080 "0-24.05" || exit 1
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 vineyard_to_bottle_tmp.mp4); st=$(python3 -c "print(round($d-1.6,2))")
ffmpeg -y -loglevel error -i vineyard_to_bottle_tmp.mp4 -stream_loop -1 -i bed.wav -map 0:v -map 1:a -t $d -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=7,afade=t=in:d=0.6,afade=t=out:st=$st:d=1.6" -c:a aac -b:a 160k -ar 48000 -movflags +faststart vineyard_to_bottle.mp4
ls -la vineyard_to_bottle.mp4; echo WDONE
