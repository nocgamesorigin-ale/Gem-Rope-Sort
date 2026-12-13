import json, glob
res = {}
for x in open('gen2_parts.jsonl'):
    d = json.loads(x); res[d['id']] = d
assert sorted(res) == list(range(1, 101)), (len(res), sorted(set(range(1, 101)) - set(res)))
L = {l['id']: l for l in json.load(open('lv0.json'))}
out = []
bad = 0
for i in range(1, 101):
    lv = L[i]; cap = lv['cap']
    need = {}
    for l in lv['lines']:
        if l['pot']: need[l['pot']] = need.get(l['pot'], 0) + cap
    vs = []
    for v in res[i]['vars']:
        if not v['nodes']: bad += 1; continue
        have = {}
        for ln, o in zip(v['lines'], lv['lines']):
            assert ln[0] == o['pot'] and len(ln[1]) == len(o['g'])
            assert [x > 10 for x in ln[1]] == [a for c, a in o['g']]   # gem ẩn giữ đúng vị trí
            for x in ln[1]: c = x - 10 if x > 10 else x; have[c] = have.get(c, 0) + 1
        assert have == need, (i, have, need)   # đúng số gem mỗi màu, không dư
        vs.append(v['lines'])
    out.append(vs)
print('levels', len(out), 'variants', sum(map(len, out)), 'dropped', bad,
      'avg changed', round(sum(v['changed'] for r in res.values() for v in r['vars']) / sum(len(r['vars']) for r in res.values()), 2))
open('/Volumes/SSD_Luu_Tru/Game NOC/gem-sort/variants.js', 'w').write(
    '// Biến thể màu cho 100 màn: giữ bố cục gốc (dây, rương, độ dài, gem ẩn, khoá, liên kết, hàng chờ), đổi chỗ ~60% gem.\n'
    '// Mỗi biến thể đã được bộ giải chứng minh thắng được chỉ với ô tạm mở sẵn, không đạo cụ; số gem mỗi màu = sức chứa x số rương.\n'
    'window.GS_VARIANTS=' + json.dumps(out, separators=(',', ':')) + ';\n')
