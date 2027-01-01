# touchdown from the braking picture: T = start only, E = start and landed picture as the last frame
cd /workspace; until [ -f LTX_DL ] && [ -f LTX_ENV ]; do sleep 2; done
bash clip.sh E 1 73 touch.txt k/f_flare2.jpg 0 1.0 k/f_land.jpg 72 1.0
bash clip.sh T 1 73 touch.txt k/f_flare2.jpg 0 1.0
bash clip.sh E 2 73 touch.txt k/f_flare2.jpg 0 1.0 k/f_land.jpg 72 1.0
bash clip.sh T 2 73 touch.txt k/f_flare2.jpg 0 1.0
echo ALLDONE
