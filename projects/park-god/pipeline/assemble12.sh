set -e; cd /tmp/claude-0/-home-user-3p4e/2b5503ad-4bf1-5a01-a811-6199af73b709/scratchpad; D=a2v; L=/home/user/3p4e/projects/b2b-studio/brand/mark_gold.png
curl -s -o $D/fix_god2.mp4 $(sed -n 1p slots8_pub.txt); curl -s -o $D/fix_az.mp4 $(sed -n 2p slots8_pub.txt)
ffmpeg -y -loglevel error -i $D/fix_az.mp4 -vf "tpad=stop_mode=clone:stop_duration=1.2,fade=t=out:st=3.6:d=0.6" -af apad -t 4.24 -c:v libx264 -crf 17 -c:a aac $D/az_hold.mp4
ffmpeg -y -loglevel error -i $D/fix_god2.mp4 -vf "eq=brightness='if(lt(mod(n,13),2),0.35,0)':eval=frame,crop=iw-24:ih-24:12+8*sin(n*1.7):12+8*cos(n*2.3),scale=1280:704" -c:v libx264 -crf 17 -c:a copy $D/god2_fx.mp4
ffmpeg -y -loglevel error -i $D/kiss2.mp4 -i $D/mk_man.mp4 -i $D/mk_god1.mp4 -i $D/mk_dd.mp4 -i $D/god2_fx.mp4 -i $D/az_hold.mp4 -f lavfi -t 3 -i anullsrc=r=44100:cl=mono -filter_complex "[0:v][6:a][1:v][1:a][2:v][2:a][3:v][3:a][4:v][4:a][5:v][5:a]concat=n=6:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 18 -ar 44100 -ac 1 $D/cut12.mp4
ffmpeg -y -loglevel error -i $D/cut12.mp4 -i vo20/sfx_5.5.wav -i vo20/sfx_19.0.wav -i fx/zap.wav -i music/comic.wav -i music/epic.wav -stream_loop -1 -i $D/mark_loop2s.mov -filter_complex "
[0:a]aresample=44100,volume=0.55,asplit[v1][v2];
[1]aresample=44100,adelay=6200|6200,volume=0.8[s1];[2]aresample=44100,adelay=16400|16400,volume=0.8[s2];
[3]aresample=44100,aloop=loop=2:size=123480,atrim=0:4.7,afade=t=out:st=4.0:d=0.7,adelay=16460|16460,volume=0.45[z];
[4]aresample=44100,atrim=0:6.6,afade=t=in:d=0.5,afade=t=out:st=5.9:d=0.7[ma];
[5]aresample=44100,atrim=0:15.2,afade=t=in:d=0.4,afade=t=out:st=14.4:d=0.8,adelay=6200|6200[mb];
[4]aresample=44100,atrim=8:12.4,asetpts=PTS-STARTPTS,afade=t=in:d=0.4,afade=t=out:st=3.6:d=0.8,adelay=21200|21200[mc];
[ma][mb][mc]amix=3:normalize=0,volume=0.22,aformat=channel_layouts=mono[m];
[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];
[v2][s1][s2][z][md]amix=5:normalize=0,loudnorm=I=-20:TP=-2[o];
[6]scale=64:64,format=rgba,colorchannelmixer=aa=0.7[l];
[0:v][l]overlay=8:6:shortest=1[v]" -map "[v]" -map "[o]" -c:v libx264 -crf 18 -c:a aac -b:a 192k final/park_god_MK_v12.mp4
ffmpeg -y -loglevel error -i final/park_god_MK_v12.mp4 -vf "fps=1,scale=320:-1,tile=9x3" -frames:v 1 $D/v12_sheet.jpg
