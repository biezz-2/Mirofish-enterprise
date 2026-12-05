import json, re, os, sys, subprocess

REPO = '/home/biezz/Mirofish-enterprise'
SRC = f'{REPO}/frontend/src'

def leaves(d, p=''):
    out = {}
    for k, v in d.items():
        key = f'{p}.{k}' if p else k
        if isinstance(v, dict):
            out.update(leaves(v, key))
        else:
            out[key] = v
    return out

def load(p):
    with open(p, encoding='utf-8') as f:
        return leaves(json.load(f))

root = {l: load(f'{REPO}/locales/{l}.json') for l in ('en', 'zh', 'id')}
fe = {l: load(f'{REPO}/frontend/locales/{l}.json') for l in ('en', 'zh', 'id')}
print('ROOT keys:', {l: len(v) for l, v in root.items()})
print('FRONTEND keys:', {l: len(v) for l, v in fe.items()})
for name, tree in (('root', root), ('frontend', fe)):
    a, b, c = (set(tree[l]) for l in ('en', 'zh', 'id'))
    print(f'{name} parity en/zh/id equal:', a == b == c,
          '| en-only:', sorted(a - b - c), '| zh-only:', sorted(b - a - c), '| id-only:', sorted(c - a - b))
print('root-only:', sorted(set(root['en']) - set(fe['en'])))
print('frontend-only:', sorted(set(fe['en']) - set(root['en'])))

# reachability from main.js
reach = set()
queue = [f'{SRC}/main.js']
seen = set()
while queue:
    f = queue.pop()
    if f in seen or not os.path.exists(f):
        continue
    seen.add(f)
    txt = open(f, encoding='utf-8').read()
    base = os.path.dirname(f)
    for m in re.finditer(r"""(?:from|import)\s*\(?\s*['"]([^'"]+)['"]""", txt):
        spec = m.group(1)
        if not spec.startswith('.'):
            continue
        for cand in (spec, spec + '.js', spec + '.vue', spec + '/index.js'):
            p = os.path.normpath(os.path.join(base, cand))
            if os.path.exists(p) and os.path.isfile(p):
                queue.append(p)
                break
allvue = sorted(os.path.relpath(os.path.join(r, f), SRC)
                for r, _, fs in os.walk(SRC) for f in fs if f.endswith('.vue'))
reach = seen
reachvue = sorted(os.path.relpath(f, SRC) for f in reach if f.endswith('.vue'))
dead = sorted(set(allvue) - set(reachvue))
print(f'VUE total {len(allvue)} | reachable {len(reachvue)} | dead {len(dead)}: {dead}')

# hardcoded strings, reachable files only
EXCL_PATHS = ('POST', 'GET', 'PUT', 'DELETE')
def excl(s):
    if '$t(' in s or ('{{' in s and '}}' in s):
        return True
    if any(p in s for p in EXCL_PATHS):
        return True
    if s.isalpha() and sum(1 for ch in s if ch.isupper()) <= 2:
        return True
    if not re.search(r'[A-Za-z\u4e00-\u9fa5]', s):
        return True
    return False

total, cjk, per = 0, 0, {}
for rel in reachvue:
    p = os.path.join(SRC, rel)
    for i, line in enumerate(open(p, encoding='utf-8').read().split('\n'), 1):
        c = re.sub(r'\$t\([^)]*\)', '', line)
        c = re.sub(r'\{\{.*?\}\}', '', c)
        c = re.sub(r'\([^)]*\?[^)]*:[^)]*\)', '', c)
        c = re.sub(r'[a-zA-Z\-]+=\{', '', c)
        for s in re.findall(r'[A-Za-z\u4e00-\u9fa5\s]{4,50}[A-Za-z\u4e00-\u9fa5]', c):
            s = s.strip()
            if len(s) < 4 or excl(s):
                continue
            total += 1
            if re.search(r'[\u4e00-\u9fa5]', s):
                cjk += 1
            per[rel] = per.get(rel, 0) + 1
print(f'HARDCODED (LOOSE/broad counter — NOT verdict-bearing; authoritative count = .state/tools/i18n_strings.py): total {total} | CJK {cjk} | files {len(per)}')
for f, n in sorted(per.items(), key=lambda x: -x[1])[:8]:
    print(f'  {f}: {n}')

# platform keys referenced by PlatformChooser
pc = f'{SRC}/components/PlatformChooser.vue'
if os.path.exists(pc):
    txt = open(pc, encoding='utf-8').read()
    keys = sorted(set(re.findall(r"\$t\('([^']+)'\)", txt)))
    print('PlatformChooser $t keys:', keys)
    print('  present in frontend en:', {k: k in fe['en'] for k in keys})
