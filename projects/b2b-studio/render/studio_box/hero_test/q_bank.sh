# bank: the owner's banked-turn picture as start (B) or in the middle of the shot (M). pass: keyframe 2, one beat and the dive (P)
cd /workspace; until [ -f LTX_DL ] && [ -f LTX_ENV ]; do sleep 2; done
bash clip.sh M 1 97 bank.txt k/bank.jpg 40 1.0
bash clip.sh B 1 97 bank.txt k/bank.jpg 0 1.0
bash clip.sh P 1 73 pass.txt k/swoop.jpg 0 1.0
bash clip.sh M 2 97 bank.txt k/bank.jpg 40 1.0
bash clip.sh B 2 97 bank.txt k/bank.jpg 0 1.0
bash clip.sh P 2 73 pass.txt k/swoop.jpg 0 1.0
echo ALLDONE
