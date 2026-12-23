"""Maakt stijl-klaar/omzet.js (ingekort) uit omzet.bron.js. Gebruik: python3 stijl-klaar/bouw-omzet.py"""
import json, pathlib, subprocess
H = pathlib.Path(__file__).resolve().parent
r = json.loads(subprocess.run(['node', 'tools/minify.cjs'], input=json.dumps([{'t': 'js', 'c': (H / 'omzet.bron.js').read_text()}]), capture_output=True, text=True, check=True, cwd=H.parent).stdout)[0]
assert r['ok'], r
(H / 'omzet.js').write_text(r['c'].strip() + '\n'); print((H / 'omzet.js').stat().st_size, 'bytes')
