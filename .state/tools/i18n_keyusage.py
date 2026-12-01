import json, os, re

REPO = '/home/biezz/Mirofish-enterprise'


def leaves(d, p=''):
    o = {}
    for k, v in d.items():
        key = f'{p}.{k}' if p else k
        if isinstance(v, dict):
            o.update(leaves(v, key))
        else:
            o[key] = v
    return o


keys = set(leaves(json.load(open(f'{REPO}/locales/en.json'))))
used = set()
for r, _, fs in os.walk(f'{REPO}/frontend/src'):
    for f in fs:
        if f.endswith(('.vue', '.js')):
            t = open(os.path.join(r, f), encoding='utf-8').read()
            used |= set(re.findall(r"""\$?t\(\s*['"]([A-Za-z0-9_.\-]+)['"]""", t))
print('locale keys:', len(keys), '| referenced exact:', len(used & keys),
      '| unreferenced:', len(keys - used))
print('unreferenced sample:', sorted(keys - used)[:10])
print('referenced-missing sample:', sorted(used - keys)[:10])
