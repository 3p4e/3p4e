#!/usr/bin/env python3
"""One-time YouTube sign-in. Reads a redirect URL or code on stdin, stores the long-term token root-only. Never prints secrets."""
import json,os,sys,urllib.request,urllib.parse
D='/opt/bd_secrets'; C=json.load(open(D+'/youtube_client.json'))['web']
raw=sys.stdin.read().strip()
code=urllib.parse.parse_qs(urllib.parse.urlparse(raw).query).get('code',[raw])[0] if 'code=' in raw else raw
def call(req):
    try: return json.load(urllib.request.urlopen(req,timeout=60))
    except urllib.error.HTTPError as e:
        b=json.load(e); sys.exit('Google refused: %s %s'%(e.code,b.get('error_description') or (b.get('error') if isinstance(b.get('error'),str) else b.get('error',{}).get('message'))))
t=call(urllib.request.Request(C['token_uri'],data=urllib.parse.urlencode({'code':code,'client_id':C['client_id'],'client_secret':C['client_secret'],'redirect_uri':C['redirect_uris'][0],'grant_type':'authorization_code'}).encode()))
if 'refresh_token' not in t: sys.exit('No long-term token returned; sign in again from the link.')
fd=os.open(D+'/youtube_token.json',os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
with os.fdopen(fd,'w') as f: json.dump({'refresh_token':t['refresh_token'],'scope':t.get('scope')},f)
ch=call(urllib.request.Request('https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&mine=true',headers={'Authorization':'Bearer '+t['access_token']}))
print('saved. channel:',[(i['snippet']['title'],i['statistics'].get('videoCount')) for i in ch.get('items',[])],'expires_in_s:',t.get('refresh_token_expires_in'))
