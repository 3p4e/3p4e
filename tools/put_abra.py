#!/usr/bin/env python3
"""PUT a local file to KVM4 via the kvm4-runner /file/write (b64, overwrite)."""
import json, urllib.request, base64, sys, time

R = 'https://runner.srv1231216.hstgr.cloud'
T = '4a538272ede0666b23aa0805b8ad2d1d428db08af691dc0a'

def post(ep, obj, timeout=180):
    req = urllib.request.Request(R + ep, data=json.dumps(obj).encode(),
        headers={'Authorization': 'Bearer ' + T, 'Content-Type': 'application/json'})
    return urllib.request.urlopen(req, timeout=timeout).read()

path = sys.argv[1]
data = open(path, 'rb').read()
b64 = base64.b64encode(data).decode()
r = None
for attempt in range(4):
    try:
        r = json.loads(post('/file/write', {'path': '/tmp/' + path.split('/')[-1], 'content_b64': b64}))
        break
    except Exception as e:
        print('retry', e, flush=True); time.sleep(2)
print('PUT', path, len(data), '->', r, flush=True)