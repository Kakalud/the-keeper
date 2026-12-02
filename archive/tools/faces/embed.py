"""Copies tools/faces/out/baked.json (from bake2.py) into index.html as BAKED (portraits) and PMETA (face position in each image)."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
B = json.load(open(os.path.join(HERE, 'out', 'baked.json')))
p = os.path.join(ROOT, 'index.html'); s = open(p).read()
i = s.index('const BAKED='); j = s.index(';\n', i)
s = s[:i] + 'const BAKED=' + json.dumps(B['img'], separators=(',', ':')) + s[j:]
meta = {k: {kk: float(vv) for kk, vv in v.items()} for k, v in B['meta'].items()}
i = s.index('const PMETA='); j = s.index(';\n', i)
s = s[:i] + 'const PMETA=' + json.dumps(meta, separators=(',', ':')) + s[j:]
open(p, 'w').write(s); print('embedded', len(B['img']), 'portraits')
