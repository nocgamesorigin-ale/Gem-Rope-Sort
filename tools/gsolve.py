"""Bộ giải Gem Rope Sort theo luật bản HTML (tập con nước đi: chỉ dời khúc cùng màu ở đầu dưới).
Mỗi dây: pot, gems (đỉnh->đáy, +10 = ẩn), lock ('n',k)|('c',color)|None, link (chỉ số dây gốc) , wait.
Tìm được lời giải với tập con nước đi => chơi thật cũng giải được."""
import heapq, itertools

def reveal(g):
    if g and g[-1] > 10:
        g = g[:-1] + (g[-1] - 10,)
    return g

class Lv:
    def __init__(s, S, cap, lines, slots):
        s.S, s.cap, s.slots = S, cap, slots
        s.lines = lines  # list of dict pot,g,f1,f2
        s.total = sum(1 for l in lines if l['pot'])
        s.full = False

def init_state(lv):
    def mk(i):
        l = lv.lines[i]
        lock = ('n', l['f2']) if l['f1'] == 1 else ('c', l['f2']) if l['f1'] == 2 else None
        link = l['f2'] if l['f1'] == 3 else -1
        return (i, l['pot'], tuple(l['g']), lock, link, False)
    vis = tuple(mk(i) for i in range(min(lv.S, len(lv.lines))))
    return settle(lv, (vis, lv.S, (), 0), mk)

def settle(lv, st, mk=None):
    vis, q, sto, p = st
    vis = list(vis)
    if mk is None:
        mk = lv._mk
    ch = True
    while ch:
        ch = False
        for j, L in enumerate(vis):
            i, pot, g, lock, link, wait = L
            if not pot or lock or wait or len(g) != lv.cap or any(x % 10 != pot for x in g):
                continue
            g = tuple(x % 10 if x > 10 else x for x in g)
            done = [j]
            if link >= 0:
                pj = next((k for k, M in enumerate(vis) if M[0] == link), None)
                if pj is not None and vis[pj][5]:
                    done.append(pj)
                else:
                    vis[j] = (i, pot, g, lock, link, True); ch = True; break
            pots = [vis[k][1] for k in done]
            for k in sorted(done, reverse=True):
                vis.pop(k)
            nnew = 0
            for pt in pots:
                for k, M in enumerate(vis):
                    lk = M[3]
                    if not lk:
                        continue
                    if lk[0] == 'n':
                        n = lk[1] - 1
                        nl = None if n <= 0 else ('n', n)
                    else:
                        nl = None if lk[1] == pt else lk
                    if nl != lk:
                        g2 = reveal(M[2]) if nl is None else M[2]
                        vis[k] = (M[0], M[1], g2, nl, M[4], M[5])
            for pt in pots:   # như game: mở khoá trước, rồi dây trong hàng chờ mới vào
                p += 1
                if q < len(lv.lines):
                    vis.append(mk(q)); q += 1
            ch = True
            break
    return (tuple(vis), q, sto, p)

def run_of(g):
    e = g[-1]
    if e > 10:
        return 0
    n = 1
    for x in reversed(g[:-1]):
        if x != e:
            break
        n += 1
    return n

def moves(lv, st):
    vis, q, sto, p = st
    cap = lv.cap
    free = lv.slots - len(sto)
    for a, A in enumerate(vis):
        if A[3] or A[5] or not A[2]:
            continue
        g = A[2]; e = g[-1]; r = run_of(g)
        if not r:
            continue
        for b, B in enumerate(vis):
            if b == a or B[3] or B[5]:
                continue
            h = B[2]; sp = cap - len(h)
            if sp <= 0 or (h and h[-1] != e):
                continue
            if not h and len(g) == r and A[1] in (0, B[1]):
                continue  # dời nguyên dây sang dây trống: vô ích
            k = min(r, sp)
            yield ('LL', a, b, k)
        if free > 0:
            yield ('LS', a, min(r, free))
        if lv.full:  # chuỗi nhiều màu: cầm từ đốt i, kéo cả phần bên dưới
            for i in range(len(g) - r - 1, -1, -1):
                chn = g[i:]; k = len(chn); top = chn[0]
                if top > 10: continue
                hid = any(x > 10 for x in chn)
                for b, B in enumerate(vis):
                    if b == a or B[3] or B[5]: continue
                    hh = B[2]
                    if cap - len(hh) < k: continue
                    if hh and (hid or hh[-1] != top): continue
                    if not hh and i == 0: continue
                    yield ('LM', a, b, i)
                if k <= free and not hid:
                    yield ('LMS', a, i)
    for x in set(sto):
        for b, B in enumerate(vis):
            if B[3] or B[5]:
                continue
            h = B[2]
            if len(h) < cap and (not h or h[-1] == x):
                yield ('SL', x, b)

def apply(lv, st, m):
    vis, q, sto, p = st
    vis = list(vis)
    if m[0] == 'LL':
        _, a, b, k = m
        A, B = vis[a], vis[b]
        e = A[2][-1]
        vis[a] = A[:2] + (reveal(A[2][:-k]),) + A[3:]
        vis[b] = B[:2] + (B[2] + (e,) * k,) + B[3:]
    elif m[0] == 'LM':
        _, a, b, i = m
        A, B = vis[a], vis[b]
        chn = A[2][i:]
        vis[a] = A[:2] + (reveal(A[2][:i]),) + A[3:]
        vis[b] = B[:2] + (reveal(B[2] + chn),) + B[3:]
    elif m[0] == 'LMS':
        _, a, i = m
        A = vis[a]; chn = A[2][i:]
        vis[a] = A[:2] + (reveal(A[2][:i]),) + A[3:]
        sto = tuple(sorted(sto + chn))
    elif m[0] == 'LS':
        _, a, k = m
        A = vis[a]; e = A[2][-1]
        vis[a] = A[:2] + (reveal(A[2][:-k]),) + A[3:]
        sto = tuple(sorted(sto + (e,) * k))
    else:
        _, x, b = m
        B = vis[b]; s2 = list(sto); s2.remove(x); sto = tuple(s2)
        vis[b] = B[:2] + (B[2] + (x,),) + B[3:]
    return settle(lv, (tuple(vis), q, sto, p))

def key(st):
    vis, q, sto, p = st
    return (tuple(sorted((v[1], v[2], v[3] or (), v[4], v[5]) for v in vis)), q, sto)

def h(lv, st):
    vis, q, sto, p = st
    bad = 0
    for v in vis:
        g = v[2]; k = 0
        while k < len(g) and g[k] % 10 == v[1] and v[1]:
            k += 1
        bad += len(g) - k
    return -p * 40 + bad + len(sto) * 2

def solve(lv, limit=60000):
    def mk(i):
        l = lv.lines[i]
        lock = ('n', l['f2']) if l['f1'] == 1 else ('c', l['f2']) if l['f1'] == 2 else None
        link = l['f2'] if l['f1'] == 3 else -1
        return (i, l['pot'], tuple(l['g']), lock, link, False)
    lv._mk = mk
    s0 = init_state(lv)
    cnt = itertools.count()
    heap = [(h(lv, s0), next(cnt), s0, 0, None)]
    parent = {key(s0): (None, None)}
    n = 0
    while heap and n < limit:
        f, _, s, d, _ = heapq.heappop(heap)
        n += 1
        if s[3] >= lv.total:
            path = []; k = key(s)
            while parent[k][0] is not None:
                pk, m = parent[k]; path.append(m); k = pk
            return n, path[::-1]
        ks = key(s)
        for m in moves(lv, s):
            ns = apply(lv, s, m)
            kk = key(ns)
            if kk in parent:
                continue
            parent[kk] = (ks, m)
            heapq.heappush(heap, (h(lv, ns) + (d + 1) * 0.6, next(cnt), ns, d + 1, None))
    return n, None
