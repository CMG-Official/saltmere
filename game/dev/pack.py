"""Packs the binary exports as compressed text (data/<name>.b64.json), because some hosts only serve web file types to visitors.
Run after world/export.py:  ~/tools/venv/bin/python dev/pack.py"""
import base64, gzip, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data')
for name in ('kit.bin.gz', 'height.bin', 'dry.bin', 'people.glb'):
    raw = open(os.path.join(D, name), 'rb').read()
    z = raw if raw[:2] == b'\x1f\x8b' else gzip.compress(raw, 9)
    out = os.path.join(D, name.split('.')[0] + '.b64.json')
    open(out, 'w').write('"' + base64.b64encode(z).decode() + '"')
    print(name, len(raw), '->', os.path.getsize(out))
