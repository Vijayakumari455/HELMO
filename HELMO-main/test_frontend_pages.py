import requests

BASE = 'http://127.0.0.1:8000'
pages = ['index.html','citizen-login.html','citizen-register.html','citizen-dashboard.html','officer-login.html','officer-register.html','officer-dashboard.html']

for p in pages:
    url = BASE + '/' + p
    try:
        r = requests.get(url, timeout=5)
        ok = r.status_code == 200
        scripts = ['assets/js/app.js' in r.text, 'assets/js/citizen-auth.js' in r.text or 'assets/js/officer-auth.js' in r.text or 'assets/js/citizen-dashboard.js' in r.text]
        print(f"{p}: {r.status_code} {'OK' if ok else 'FAIL'} | scripts found: {scripts}")
    except Exception as e:
        print(f"{p}: ERROR - {e}")
