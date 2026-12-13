"""Biến thể màn: giữ nguyên bố cục gốc (dây, rương, độ dài, vị trí gem ẩn, khoá, liên kết, hàng chờ, ô tạm, số gem mỗi màu),
đổi chỗ ngẫu nhiên từng cặp gem khác màu; sau mỗi đợt đổi, bộ giải phải chứng minh màn vẫn thắng được (chỉ dùng ô tạm mở sẵn,
không đạo cụ), nếu không thì hoàn tác đợt đó. Mục tiêu đổi màu >= ~60% số gem."""
import json, random, sys, time
from gsolve import Lv, solve

ST = json.load(open('storage.json'))
L = json.load(open('lv0.json'))
NV = int(sys.argv[1]) if len(sys.argv) > 1 else 3
only = set(map(int, sys.argv[2:]))

def base(lv):
    return [dict(pot=l['pot'], g=[c + 10 if a else c for c, a in l['g']], f1=l['f1'], f2=l['f2']) for l in lv['lines']]

def ok(lv, lines):
    slots = min(4, ST['def'] + ST['lv'].get(str(lv['id']), 0))
    cap = lv['cap']
    if any(l['pot'] and len(l['g']) == cap and all(x % 10 == l['pot'] for x in l['g']) for l in lines):
        return None
    v = Lv(lv['S'], cap, lines, slots); v.full = False
    n, p = solve(v, 6000)
    if p: return n, len(p)
    v.full = True
    n2, p2 = solve(v, 2500)
    return (n + n2, len(p2)) if p2 else None

def variant(lv, seed):
    rng = random.Random(seed)
    cur = base(lv)
    pos = [(i, k) for i, l in enumerate(cur) for k in range(len(l['g']))]
    orig = [cur[i]['g'][k] % 10 if cur[i]['g'][k] > 10 else cur[i]['g'][k] for i, k in pos]
    col = lambda i, k: cur[i]['g'][k] - 10 if cur[i]['g'][k] > 10 else cur[i]['g'][k]
    def setc(i, k, c):
        cur[i]['g'][k] = c + 10 if cur[i]['g'][k] > 10 else c
    last = ok(lv, cur)
    for _ in range(70):
        changed = sum(1 for j, (i, k) in enumerate(pos) if col(i, k) != orig[j])
        if changed >= 0.62 * len(pos): break
        batch = []
        for _ in range(3):
            a, b = rng.sample(pos, 2)
            if col(*a) == col(*b): continue
            ca, cb = col(*a), col(*b); setc(*a, cb); setc(*b, ca); batch.append((a, b, ca, cb))
        if not batch: continue
        r = ok(lv, cur)
        if r: last = r
        else:
            for a, b, ca, cb in reversed(batch): setc(*a, ca); setc(*b, cb)
    changed = sum(1 for j, (i, k) in enumerate(pos) if col(i, k) != orig[j])
    return dict(lines=[[l['pot'], list(l['g'])] + ([l['f1'], l['f2']] if l['f1'] else []) for l in cur],
                changed=round(changed / len(pos), 2), nodes=last and last[0], steps=last and last[1])

import os
DONE_IDS = {json.loads(x)['id'] for x in open('gen2_parts.jsonl')} if os.path.exists('gen2_parts.jsonl') else set()
res = {}
t0 = time.time()
for lv in L:
    if only and lv['id'] not in only: continue
    if lv['id'] in DONE_IDS: continue
    o = ok(lv, base(lv))
    vs = [variant(lv, lv['id'] * 100 + s) for s in range(NV)]
    res[lv['id']] = dict(orig=o, vars=vs)
    with open('gen2_parts.jsonl', 'a') as fp: fp.write(json.dumps({'id': lv['id'], 'orig': o, 'vars': vs}) + '\n')
    print(lv['id'], 'orig', o, '| changed', [v['changed'] for v in vs], 'nodes', [v['nodes'] for v in vs], round(time.time() - t0), flush=True)
print('DONE')
