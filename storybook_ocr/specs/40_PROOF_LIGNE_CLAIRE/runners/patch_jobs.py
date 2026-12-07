import json
p='/workspace/v3bundle/jobs.json'
d=json.load(open(p))
winner={'s30':'ming_s30_start.png','s31':'ming_s31_start.png','s32':'ming_s32_start.png','s33':'ming_s33_start.png','s34':'hidream_s34_start.png'}
for j in d['jobs']:
    shot=j['id'].split('_')[0]
    j['start']=winner[shot]
json.dump(d,open(p,'w'),ensure_ascii=False,indent=1)
print('starts:',[(j['id'],j['start']) for j in d['jobs']])
