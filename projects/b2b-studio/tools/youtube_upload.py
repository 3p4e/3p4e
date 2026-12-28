#!/usr/bin/env python3
"""Upload films as private and give each its own playlist. Reads a JSON job list; safe to re-run (state file). Secrets stay on the server."""
import json,sys,os,urllib.request,urllib.parse,time
D='/opt/bd_secrets'; C=json.load(open(D+'/youtube_client.json'))['web']; T=json.load(open(D+'/youtube_token.json'))
def http(url,data=None,headers={},method=None):
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,data=data,headers=headers,method=method),timeout=600)
        b=r.read(); return r.headers,(json.loads(b) if b else {})
    except urllib.error.HTTPError as e:
        sys.exit('API error %s: %s'%(e.code,e.read().decode()[:400]))
tok=http(C['token_uri'],urllib.parse.urlencode({'client_id':C['client_id'],'client_secret':C['client_secret'],'refresh_token':T['refresh_token'],'grant_type':'refresh_token'}).encode())[1]['access_token']
A={'Authorization':'Bearer '+tok}; J=dict(A,**{'Content-Type':'application/json; charset=UTF-8'}); API='https://www.googleapis.com/youtube/v3/'
def get(path,**q): return http(API+path+'?'+urllib.parse.urlencode(q),headers=A)[1]
def post(path,part,body): return http(API+path+'?part='+part,json.dumps(body).encode(),J)[1]
up=get('channels',part='contentDetails',mine='true')['items'][0]['contentDetails']['relatedPlaylists']['uploads']
have={i['snippet']['title']:i['snippet']['resourceId']['videoId'] for i in get('playlistItems',part='snippet',playlistId=up,maxResults=50).get('items',[])}
lists={i['snippet']['title']:i['id'] for i in get('playlists',part='snippet',mine='true',maxResults=50).get('items',[])}
state_f='/opt/bd_work/yt_state.json'; S=json.load(open(state_f)) if os.path.exists(state_f) else {}
print('on channel before:',len(have),'videos,',len(lists),'playlists')
for j in json.load(open(sys.argv[1])):
    s=S.setdefault(j['file'],{})
    if 'video' not in s:
        if j['title'] in have: s['video']=have[j['title']]
        else:
            f=open(j['file'],'rb').read()
            meta={'snippet':{'title':j['title'],'description':j['description'],'tags':j['tags'],'categoryId':'28','defaultLanguage':'en'},
                  'status':{'privacyStatus':'private','selfDeclaredMadeForKids':False,'containsSyntheticMedia':True}}
            h,_=http('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',json.dumps(meta).encode(),
                     dict(J,**{'X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(len(f))}))
            s['video']=http(h['Location'],f,{'Content-Type':'video/mp4','Authorization':'Bearer '+tok},'PUT')[1]['id']
        json.dump(S,open(state_f,'w'))
    if 'playlist' not in s:
        s['playlist']=lists.get(j['playlist']) or post('playlists','snippet,status',{'snippet':{'title':j['playlist'],'description':j['playlist_description']},'status':{'privacyStatus':'private'}})['id']
        json.dump(S,open(state_f,'w'))
    if not s.get('added'):
        post('playlistItems','snippet',{'snippet':{'playlistId':s['playlist'],'resourceId':{'kind':'youtube#video','videoId':s['video']}}}); s['added']=True; json.dump(S,open(state_f,'w'))
    time.sleep(5)
    v=get('videos',part='snippet,status,processingDetails',id=s['video'])['items'][0]
    n=get('playlistItems',part='id',playlistId=s['playlist']).get('pageInfo',{}).get('totalResults')
    print(v['snippet']['title'],'| https://youtu.be/'+s['video'],'|',v['status']['privacyStatus'],v['status']['uploadStatus'],v['status'].get('rejectionReason',''),'| link in description:','bigdogma.tech' in v['snippet']['description'],'| playlist items',n)
