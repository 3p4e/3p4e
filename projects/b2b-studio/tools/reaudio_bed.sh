cd /opt/bd_work/b1
ffmpeg -y -loglevel error -i ../winery_final/cf_wine_3_commercial__BD_outro_cleanaudio.mp4 -vn -ac 2 -ar 48000 bed.wav
for f in cf_logistics_5_story sec_coffee cf_product_launch_2_explainer domes_b_film_9x16 domes_a_film_9x16 eldrive_film_9x16 riviera_b_film sec_tiles_film_9x16 sec_realestate_a_9x16; do
 d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 ${f}_cut.mp4)
 st=$(python3 -c "print(round($d-1.6,2))")
 ffmpeg -y -loglevel error -i ${f}_cut.mp4 -stream_loop -1 -i bed.wav -map 0:v -map 1:a -t $d -c:v copy -af "loudnorm=I=-16:TP=-1.5:LRA=7,afade=t=in:d=0.6,afade=t=out:st=$st:d=1.6" -c:a aac -b:a 160k -ar 48000 -movflags +faststart ${f}_cut_v2.mp4
 echo $f $(ffmpeg -nostats -i ${f}_cut_v2.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tr "\n" " ")
done
echo REDONE
