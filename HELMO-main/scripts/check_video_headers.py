import requests

url = 'http://127.0.0.1:5000/api/video/22.mp4'
print('Requesting URL:', url)
try:
    r = requests.head(url, timeout=10)
    print('\nHEAD response status:', r.status_code)
    for k,v in r.headers.items():
        print(f'{k}: {v}')
except Exception as e:
    print('HEAD request failed:', e)

try:
    r2 = requests.get(url, headers={'Range':'bytes=0-1023'}, stream=True, timeout=10)
    print('\nGET with Range status:', r2.status_code)
    for k,v in r2.headers.items():
        print(f'{k}: {v}')
    # read a small chunk
    chunk = next(r2.iter_content(1024), b'')
    print('\nRead bytes:', len(chunk))
except Exception as e:
    print('GET with Range failed:', e)
