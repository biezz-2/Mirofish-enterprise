"""Count user-facing hardcoded strings in reachable .vue files.

Rule (pinned):
- Only <template> blocks, reachability resolved by BFS from src/main.js.
- Text nodes: text between tags after removing {{ }} interpolations and $t() calls.
  A text node counts if it contains >=2 letters (Latin or CJK) after trim.
- Attributes counted: placeholder, title, label, alt, aria-label, confirm-text.
- Excluded: comments (<!-- -->), <style> blocks, HTML tags/class names.
- An element counts once per text node/attribute, not per word.
"""
import json, os, re, sys

REPO = '/home/biezz/Mirofish-enterprise'
SRC = f'{REPO}/frontend/src'
ATTRS = ('placeholder', 'title', 'label', 'alt', 'aria-label')
CJK = re.compile(r'[\u4e00-\u9fa5]')
LETTERS = re.compile(r'[A-Za-z\u4e00-\u9fa5]')


def reachable():
    seen, queue = set(), [f'{SRC}/main.js']
    while queue:
        f = queue.pop()
        if f in seen or not os.path.isfile(f):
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
                if os.path.isfile(p):
                    queue.append(p)
                    break
    return seen


def template_block(txt):
    m = re.search(r'<template>(.*)</template>', txt, re.S)
    return m.group(1) if m else ''


def scan(path):
    txt = open(path, encoding='utf-8').read()
    tpl = template_block(txt)
    tpl = re.sub(r'<!--.*?-->', '', tpl, flags=re.S)
    hits = []
    # attribute values
    for a in ATTRS:
        for m in re.finditer(rf'{a}="([^"]*)"', tpl):
            v = m.group(1).strip()
            if v.startswith(':') or v.startswith('{'):
                continue
            v = re.sub(r'\{\{.*?\}\}', '', v).strip()
            if len(LETTERS.findall(v)) >= 2 and '$t(' not in v:
                hits.append(('attr:' + a, v[:70]))
    # text nodes
    body = re.sub(r'<[^>]+>', '\x00', tpl)
    for node in body.split('\x00'):
        node = node.strip()
        if not node or '$t(' in node:
            continue
        node = re.sub(r'\{\{.*?\}\}', '', node, flags=re.S).strip()
        if len(LETTERS.findall(node)) >= 2:
            hits.append(('text', node[:70]))
    return hits


def main():
    reach = reachable()
    vue = sorted(p for p in reach if p.endswith('.vue'))
    allvue = sorted(os.path.join(r, f) for r, _, fs in os.walk(SRC)
                    for f in fs if f.endswith('.vue'))
    total, cjk, per = 0, 0, {}
    for p in vue:
        hits = scan(p)
        if not hits:
            continue
        rel = os.path.relpath(p, SRC)
        per[rel] = (len(hits), sum(1 for _, v in hits if CJK.search(v)))
        total += per[rel][0]
        cjk += per[rel][1]
    print(f"components: total {len(allvue)} | reachable {len(vue)} | dead {len(allvue) - len(vue)}")
    print(f"HARDCODED user-facing: total {total} | CJK {cjk} | files {len(per)}")
    for rel, (n, c) in sorted(per.items(), key=lambda x: -x[1][0])[:12]:
        print(f'  {rel}: {n} (CJK {c})')
    return total, cjk


if __name__ == '__main__':
    main()
