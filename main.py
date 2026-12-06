import json, math, os, glob

def med(a):
    a = sorted(a); n = len(a)
    return a[n//2] if n % 2 else 0.5*(a[n//2-1]+a[n//2])

def pct(a, q):
    a = sorted(a); return a[int(q*(len(a)-1))]

def thm(a):
    a = sorted(a)
    return med(a[len(a)//2:])

def smc(t, ya, W, tcap):
    o = []
    na = len(ya)
    for i in range(na):
        w = [ya[j] for j in range(max(0, i-W), min(na, i+W+1)) if abs(t[j]-t[i]) <= tcap]
        o.append(thm(w))
    return o

def smt(t, ya, W, tcap):
    o = []
    na = len(ya)
    for i in range(na):
        w = [ya[j] for j in range(max(0, i-W), i+1) if abs(t[j]-t[i]) <= tcap]
        o.append(thm(w))
    return o

def solve(t, v):
    n = len(t)
    y = [math.log10(x) for x in v]
    order = sorted(range(n), key=lambda i: y[i])
    ys = [y[i] for i in order]
    bg, bk = 0.0, -1
    for k in range(1, n-1):
        g = ys[k+1]-ys[k]
        if g > bg: bg, bk = g, k
    fl = [False]*n
    if bg >= 0.3 and bk >= 1:
        bot = ys[:bk+1]; top = ys[bk+1:]
        if len(top) >= 4 and bot[-1] <= med(top) - 0.3:
            cut = None
            for k2 in range(1, len(bot)-1):
                if bot[k2+1]-bot[k2] >= 0.3 and bot[k2] <= med(top) - 0.3:
                    cut = k2
            ku = False
            if cut is not None:
                ut = [t[i] for i in order[cut+1:bk+1]]
                tt = [t[i] for i in order[bk+1:]]
                if len(ut) >= 2 and max(ut) < min(tt):
                    ku = True
            fi = list(range(0, cut+1)) if ku else list(range(0, bk+1))
            bt = [t[i] for i in order[:fi[-1]+1]] if fi else []
            at = [t[i] for i in order[bk+1:]]
            ip = bt and max(bt) < min(at)
            if not (ip and len(at) >= 15 and max(at)-min(at) >= 14):
                for ii in fi:
                    fl[order[ii]] = True
    ta = [t[i] for i in range(n) if not fl[i]]
    ya = [y[i] for i in range(n) if not fl[i]]
    na = len(ta)
    if na < 15 or ta[-1]-ta[0] < 14:
        return ("insufficient_data", None)
    Lr = smc(ta, ya, 8, 10.0)
    Lrt = smt(ta, ya, 4, 10.0)
    dr = [False]*na
    for i in range(na):
        pv = [ya[j] for j in range(max(0, i-12), i) if 1.0 <= ta[i]-ta[j] <= 7.0]
        nx = [ya[j] for j in range(i+1, min(na, i+13)) if 1.0 <= ta[j]-ta[i] <= 7.0]
        if len(pv) >= 3 and len(nx) >= 3:
            if (ya[i]-med(pv) > 0.08 and ya[i]-med(nx) > 0.08) or (med(pv)-ya[i] > 0.08 and med(nx)-ya[i] > 0.08):
                dr[i] = True
    if sum(dr) >= 0.20*na:
        dr = [False]*na
    ci = [i for i in range(na) if not dr[i]]
    tc = [ta[i] for i in ci]; yc = [ya[i] for i in ci]
    L = smc(tc, yc, 8, 10.0)
    T = smt(tc, yc, 4, 10.0)
    nc = len(tc)
    stp = max(1, nc//200)
    X = tc[::stp]; YT = T[::stp]; YL = L[::stp]
    m = len(X)
    def pref(a):
        p = [0.0]
        for e in a: p.append(p[-1]+e)
        return p
    Px = pref(X); Pxx = pref([x*x for x in X]); Py = pref(YL); Pxy = pref([a*b for a, b in zip(X, YL)]); Pyy = pref([a*a for a in YL])
    def sse(a, b):
        c = b-a
        if c < 2: return 0.0
        sx = Px[b]-Px[a]; sxx = Pxx[b]-Pxx[a]; sy = Py[b]-Py[a]; sxy = Pxy[b]-Pxy[a]; syy = Pyy[b]-Pyy[a]
        dn = c*sxx-sx*sx
        if dn <= 1e-12: return syy-sy*sy/c
        b1 = (c*sxy-sx*sy)/dn; b0 = (sy-b1*sx)/c
        return max(syy-b0*sy-b1*sxy, 0.0)
    ml = max(3, m//10)
    be = (1e18, None)
    for j in range(ml, m-2*ml+1):
        e1 = sse(0, j)
        for k in range(j+ml, m-ml+1):
            e = e1+sse(j, k)+sse(k, m)
            if e < be[0]: be = (e, (j, k))
    (j, k) = be[1] if be[1] is not None else (ml, max(ml+1, m-ml))
    span = X[-1]-X[0]
    Ls = pct(YL[:j+1], 0.4)
    l25 = next(i for i in range(m) if X[i] >= X[-1]-0.25*span)
    Le = pct(YL[l25:], 0.25)
    df = sorted(abs(YL[i+1]-YL[i]) for i in range(m-1))
    sc = max(1.4826*df[len(df)//2]/math.sqrt(2) if df else 0.01, 0.004)
    R = Le-Ls
    pk = max(Lr); pi = Lr.index(pk)
    Pex = pk-max(Ls, Le)
    if Pex > max(0.12, 5*sc) and abs(R) < max(0.12, 3*sc) and 0 < pi < len(Lr)-1:
        th = Ls+0.5*(pk-Ls)
        on = ta[pi]
        for i in range(pi, -1, -1):
            if Lrt[i] <= th:
                on = ta[i+1] if i+1 <= pi else ta[pi]
                break
        else:
            on = ta[0]
        return ("spike_recovery", on)
    if R < 0.06 or R < 5*sc:
        return ("no_change", None)
    li = next(i for i in range(m) if X[i] >= X[-1]-0.15*span)
    pw = []
    for a in range(li, m):
        for b in range(a+1, m):
            if X[b] > X[a]:
                pw.append((YL[b]-YL[a])/(X[b]-X[a]))
    late = (med(pw) if pw else 0.0)*(X[-1]-X[li])
    st = not (late > max(0.03, 2.5*sc))
    on = X[j]
    if st:
        pr = []
        p2 = 0; p10 = 0
        for i in range(nc):
            while p2 < nc and tc[p2]-tc[i] < 4: p2 += 1
            while p10 < nc and tc[p10]-tc[i] <= 10: p10 += 1
            if p2 < nc:
                pr.append(((T[p2]-T[i])/(tc[p2]-tc[i]), i, p2))
            if p10-1 > p2:
                pr.append(((T[p10-1]-T[i])/(tc[p10-1]-tc[i]), i, p10-1))
        pr.sort(reverse=True)
        for _s, bi, jj in pr:
            if T[jj]-T[bi] >= 0.5*R:
                af = [L[q] for q in range(nc) if tc[jj] <= tc[q] <= tc[jj]+10]
                if af and med(af) >= Le-0.15*R:
                    on = tc[bi]
                    break
    else:
        th = Ls+0.08*R
        cr = None
        for i in range(nc):
            if T[i] >= th and med(T[i:min(nc, i+5)]) >= th:
                cr = tc[i]
                break
        if cr is not None and cr >= X[j]-2:
            on = 0.5*(X[j]+cr)
        else:
            on = X[j]
    el = [i for i in range(na) if ta[i] >= on and ya[i] > Ls+0.4*R]
    if 2 <= len(el) <= 5:
        fe = ta[el[0]]
        pr2 = [tt for tt in ta if tt < fe]
        mid = (pr2[-1]+fe)/2 if pr2 else fe
        if ta[-1]-mid < 7:
            return ("insufficient_data", None)
    if st:
        return ("step_stable", on)
    return ("sustained_rise", on)

def main():
    di = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    do = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    f = glob.glob(os.path.join(di, "*.in"))[0]
    d = json.load(open(f))
    lab, on = solve(d["timestamps"], d["values"])
    stem = os.path.splitext(os.path.basename(f))[0]
    with open(os.path.join(do, stem+".out"), "w") as h:
        h.write(json.dumps({"label": lab, "onset_time": on}))

if __name__ == "__main__":
    main()
