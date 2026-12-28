from pathlib import Path
import json
import subprocess
from app import app

c = app.test_client()
page = c.get('/')
assert page.status_code == 200
assert page.data == Path('Yuan-Valley.html').read_bytes()
payload = json.loads(subprocess.check_output(['node', 'check.cjs', 'trace']))
resp = c.post('/verify', json=payload)
assert resp.status_code == 200 and resp.json['n'] == len(payload) and len(payload) > 0
print(f"Reconstructed {len(payload)} decisions. Max absolute difference {resp.json['max_error']:.3g}.")
payload[0]['p'][0] += 0.1
assert c.post('/verify', json=payload).status_code == 400
assert c.post('/verify', json=[{}]).status_code == 400
print("Altered score and malformed observation rejected.")
