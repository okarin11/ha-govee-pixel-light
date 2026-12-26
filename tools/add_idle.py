"""Add pictures to the light's idle rotation. Usage: add_idle.py webhook-url seconds file..."""
import base64, json, os, sys, time, urllib.request
url, seconds = sys.argv[1], int(sys.argv[2])
for f in sys.argv[3:]:
    body = json.dumps({'name': os.path.splitext(os.path.basename(f))[0], 'duration': seconds, 'image': base64.b64encode(open(f, 'rb').read()).decode()}).encode()
    r = urllib.request.urlopen(urllib.request.Request(url, body, {'Content-Type': 'application/json'}), timeout=10)
    print(os.path.basename(f), len(body), r.status); time.sleep(0.5)
