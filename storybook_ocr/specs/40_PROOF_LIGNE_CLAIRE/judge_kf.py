import base64, json, urllib.request, os, random
KEY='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'; MODEL='nvidia/nemotron-3.5-super-vl-120b-a12b'
PROMPT="""You are judging a children's-book keyframe for a 40-film storybook corpus (audience 4-6). Intended style: Ligne Claire European cartoon (clear uniform ink outlines, flat color fills, no hatching, Tintin/Asterix tradition), scene: a golden-brown eagle lifting a young prince (blue cloak, light golden armor) at dusk.
Return ONLY a JSON object:
- ligne_claire_adherence: 1-5 (uniform outlines + flat fills present?)
- child_warmth: 1-5 (safe, warm, appealing for 4-6)
- anatomy_ok: 1-5 (5=clean anatomy/hands/wings, 1=major defects)
- defects: short string (empty if none)
- ltx_animation_potential: 1-5 (clean forms that survive AI video motion)
- overall: 1-5"""
def ask(path):
    b64=base64.b64encode(open(path,'rb').read()).decode()
    body=json.dumps({'model':MODEL,'messages':[{'role':'user','content':[{'type':'text','text':PROMPT},{'type':'image_url','image_url':{'url':f'data:image/png;base64,{b64}'}}]}],'max_tokens':2048,'temperature':0.1}).encode()
    req=urllib.request.Request('https://integrate.api.nvidia.com/v1/chat/completions',data=body,headers={'Authorization':f'Bearer {KEY}','Content-Type':'application/json'})
    r=json.load(urllib.request.urlopen(req,timeout=300))
    txt=r['choices'][0]['message']['content'] or ''
    import re; m=re.search(r'\{[^{}]*\}',txt,re.S)
    return json.loads(m.group(0)) if m else {'parse_error':txt[:200]}
results={}
for shot in ['s30','s31','s32','s33','s34']:
    pair=[('o1',f'kf/o1/{shot}_start.png'),('ming',f'kf/ming/{shot}_start.png')]
    random.shuffle(pair)  # blind order
    for tag,path in pair:
        try: results[f'{shot}/{tag}']=ask(path); print(shot,tag,results[f'{shot}/{tag}'],flush=True)
        except Exception as e: results[f'{shot}/{tag}']={'error':str(e)[:150]}; print(shot,tag,'ERR',str(e)[:100],flush=True)
json.dump(results,open('kf_judge.json','w'),indent=1)
o=[sum(v['overall'] for k,v in results.items() if '/o1' in k and 'overall' in v)/5, sum(v['overall'] for k,v in results.items() if '/ming' in k and 'overall' in v)/5]
print(f'\nMEAN overall: o1={o[0]:.2f} ming={o[1]:.2f}')
