import requests
import json
import time

base = 'http://127.0.0.1:5000'
video_path = 'data/uploads/22.mp4'

print('Posting video to /api/detect-video...')
with open(video_path, 'rb') as f:
    files = {'video': ('22.mp4', f, 'video/mp4')}
    try:
        r = requests.post(f'{base}/api/detect-video', files=files, timeout=120)
    except Exception as e:
        print('POST error:', e)
        raise

print('\nPOST status:', r.status_code)
try:
    j = r.json()
    print('POST JSON response:')
    print(json.dumps(j, indent=2, default=str))
except Exception as e:
    print('Failed to parse JSON:', e)
    print(r.text)
    j = None

# If annotated_video_url present, fetch headers
if j and j.get('annotated_video_url'):
    url = j['annotated_video_url']
    print('\nWaiting 0.5s to allow server to settle...')
    time.sleep(0.5)
    print(f'Requesting HEAD {url}')
    try:
        h = requests.head(url, timeout=10)
        print('HEAD status:', h.status_code)
        print('\nHEAD headers:')
        for k,v in h.headers.items():
            print(f'{k}: {v}')
    except Exception as e:
        print('HEAD error:', e)

    print('\nRequesting GET with Range: bytes=0-1023')
    try:
        g = requests.get(url, headers={'Range':'bytes=0-1023'}, stream=True, timeout=10)
        print('GET status:', g.status_code)
        print('\nGET headers:')
        for k,v in g.headers.items():
            print(f'{k}: {v}')
        chunk = next(g.iter_content(1024), b'')
        print('\nRead bytes:', len(chunk))
    except Exception as e:
        print('GET error:', e)
else:
    print('No annotated_video_url in response')
