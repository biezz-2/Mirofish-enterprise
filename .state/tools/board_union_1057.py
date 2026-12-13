import json, sys

ws = '/home/biezz/.state/board/audit-board-mirofish-i18n-cron.json'
rp = '/home/biezz/Mirofish-enterprise/.state/board/audit-board-mirofish-i18n-cron.json'

def load(p):
    j = json.load(open(p))
    return j, j.get('board', j)

def ids(p):
    _, b = load(p)
    return {c.get('card_id') for c in b.get('cards', [])}

a, b = ids(ws), ids(rp)
print('ws', len(a), 'repo', len(b))
print('repo-only', sorted(b - a))
print('ws-only', sorted(a - b))

# union: keep workspace board as base, append repo-only cards
jw, bw = load(ws)
jr, br = load(rp)
seen = {c.get('card_id') for c in bw.get('cards', [])}
added = []
for c in br.get('cards', []):
    if c.get('card_id') not in seen:
        bw.setdefault('cards', []).append(c)
        added.append(c.get('card_id'))
print('merged repo-only cards:', added)
print('total cards after union:', len(bw['cards']))
json.dump(jw, open(ws, 'w'), indent=2, ensure_ascii=False)
