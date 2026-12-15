"""Check the Theory sections of the function pages against calfem-python.

Each check builds the documented quantity from the formulas on the page
(transcribed by hand, page by page) and compares it with what the
library returns for the same input.  A mismatch means that the page or
the code is wrong.

Usage: python theory_check.py [name ...]
"""
import sys
import traceback

import numpy as np
import calfem.core as cfc

RESULTS = []
ORDERS = {}
CHECKS = {}


def check(fn):
    CHECKS[fn.__name__] = fn
    return fn


def same(label, doc, code, rtol=1e-9, atol=1e-12):
    doc = np.asarray(doc, dtype=float)
    code = np.asarray(code, dtype=float)
    if doc.shape != code.shape:
        if doc.size == code.size:
            code = code.reshape(doc.shape)
        else:
            RESULTS.append((label, False, f'shape doc {doc.shape} code {code.shape}'))
            return False
    scale = max(np.abs(doc).max(initial=0), np.abs(code).max(initial=0), 1e-300)
    err = np.abs(doc - code).max(initial=0) / scale
    ok = err <= rtol or np.allclose(doc, code, rtol=rtol, atol=atol)
    RESULTS.append((label, ok, f'rel err {err:.2e}'))
    return ok


def m(*rows):
    return np.array(rows, dtype=float)


# ---------------------------------------------------------------- geometry
X1, Y1, Z1, X2, Y2, Z2 = 0.3, -0.2, 0.1, 2.9, 1.4, 0.8
E, A, I, G, Iy, Iz, Kv = 2.1e11, 4.5e-3, 3.2e-5, 8.0e10, 2.1e-5, 3.7e-5, 1.3e-5


def cosines2(ex, ey):
    L = np.hypot(ex[1] - ex[0], ey[1] - ey[0])
    return L, (ex[1] - ex[0]) / L, (ey[1] - ey[0]) / L


def evalpoints(L, n):
    return np.linspace(0, L, n)


# ---------------------------------------------------------------- springs
@check
def spring1e():
    k = 1500.0
    same('spring1e Ke', m([k, -k], [-k, k]), cfc.spring1e([k]))


@check
def spring1s():
    k, ed = 1500.0, np.array([0.01, 0.025])
    same('spring1s N', k * (ed[1] - ed[0]), cfc.spring1s(k, ed))


# ---------------------------------------------------------------- bars
def bar_local(L, DEA, abar, qx, xs, kx=0.0):
    """bar1s/bar1ws/bar2s/bar3s: u = N a + u_p, N = DEA B a + N_p."""
    Ci = m([1, 0], [-1 / L, 1 / L])
    u, Nf = [], []
    for x in xs:
        Nm = np.array([1, x]) @ Ci
        assert np.allclose(Nm, [1 - x / L, x / L])
        B = np.array([0, 1]) @ Ci
        assert np.allclose(B, np.array([-1, 1]) / L)
        up = -qx / DEA * (x**2 / 2 - L * x / 2)
        Np = -qx * (x - L / 2)
        if kx:
            up += kx / DEA * np.array([(x**2 - L * x) / 2, (x**3 - L**2 * x) / 6]) @ Ci @ abar
            Np += kx * np.array([(2 * x - L) / 2, (3 * x**2 - L**2) / 6]) @ Ci @ abar
        u.append(Nm @ abar + up)
        Nf.append(DEA * B @ abar + Np)
    return np.array(u), np.array(Nf)


@check
def bar1e():
    ex, qx = [X1, X2], 3.0e3
    L, DEA = X2 - X1, E * A
    Ke = DEA / L * m([1, -1], [-1, 1])
    fe = qx * L / 2 * np.ones((2, 1))
    K, f = cfc.bar1e(ex, [E, A], [qx])
    same('bar1e Ke', Ke, K)
    same('bar1e fe', fe, f)


@check
def bar1s():
    ex, qx, n = [X1, X2], 3.0e3, 5
    L, DEA = X2 - X1, E * A
    ed = np.array([1.0e-3, 2.5e-3])
    u, N = bar_local(L, DEA, ed, qx, evalpoints(L, n))
    es, edi, eci = cfc.bar1s(ex, [E, A], ed, [qx], n)
    same('bar1s es', N.reshape(-1, 1), es)
    same('bar1s edi', u.reshape(-1, 1), edi)
    same('bar1s eci', evalpoints(L, n).reshape(-1, 1), eci)


@check
def bar1we():
    ex, qx, kx = [X1, X2], 3.0e3, 4.0e7
    L, DEA = X2 - X1, E * A
    K0 = DEA / L * m([1, -1], [-1, 1])
    Ks = kx * L * m([1 / 3, 1 / 6], [1 / 6, 1 / 3])
    fe = qx * L / 2 * np.ones((2, 1))
    K, f = cfc.bar1we(ex, [E, A, kx], [qx])
    same('bar1we Ke', K0 + Ks, K)
    same('bar1we fe', fe, f)


@check
def bar1ws():
    ex, qx, kx, n = [X1, X2], 3.0e3, 4.0e7, 5
    L, DEA = X2 - X1, E * A
    ed = np.array([1.0e-3, 2.5e-3])
    u, N = bar_local(L, DEA, ed, qx, evalpoints(L, n), kx)
    es, edi, eci = cfc.bar1ws(ex, [E, A, kx], ed, [qx], n)
    same('bar1ws es', N.reshape(-1, 1), es)
    same('bar1ws edi', u.reshape(-1, 1), edi)


@check
def bar2e():
    ex, ey, qx = [X1, X2], [Y1, Y2], 3.0e3
    L, nxx, nyx = cosines2(ex, ey)
    DEA = E * A
    Kb = DEA / L * m([1, -1], [-1, 1])
    Gm = m([nxx, nyx, 0, 0], [0, 0, nxx, nyx])
    fb = qx * L / 2 * np.ones((2, 1))
    K, f = cfc.bar2e(ex, ey, [E, A], [qx])
    same('bar2e Ke', Gm.T @ Kb @ Gm, K)
    same('bar2e fe', Gm.T @ fb, f)


@check
def bar2s():
    ex, ey, qx, n = [X1, X2], [Y1, Y2], 3.0e3, 4
    L, nxx, nyx = cosines2(ex, ey)
    Gm = m([nxx, nyx, 0, 0], [0, 0, nxx, nyx])
    ed = np.array([1e-3, -2e-3, 3e-3, 0.5e-3])
    u, N = bar_local(L, E * A, Gm @ ed, qx, evalpoints(L, n))
    es, edi, eci = cfc.bar2s(ex, ey, [E, A], ed, [qx], n)
    same('bar2s es', N.reshape(-1, 1), es)
    same('bar2s edi', u.reshape(-1, 1), edi)


def bar2g_G(ex, ey):
    L, c, s = cosines2(ex, ey)
    # n_xx = n_yy = c, n_yx = -n_xy = s
    Gm = m([c, s, 0, 0], [-s, c, 0, 0], [0, 0, c, s], [0, 0, -s, c])
    return L, Gm


@check
def bar2ge():
    ex, ey, QX = [X1, X2], [Y1, Y2], -2.0e5
    L, Gm = bar2g_G(ex, ey)
    K0 = E * A / L * m([1, 0, -1, 0], [0, 0, 0, 0], [-1, 0, 1, 0], [0, 0, 0, 0])
    Ks = QX / L * m([0, 0, 0, 0], [0, 1, 0, -1], [0, 0, 0, 0], [0, -1, 0, 1])
    same('bar2ge Ke', Gm.T @ (K0 + Ks) @ Gm, cfc.bar2ge(ex, ey, [E, A], QX))


@check
def bar2gs():
    ex, ey, n = [X1, X2], [Y1, Y2], 4
    L, Gm = bar2g_G(ex, ey)
    ed = np.array([1e-3, -2e-3, 3e-3, 0.5e-3])
    ab = Gm @ ed
    u, N = bar_local(L, E * A, ab[[0, 2]], 0.0, evalpoints(L, n))
    es, QX, edi, eci = cfc.bar2gs(ex, ey, [E, A], ed, n)
    same('bar2gs es', N.reshape(-1, 1), es)
    same('bar2gs QX = N(0)', N[0], QX)
    same('bar2gs edi', u.reshape(-1, 1), edi)


@check
def bar3e():
    ex, ey, ez, qx = [X1, X2], [Y1, Y2], [Z1, Z2], 3.0e3
    d = np.array([X2 - X1, Y2 - Y1, Z2 - Z1])
    L = np.linalg.norm(d)
    n = d / L
    Gm = np.zeros((2, 6))
    Gm[0, :3] = n
    Gm[1, 3:] = n
    Kb = E * A / L * m([1, -1], [-1, 1])
    fb = qx * L / 2 * np.ones((2, 1))
    K, f = cfc.bar3e(ex, ey, ez, [E, A], [qx])
    same('bar3e Ke', Gm.T @ Kb @ Gm, K)
    same('bar3e fe', Gm.T @ fb, f)


@check
def bar3s():
    ex, ey, ez, qx, nep = [X1, X2], [Y1, Y2], [Z1, Z2], 3.0e3, 4
    d = np.array([X2 - X1, Y2 - Y1, Z2 - Z1])
    L = np.linalg.norm(d)
    n = d / L
    Gm = np.zeros((2, 6))
    Gm[0, :3] = n
    Gm[1, 3:] = n
    ed = np.array([1e-3, -2e-3, 3e-3, 0.5e-3, 0.2e-3, -1e-3])
    u, N = bar_local(L, E * A, Gm @ ed, qx, evalpoints(L, nep))
    es, edi, eci = cfc.bar3s(ex, ey, ez, [E, A], ed, [qx], nep)
    same('bar3s es', N.reshape(-1, 1), es)
    same('bar3s edi', u.reshape(-1, 1), edi)


# ---------------------------------------------------------------- beams 1D
def beam_Ci(L):
    return m([1, 0, 0, 0], [0, 1, 0, 0],
             [-3 / L**2, -2 / L, 3 / L**2, -1 / L],
             [2 / L**3, 1 / L**2, -2 / L**3, 1 / L**2])


def beam_local(L, DEI, a, q, xs, k=0.0):
    """beam1s/beam1ws/beam2s: v = N a + v_p, M = DEI B a + M_p, V = -DEI dB/dx a + V_p."""
    Ci = beam_Ci(L)
    v, M, V = [], [], []
    for x in xs:
        Nm = np.array([1, x, x**2, x**3]) @ Ci
        B = np.array([0, 0, 2, 6 * x]) @ Ci
        dB = np.array([0, 0, 0, 6]) @ Ci
        vp = q / DEI * (x**4 / 24 - L * x**3 / 12 + L**2 * x**2 / 24)
        Mp = q * (x**2 / 2 - L * x / 2 + L**2 / 12)
        Vp = -q * (x - L / 2)
        if k:
            alpha = Ci @ a
            vp += -k / DEI * np.array([
                (x**4 - 2 * L * x**3 + L**2 * x**2) / 24,
                (x**5 - 3 * L**2 * x**3 + 2 * L**3 * x**2) / 120,
                (x**6 - 4 * L**3 * x**3 + 3 * L**4 * x**2) / 360,
                (x**7 - 5 * L**4 * x**3 + 4 * L**5 * x**2) / 840]) @ alpha
            Mp += -k * np.array([
                (6 * x**2 - 6 * L * x + L**2) / 12,
                (10 * x**3 - 9 * L**2 * x + 2 * L**3) / 60,
                (5 * x**4 - 4 * L**3 * x + L**4) / 60,
                (21 * x**5 - 15 * L**4 * x + 4 * L**5) / 420]) @ alpha
            Vp += k * np.array([
                (2 * x - L) / 2,
                (10 * x**2 - 3 * L**2) / 20,
                (5 * x**3 - L**3) / 15,
                (7 * x**4 - L**4) / 28]) @ alpha
        v.append(Nm @ a + vp)
        M.append(DEI * B @ a + Mp)
        V.append(-DEI * dB @ a + Vp)
    return np.array(v), np.array(M), np.array(V)


def beam_K0(L, DEI):
    return DEI / L**3 * m([12, 6 * L, -12, 6 * L], [6 * L, 4 * L**2, -6 * L, 2 * L**2],
                          [-12, -6 * L, 12, -6 * L], [6 * L, 2 * L**2, -6 * L, 4 * L**2])


def beam_fl(L, q):
    return q * np.array([[L / 2], [L**2 / 12], [L / 2], [-L**2 / 12]])


@check
def beam1e():
    ex, q = [X1, X2], -5.0e3
    L = X2 - X1
    K, f = cfc.beam1e(ex, [E, I], [q])
    same('beam1e Ke', beam_K0(L, E * I), K)
    same('beam1e fe', beam_fl(L, q), f)


@check
def beam1s():
    ex, q, n = [X1, X2], -5.0e3, 5
    L = X2 - X1
    ed = np.array([1e-3, -2e-3, 3e-3, 0.5e-3])
    v, M, V = beam_local(L, E * I, ed, q, evalpoints(L, n))
    es, edi, eci = cfc.beam1s(ex, [E, I], ed, [q], n)
    same('beam1s es [V M]', np.column_stack([V, M]), es)
    same('beam1s edi', v.reshape(-1, 1), edi)


@check
def beam1we():
    ex, q, k = [X1, X2], -5.0e3, 3.0e6
    L = X2 - X1
    Ks = k * L / 420 * m([156, 22 * L, 54, -13 * L], [22 * L, 4 * L**2, 13 * L, -3 * L**2],
                         [54, 13 * L, 156, -22 * L], [-13 * L, -3 * L**2, -22 * L, 4 * L**2])
    K, f = cfc.beam1we(ex, [E, I, k], [q])
    same('beam1we Ke', beam_K0(L, E * I) + Ks, K)
    same('beam1we fe', beam_fl(L, q), f)


@check
def beam1ws():
    ex, q, k, n = [X1, X2], -5.0e3, 3.0e6, 5
    L = X2 - X1
    ed = np.array([1e-3, -2e-3, 3e-3, 0.5e-3])
    v, M, V = beam_local(L, E * I, ed, q, evalpoints(L, n), k)
    es, edi, eci = cfc.beam1ws(ex, [E, I, k], ed, [q], n)
    same('beam1ws es [V M]', np.column_stack([V, M]), es)
    same('beam1ws edi', v.reshape(-1, 1), edi)


# ---------------------------------------------------------------- beams 2D
def frame_G(ex, ey):
    L, c, s_ = cosines2(ex, ey)
    g = m([c, s_, 0], [-s_, c, 0], [0, 0, 1])
    Gm = np.zeros((6, 6))
    Gm[:3, :3] = g
    Gm[3:, 3:] = g
    return L, Gm


def frame_K0(L, DEA, DEI):
    K = np.zeros((6, 6))
    K[np.ix_([0, 3], [0, 3])] = DEA / L * m([1, -1], [-1, 1])
    K[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = beam_K0(L, DEI)
    return K


def frame_fl(L, qx, qy):
    return np.array([[qx * L / 2], [qy * L / 2], [qy * L**2 / 12],
                     [qx * L / 2], [qy * L / 2], [-qy * L**2 / 12]])


EX2, EY2 = [X1, X2], [Y1, Y2]
ED6 = np.array([1e-3, -2e-3, 3e-3, 0.5e-3, 2e-3, -1e-3])


def frame_local(ex, ey, ed, DEA, DEI, qx, qy, n, kx=0.0, ky=0.0):
    L, Gm = frame_G(ex, ey)
    ab = Gm @ ed
    xs = evalpoints(L, n)
    u, N = bar_local(L, DEA, ab[[0, 3]], qx, xs, kx)
    v, M, V = beam_local(L, DEI, ab[[1, 2, 4, 5]], qy, xs, ky)
    return np.column_stack([N, V, M]), np.column_stack([u, v]), xs


@check
def beam2e():
    qx, qy = 2.0e3, -5.0e3
    L, Gm = frame_G(EX2, EY2)
    K, f = cfc.beam2e(EX2, EY2, [E, A, I], [qx, qy])
    same('beam2e Ke', Gm.T @ frame_K0(L, E * A, E * I) @ Gm, K)
    same('beam2e fe', Gm.T @ frame_fl(L, qx, qy), f)


@check
def beam2s():
    qx, qy, n = 2.0e3, -5.0e3, 5
    es_d, edi_d, eci_d = frame_local(EX2, EY2, ED6, E * A, E * I, qx, qy, n)
    es, edi, eci = cfc.beam2s(EX2, EY2, [E, A, I], ED6, [qx, qy], n)
    same('beam2s es [N V M]', es_d, es)
    same('beam2s edi [u v]', edi_d, edi)
    same('beam2s eci', eci_d.reshape(-1, 1), eci)


@check
def beam2we():
    qx, qy, kx, ky = 2.0e3, -5.0e3, 4.0e7, 3.0e6
    L, Gm = frame_G(EX2, EY2)
    Ks = L / 420 * m(
        [140 * kx, 0, 0, 70 * kx, 0, 0],
        [0, 156 * ky, 22 * ky * L, 0, 54 * ky, -13 * ky * L],
        [0, 22 * ky * L, 4 * ky * L**2, 0, 13 * ky * L, -3 * ky * L**2],
        [70 * kx, 0, 0, 140 * kx, 0, 0],
        [0, 54 * ky, 13 * ky * L, 0, 156 * ky, -22 * ky * L],
        [0, -13 * ky * L, -3 * ky * L**2, 0, -22 * ky * L, 4 * ky * L**2])
    K, f = cfc.beam2we(EX2, EY2, [E, A, I, kx, ky], [qx, qy])
    same('beam2we Ke', Gm.T @ (frame_K0(L, E * A, E * I) + Ks) @ Gm, K)
    same('beam2we fe', Gm.T @ frame_fl(L, qx, qy), f)


@check
def beam2ws():
    qx, qy, kx, ky, n = 2.0e3, -5.0e3, 4.0e7, 3.0e6, 5
    es_d, edi_d, _ = frame_local(EX2, EY2, ED6, E * A, E * I, qx, qy, n, kx, ky)
    es, edi, eci = cfc.beam2ws(EX2, EY2, [E, A, I, kx, ky], ED6, [qx, qy], n)
    same('beam2ws es [N V M]', es_d, es)
    same('beam2ws edi [u v]', edi_d, edi)


def beam2g_Ks(L, Q):
    return Q * m([0, 0, 0, 0, 0, 0],
                 [0, 6 / (5 * L), 1 / 10, 0, -6 / (5 * L), 1 / 10],
                 [0, 1 / 10, 2 * L / 15, 0, -1 / 10, -L / 30],
                 [0, 0, 0, 0, 0, 0],
                 [0, -6 / (5 * L), -1 / 10, 0, 6 / (5 * L), -1 / 10],
                 [0, 1 / 10, -L / 30, 0, -1 / 10, 2 * L / 15])


@check
def beam2ge():
    qy, QX = -5.0e3, -3.0e5
    L, Gm = frame_G(EX2, EY2)
    K, f = cfc.beam2ge(EX2, EY2, [E, A, I], QX, [qy])
    same('beam2ge Ke', Gm.T @ (frame_K0(L, E * A, E * I) + beam2g_Ks(L, QX)) @ Gm, K)
    same('beam2ge fe', Gm.T @ frame_fl(L, 0.0, qy), f)


DOC_SIGN_BEAM2GS = +1   # sign of the Q terms as printed on beam2gs (fixed in TH1; was -1)


@check
def beam2gs():
    qy, QX, n = -5.0e3, -3.0e5, 5
    L, Gm = frame_G(EX2, EY2)
    DEA, DEI = E * A, E * I
    ab = Gm @ ED6
    abar, abeam = ab[[0, 3]], ab[[1, 2, 4, 5]]
    Cb, Ci = m([1, 0], [-1 / L, 1 / L]), beam_Ci(L)
    al = Ci @ abeam
    sq = DOC_SIGN_BEAM2GS * QX
    rows_es, rows_edi = [], []
    Qnew = DEA * np.array([0, 1]) @ Cb @ abar
    for x in evalpoints(L, n):
        u = np.array([1, x]) @ Cb @ abar
        v = (np.array([1, x, x**2, x**3]) @ al
             + sq / DEI * np.array([0, 0, x**4 / 12 - L * x**3 / 6 + L**2 * x**2 / 12,
                                    x**5 / 20 - 3 * L**2 * x**3 / 20 + L**3 * x**2 / 10]) @ al
             + qy / DEI * (x**4 / 24 - L * x**3 / 12 + L**2 * x**2 / 24))
        th = (np.array([0, 1, 2 * x, 3 * x**2]) @ al
              + sq / DEI * np.array([0, 0, x**3 / 3 - L * x**2 / 2 + L**2 * x / 6,
                                     x**4 / 4 - 9 * L**2 * x**2 / 20 + L**3 * x / 5]) @ al
              + qy / DEI * (x**3 / 6 - L * x**2 / 4 + L**2 * x / 12))
        M = (DEI * np.array([0, 0, 2, 6 * x]) @ al
             + sq * np.array([0, 0, x**2 - L * x + L**2 / 6,
                              x**3 - 9 * L**2 * x / 10 + L**3 / 5]) @ al
             + qy * (x**2 / 2 - L * x / 2 + L**2 / 12))
        V = (-DEI * np.array([0, 0, 0, 6]) @ al
             - sq * np.array([0, 0, 2 * x - L, 3 * x**2 - 9 * L**2 / 10]) @ al
             - qy * (x - L / 2))
        rows_es.append([Qnew + th * V, V, M])
        rows_edi.append([u, v])
    es, Q2, edi, eci = cfc.beam2gs(EX2, EY2, [E, A, I], ED6, QX, [qy], n)
    same('beam2gs QX', Qnew, Q2)
    same('beam2gs es [N V M]', np.array(rows_es), es)
    same('beam2gs edi [u v]', np.array(rows_edi), edi)


def beam2gx_phi(L, DEI, Q):
    if Q < 0:
        k = np.sqrt(-Q / DEI)
        p1 = k * L / 2 / np.tan(k * L / 2)
        p2 = 1 / 12 * k**2 * L**2 / (1 - p1)
        psi = 6 * (2 / (k * L)**2 - (1 + np.cos(k * L)) / (k * L * np.sin(k * L)))
    else:
        k = np.sqrt(Q / DEI)
        p1 = k * L / 2 / np.tanh(k * L / 2)
        p2 = -1 / 12 * k**2 * L**2 / (1 - p1)
        psi = -6 * (2 / (k * L)**2 - (1 + np.cosh(k * L)) / (k * L * np.sinh(k * L)))
    p3 = p1 / 4 + 3 * p2 / 4
    p4 = -p1 / 2 + 3 * p2 / 2
    p5 = p1 * p2
    return k, p1, p2, p3, p4, p5, psi


@check
def beam2gxe():
    qy = -5.0e3
    L, Gm = frame_G(EX2, EY2)
    DEA, DEI = E * A, E * I
    for QX in (-3.0e6, 3.0e6):
        k, p1, p2, p3, p4, p5, psi = beam2gx_phi(L, DEI, QX)
        Kb = np.zeros((6, 6))
        Kb[np.ix_([0, 3], [0, 3])] = DEA / L * m([1, -1], [-1, 1])
        a, b, c, d = 12 * DEI / L**3 * p5, 6 * DEI / L**2 * p2, 4 * DEI / L * p3, 2 * DEI / L * p4
        Kb[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = m([a, b, -a, b], [b, c, -b, d],
                                                   [-a, -b, a, -b], [b, d, -b, c])
        fb = qy * L * np.array([[0], [1 / 2], [L / 12 * psi], [0], [1 / 2], [-L / 12 * psi]])
        K, f = cfc.beam2gxe(EX2, EY2, [E, A, I], QX, [qy])
        same(f'beam2gxe Ke Q={QX:+.0e}', Gm.T @ Kb @ Gm, K)
        same(f'beam2gxe fe Q={QX:+.0e}', Gm.T @ fb, f)


def beam2gxs_doc(L, DEI, Q, al_beam, qy, x):
    """Corrected beam2gxs formulas (compression and tension). Returns v, th, M, V."""
    if Q < 0:
        k = np.sqrt(-Q / DEI)
        kL, c, s_ = k * L, np.cos(k * L), np.sin(k * L)
        Ci = 1 / (k * (kL * s_ - 2 * (1 - c))) * m(
            [k * (kL * s_ + c - 1), -kL * c + s_, -k * (1 - c), -s_ + kL],
            [-k**2 * s_, -k * (1 - c), k**2 * s_, -k * (1 - c)],
            [-k * (1 - c), kL * c - s_, k * (1 - c), s_ - kL],
            [k * s_, kL * s_ + c - 1, -k * s_, 1 - c])
        al = Ci @ al_beam
        ck, sk = np.cos(k * x), np.sin(k * x)
        v = np.array([1, x, ck, sk]) @ al + qy * L**4 / (2 * DEI) * (
            (1 + c) / (kL**3 * s_) * (-1 + ck) + sk / kL**3 + (x**2 / L**2 - x / L) / kL**2)
        th = np.array([0, 1, -k * sk, k * ck]) @ al + qy * L**3 / (2 * DEI) * (
            -(1 + c) / (kL**2 * s_) * sk + ck / kL**2 + (2 * x / L - 1) / kL**2)
        M = DEI * np.array([0, 0, -k**2 * ck, -k**2 * sk]) @ al + qy * L**2 / 2 * (
            -(1 + c) / (kL * s_) * ck - sk / kL + 2 / kL**2)
        V = -DEI * np.array([0, 0, k**3 * sk, -k**3 * ck]) @ al - qy * L / 2 * (
            (1 + c) / s_ * sk - ck)
    else:
        k = np.sqrt(Q / DEI)
        kL, c, s_ = k * L, np.cosh(k * L), np.sinh(k * L)
        Ci = 1 / (k * (-kL * s_ - 2 * (1 - c))) * m(
            [k * (-kL * s_ + c - 1), -kL * c + s_, -k * (1 - c), -s_ + kL],
            [k**2 * s_, -k * (1 - c), -k**2 * s_, -k * (1 - c)],
            [-k * (1 - c), kL * c - s_, k * (1 - c), s_ - kL],
            [-k * s_, -kL * s_ + c - 1, k * s_, 1 - c])
        al = Ci @ al_beam
        ck, sk = np.cosh(k * x), np.sinh(k * x)
        v = np.array([1, x, ck, sk]) @ al + qy * L**4 / (2 * DEI) * (
            (1 + c) / (kL**3 * s_) * (-1 + ck) - sk / kL**3 - (x**2 / L**2 - x / L) / kL**2)
        th = np.array([0, 1, k * sk, k * ck]) @ al + qy * L**3 / (2 * DEI) * (
            (1 + c) / (kL**2 * s_) * sk - ck / kL**2 - (2 * x / L - 1) / kL**2)
        M = DEI * np.array([0, 0, k**2 * ck, k**2 * sk]) @ al + qy * L**2 / 2 * (
            (1 + c) / (kL * s_) * ck - sk / kL - 2 / kL**2)
        V = -DEI * np.array([0, 0, k**3 * sk, k**3 * ck]) @ al - qy * L / 2 * (
            (1 + c) / s_ * sk - ck)
    return v, th, M, V


@check
def beam2gxs():
    qy, n = -5.0e3, 5
    L, Gm = frame_G(EX2, EY2)
    DEA, DEI = E * A, E * I
    ab = Gm @ ED6
    abar, abeam = ab[[0, 3]], ab[[1, 2, 4, 5]]
    Cb = m([1, 0], [-1 / L, 1 / L])
    Qnew = DEA * np.array([0, 1]) @ Cb @ abar
    for QX in (-3.0e6, 3.0e6):
        es_d, edi_d = [], []
        for x in evalpoints(L, n):
            v, th, M, V = beam2gxs_doc(L, DEI, QX, abeam, qy, x)
            es_d.append([Qnew + th * V, V, M])
            edi_d.append([np.array([1, x]) @ Cb @ abar, v])
        es, Q2, edi, eci = cfc.beam2gxs(EX2, EY2, [E, A, I], ED6, QX, [qy], n)
        same(f'beam2gxs es Q={QX:+.0e}', np.array(es_d), es)
        same(f'beam2gxs edi Q={QX:+.0e}', np.array(edi_d), edi)
        # the particular solution must vanish at both ends with zero slope
        z = np.zeros(4)
        for x in (0.0, L):
            v, th, M, V = beam2gxs_doc(L, DEI, QX, z, qy, x)
            same(f'beam2gxs v_p, th_p at x={x:.2f} Q={QX:+.0e}', [0, 0], [v, th], atol=1e-15)


@check
def beam2te():
    qx, qy, ks = 2.0e3, -5.0e3, 5 / 6
    L, Gm = frame_G(EX2, EY2)
    DEA, DEI, DGA = E * A, E * I, G * A
    mu = 12 * DEI / (L**2 * DGA * ks)
    a = 12 * DEI / (L**3 * (1 + mu))
    b = 6 * DEI / (L**2 * (1 + mu))
    c = 4 * DEI * (1 + mu / 4) / (L * (1 + mu))
    d = 2 * DEI * (1 - mu / 2) / (L * (1 + mu))
    Kb = np.zeros((6, 6))
    Kb[np.ix_([0, 3], [0, 3])] = DEA / L * m([1, -1], [-1, 1])
    Kb[np.ix_([1, 2, 4, 5], [1, 2, 4, 5])] = m([a, b, -a, b], [b, c, -b, d],
                                               [-a, -b, a, -b], [b, d, -b, c])
    K, f = cfc.beam2te(EX2, EY2, [E, G, A, I, ks], [qx, qy])
    same('beam2te Ke', Gm.T @ Kb @ Gm, K)
    same('beam2te fe', Gm.T @ frame_fl(L, qx, qy), f)


V_P_L2_DENOM_BEAM2TS = 24   # as printed on beam2ts (fixed in TH3; was 2)


@check
def beam2ts():
    qx, qy, ks, n = 2.0e3, -5.0e3, 5 / 6, 5
    L, Gm = frame_G(EX2, EY2)
    DEA, DEI, DGAk = E * A, E * I, G * A * ks
    al_ = DEI / DGAk
    ab = Gm @ ED6
    abar, abeam = ab[[0, 3]], ab[[1, 2, 4, 5]]
    Ci = 1 / (L**2 + 12 * al_) * m(
        [L**2 + 12 * al_, 0, 0, 0],
        [-12 * al_ / L, L**2 + 6 * al_, 12 * al_ / L, -6 * al_],
        [-3, -2 * L - 6 * al_ / L, 3, -L + 6 * al_ / L],
        [2 / L, 1, -2 / L, 1])
    al = Ci @ abeam
    xs = evalpoints(L, n)
    u, N = bar_local(L, DEA, abar, qx, xs)
    es_d, edi_d = [], []
    for i, x in enumerate(xs):
        v = (np.array([1, x, x**2, x**3]) @ al
             + qy / DEI * (x**4 / 24 - L * x**3 / 12 + L**2 * x**2 / V_P_L2_DENOM_BEAM2TS)
             + qy / DGAk * (-x**2 / 2 + L * x / 2))
        dv = (np.array([0, 1, 2 * x, 3 * x**2]) @ al
              + qy / DEI * (x**3 / 6 - L * x**2 / 4 + L**2 * x / 12)
              + qy / DGAk * (-x + L / 2))
        th = (np.array([0, 1, 2 * x, 3 * x**2 + 6 * al_]) @ al
              + qy / DEI * (x**3 / 6 - L * x**2 / 4 + L**2 * x / 12))
        M = DEI * np.array([0, 0, 2, 6 * x]) @ al + qy * (x**2 / 2 - L * x / 2 + L**2 / 12)
        # V = D_GA k_s (dN_v/dx - N_theta) a + V_p
        V = DGAk * (np.array([0, 1, 2 * x, 3 * x**2]) - np.array([0, 1, 2 * x, 3 * x**2 + 6 * al_])) @ al \
            - qy * (x - L / 2)
        es_d.append([N[i], V, M])
        edi_d.append([u[i], v, th])
    es, edi, eci = cfc.beam2ts(EX2, EY2, [E, G, A, I, ks], ED6, [qx, qy], n)
    same('beam2ts es [N V M]', np.array(es_d), es)
    same('beam2ts edi [u v theta]', np.array(edi_d), edi)


def beam2d_mats(L, mass):
    return mass * L / 420 * m([140, 0, 0, 70, 0, 0],
                              [0, 156, 22 * L, 0, 54, -13 * L],
                              [0, 22 * L, 4 * L**2, 0, 13 * L, -3 * L**2],
                              [70, 0, 0, 140, 0, 0],
                              [0, 54, 13 * L, 0, 156, -22 * L],
                              [0, -13 * L, -3 * L**2, 0, -22 * L, 4 * L**2])


@check
def beam2de():
    mass, a0, a1 = 35.0, 0.3, 2e-4
    L, Gm = frame_G(EX2, EY2)
    Kb, Mb = frame_K0(L, E * A, E * I), beam2d_mats(L, mass)
    K, M, C = cfc.beam2de(EX2, EY2, [E, A, I, mass, a0, a1])
    same('beam2de Ke', Gm.T @ Kb @ Gm, K)
    same('beam2de Me', Gm.T @ Mb @ Gm, M)
    same('beam2de Ce', Gm.T @ (a0 * Mb + a1 * Kb) @ Gm, C)


@check
def beam2ds():
    mass, a0, a1 = 35.0, 0.3, 2e-4
    L, Gm = frame_G(EX2, EY2)
    Kb, Mb = frame_K0(L, E * A, E * I), beam2d_mats(L, mass)
    Cb = a0 * Mb + a1 * Kb
    ed = np.vstack([ED6, 0.5 * ED6])
    ev, ea = 3 * ed[:, ::-1], -7 * ed
    P = [(Kb @ Gm @ ed[i] + Cb @ Gm @ ev[i] + Mb @ Gm @ ea[i]) for i in range(2)]
    es = cfc.beam2ds(EX2, EY2, [E, A, I, mass, a0, a1], ed, ev, ea)
    same('beam2ds es rows = P^T = [-N1 -V1 -M1 N2 V2 M2]', np.array(P), es)


# ---------------------------------------------------------------- beams 3D
EX3, EY3, EZ3 = [X1, X2], [Y1, Y2], [Z1, Z2]
_d3 = np.array([X2 - X1, Y2 - Y1, Z2 - Z1])
_e = np.array([-0.3, 0.2, 1.0])
# eo must be parallel to the local z axis for the page's formulas; the code
# also accepts any eo in the local x-z plane (it removes the x component)
EO3 = _e - (_e @ _d3) / (_d3 @ _d3) * _d3      # an ndarray: a list fails (eo @ eo.T)
ED12 = np.array([1e-3, -2e-3, 3e-3, 0.5e-3, 2e-3, -1e-3,
                 -0.7e-3, 1.5e-3, 0.2e-3, -1.2e-3, 0.9e-3, 0.4e-3])


def beam3_G(ex, ey, ez, eo):
    d = np.array([ex[1] - ex[0], ey[1] - ey[0], ez[1] - ez[0]])
    L = np.linalg.norm(d)
    nx = d / L
    nz = np.array(eo, float) / np.linalg.norm(eo)
    ny = np.array([nz[1] * nx[2] - nz[2] * nx[1],
                   nz[2] * nx[0] - nz[0] * nx[2],
                   nz[0] * nx[1] - nz[1] * nx[0]])
    g = np.vstack([nx, ny, nz])
    return L, np.kron(np.eye(4), g)


def beam3_Kb(L, DEA, DEIz, DEIy, DGK):
    K = np.zeros((12, 12))
    K[np.ix_([0, 6], [0, 6])] = DEA / L * m([1, -1], [-1, 1])
    K[np.ix_([3, 9], [3, 9])] = DGK / L * m([1, -1], [-1, 1])
    K[np.ix_([1, 5, 7, 11], [1, 5, 7, 11])] = beam_K0(L, DEIz)
    # bending in the x-z plane: the rotations enter with a minus sign
    S = np.diag([1, -1, 1, -1])
    K[np.ix_([2, 4, 8, 10], [2, 4, 8, 10])] = S @ beam_K0(L, DEIy) @ S
    return K


@check
def beam3e():
    qx, qy, qz, qw = 2.0e3, -5.0e3, 3.0e3, 400.0
    L, Gm = beam3_G(EX3, EY3, EZ3, EO3)
    Kb = beam3_Kb(L, E * A, E * Iz, E * Iy, G * Kv)
    # the page's matrix, entry by entry, for the x-z plane
    a, b, c, d = 12 * E * Iy / L**3, 6 * E * Iy / L**2, 4 * E * Iy / L, 2 * E * Iy / L
    page = m([a, -b, -a, -b], [-b, c, b, d], [-a, b, a, b], [-b, d, b, c])
    same('beam3e Kbar x-z block as printed', page, Kb[np.ix_([2, 4, 8, 10], [2, 4, 8, 10])])
    fb = np.array([qx * L / 2, qy * L / 2, qz * L / 2, qw * L / 2, -qz * L**2 / 12, qy * L**2 / 12,
                   qx * L / 2, qy * L / 2, qz * L / 2, qw * L / 2, qz * L**2 / 12, -qy * L**2 / 12])
    K, f = cfc.beam3e(EX3, EY3, EZ3, EO3, [E, G, A, Iy, Iz, Kv], [qx, qy, qz, qw])
    same('beam3e Ke', Gm.T @ Kb @ Gm, K)
    same('beam3e fe', Gm.T @ fb.reshape(-1, 1), f)
    K2 = cfc.beam3e(EX3, EY3, EZ3, EO3 + 0.7 * _d3, [E, G, A, Iy, Iz, Kv])
    same('beam3e Ke, eo not perpendicular to x', K, K2)


@check
def beam3s():
    qx, qy, qz, qw, n = 2.0e3, -5.0e3, 3.0e3, 400.0, 5
    L, Gm = beam3_G(EX3, EY3, EZ3, EO3)
    ab = Gm @ ED12
    xs = evalpoints(L, n)
    u, N = bar_local(L, E * A, ab[[0, 6]], qx, xs)
    v, Mz, Vy = beam_local(L, E * Iz, ab[[1, 5, 7, 11]], qy, xs)
    w, My_, Vz = beam_local(L, E * Iy, ab[[2, 4, 8, 10]] * np.array([1, -1, 1, -1]), qz, xs)
    My = -My_                      # M_y = -D_EIy B a_beam,y - q_z(...)
    phi, T = bar_local(L, G * Kv, ab[[3, 9]], qw, xs)
    es, edi, eci = cfc.beam3s(EX3, EY3, EZ3, EO3, [E, G, A, Iy, Iz, Kv], ED12,
                              [qx, qy, qz, qw], n)
    same('beam3s es [N Vy Vz T My Mz]', np.column_stack([N, Vy, Vz, T, My, Mz]), es)
    same('beam3s edi [u v w phi]', np.column_stack([u, v, w, phi]), edi)


# ---------------------------------------------------------------- heat flow 2D
EXT, EYT = np.array([0.1, 1.3, 0.4]), np.array([0.2, 0.5, 1.4])
EXQ, EYQ = np.array([0.0, 1.2, 1.5, 0.1]), np.array([0.0, 0.1, 1.0, 0.8])   # not a parallelogram
DK = m([2.0, 0.3], [0.3, 1.5])


def flw2te_doc(ex, ey, t, D, Q):
    C = np.column_stack([np.ones(3), ex, ey])
    Ci = np.linalg.inv(C)
    Bb = m([0, 1, 0], [0, 0, 1])
    A_ = 0.5 * np.linalg.det(C)
    return Ci.T @ Bb.T @ D @ Bb @ Ci * t * A_, Q * A_ * t / 3 * np.ones((3, 1)), Bb @ Ci, A_


@check
def flw2te():
    t, Q = 0.2, 15.0
    K, f, _, _ = flw2te_doc(EXT, EYT, t, DK, Q)
    Kc, fc = cfc.flw2te(EXT, EYT, [t], DK, [Q])
    same('flw2te Ke', K, Kc)
    same('flw2te fe', f, fc)


@check
def flw2ts():
    t = 0.2
    _, _, B, _ = flw2te_doc(EXT, EYT, t, DK, 0)
    ed = np.array([20.0, 25.0, 31.0])
    es, et = cfc.flw2ts(EXT, EYT, DK, ed)
    same('flw2ts et = B C^-1 a', B @ ed, et)
    same('flw2ts es = -D grad T', -DK @ B @ ed, es)


def quad_condensed(ex, ey, t, D, Q):
    xc, yc = ex.mean(), ey.mean()
    K, f = np.zeros((5, 5)), np.zeros((5, 1))
    tris = [(0, 1), (1, 2), (2, 3), (3, 0)]
    parts = []
    for i, j in tris:
        tx, ty = np.array([ex[i], ex[j], xc]), np.array([ey[i], ey[j], yc])
        k, fe, B, A_ = flw2te_doc(tx, ty, t, D, Q)
        dofs = [i, j, 4]
        K[np.ix_(dofs, dofs)] += k
        f[dofs] += fe
        parts.append((dofs, B, A_))
    return K, f, parts


@check
def flw2qe():
    t, Q = 0.2, 15.0
    K, f, _ = quad_condensed(EXQ, EYQ, t, DK, Q)
    # static condensation of the centre dof
    Kc = K[:4, :4] - K[:4, 4:] @ K[4:, :4] / K[4, 4]
    fc = f[:4] - K[:4, 4:] * f[4, 0] / K[4, 4]
    Kl, fl = cfc.flw2qe(EXQ, EYQ, [t], DK, [Q])
    same('flw2qe Ke (condensed)', Kc, Kl)
    same('flw2qe fe (condensed)', fc, fl)


@check
def flw2qs():
    t, Q = 0.2, 15.0
    K, f, parts = quad_condensed(EXQ, EYQ, t, DK, Q)
    ed = np.array([20.0, 25.0, 31.0, 22.0])
    T5 = (f[4, 0] - K[4, :4] @ ed) / K[4, 4]
    a = np.append(ed, T5)
    grads = np.array([B @ a[d] for d, B, _ in parts])
    areas = np.array([A_ for _, _, A_ in parts])
    es, et = cfc.flw2qs(EXQ, EYQ, [t], DK, ed, [Q])
    same('flw2qs et = plain mean of the triangles', grads.mean(axis=0), et)
    same('flw2qs es = plain mean of the triangles', (-DK @ grads.T).T.mean(axis=0), es)
    # The page said "area weighted" until TH6; it now says plain mean, as checked above.


# ---------------------------------------------------------------- isoparametric
def gauss(n):
    return np.polynomial.legendre.leggauss(n)


def N_q4(xi, eta):
    N = 0.25 * np.array([(1 - xi) * (1 - eta), (1 + xi) * (1 - eta),
                         (1 + xi) * (1 + eta), (1 - xi) * (1 + eta)])
    dN = 0.25 * np.array([[-(1 - eta), (1 - eta), (1 + eta), -(1 + eta)],
                          [-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]])
    return N, dN


def N_q8(xi, eta):
    h = 1e-30      # complex-step derivatives of the printed functions: exact
    dN = np.array([_q8(xi + 1j * h, eta).imag / h, _q8(xi, eta + 1j * h).imag / h])
    return _q8(xi, eta).real, dN


def _q8(xi, eta):
    return np.array([
        -0.25 * (1 - xi) * (1 - eta) * (1 + xi + eta),
        -0.25 * (1 + xi) * (1 - eta) * (1 - xi + eta),
        -0.25 * (1 + xi) * (1 + eta) * (1 - xi - eta),
        -0.25 * (1 - xi) * (1 + eta) * (1 + xi - eta),
        0.5 * (1 - xi**2) * (1 - eta), 0.5 * (1 + xi) * (1 - eta**2),
        0.5 * (1 - xi**2) * (1 + eta), 0.5 * (1 - xi) * (1 - eta**2)])


def N_h8(xi, eta, zeta):
    sx = np.array([-1, 1, 1, -1, -1, 1, 1, -1])
    sy = np.array([-1, -1, 1, 1, -1, -1, 1, 1])
    sz = np.array([-1, -1, -1, -1, 1, 1, 1, 1])
    N = (1 + sx * xi) * (1 + sy * eta) * (1 + sz * zeta) / 8
    dN = np.array([sx * (1 + sy * eta) * (1 + sz * zeta),
                   sy * (1 + sx * xi) * (1 + sz * zeta),
                   sz * (1 + sx * xi) * (1 + sy * eta)]) / 8
    return N, dN


def iso_points(shape, X, n):
    """Gauss points: (N, dN/dx, detJ*w, global coords) for each point."""
    g, w = gauss(n)
    dim = X.shape[1]
    pts = []
    grids = np.meshgrid(*([np.arange(n)] * dim), indexing='ij')
    for idx in zip(*[gi.ravel() for gi in grids]):
        loc = [g[i] for i in idx]
        wt = np.prod([w[i] for i in idx])
        N, dN = shape(*loc)
        J = (dN @ X).T          # J[i, j] = d x_i / d xi_j
        B = np.linalg.solve(J.T, dN)
        pts.append((N, B, np.linalg.det(J) * wt, N @ X))
    return pts


def match_rows(ref_xyz, code_xyz, ref_vals):
    """Reorder ref rows to the order of the code's integration points."""
    order = [int(np.argmin(np.linalg.norm(ref_xyz - c, axis=1))) for c in code_xyz]
    return ref_vals[order]


EX4, EY4 = np.array([0.0, 1.2, 1.5, 0.1]), np.array([0.0, 0.1, 1.0, 0.8])
EX8 = np.array([0.0, 2.0, 2.2, -0.1, 1.0, 2.15, 1.1, -0.05])
EY8 = np.array([0.0, 0.1, 1.8, 1.6, 0.0, 0.95, 1.75, 0.8])
EXH = np.array([0, 1, 1.1, 0, 0, 1, 1.1, 0.05]) * 1.3
EYH = np.array([0, 0, 1, 1.05, 0, 0.05, 1, 1]) * 0.9
EZH = np.array([0, 0.05, 0, 0, 1, 1, 1.1, 1]) * 1.1


def flw_iso(name, shape, X, ep, D, n, t):
    nn = X.shape[0]
    Q = 15.0
    pts = iso_points(shape, X, n)
    K = sum(B.T @ D @ B * t * dv for N, B, dv, _ in pts)
    f = sum(np.outer(N, Q) * t * dv for N, B, dv, _ in pts)
    args = [X[:, 0], X[:, 1]] + ([X[:, 2]] if X.shape[1] == 3 else [])
    Kc, fc = getattr(cfc, name + 'e')(*args, ep, D, [Q])
    same(f'{name}e Ke n={n}', K, Kc)
    same(f'{name}e fe n={n}', f, fc)
    a = np.linspace(20, 30, nn) + np.arange(nn) ** 1.5
    grad = np.array([B @ a for _, B, _, _ in pts])
    xyz = np.array([c for *_, c in pts])
    es, et, eci = getattr(cfc, name + 's')(*args, ep, D, a)
    same(f'{name}s eci n={n} (same points)', np.sort(xyz, axis=0), np.sort(np.asarray(eci), axis=0))
    same(f'{name}s et n={n}', match_rows(xyz, np.asarray(eci), grad), et)
    same(f'{name}s es n={n}', match_rows(xyz, np.asarray(eci), -(D @ grad.T).T), es)


@check
def flw2i4():
    for n in (1, 2, 3):
        flw_iso('flw2i4', N_q4, np.column_stack([EX4, EY4]), [0.2, n], DK, n, 0.2)


@check
def flw2i8():
    for n in (1, 2, 3):
        flw_iso('flw2i8', N_q8, np.column_stack([EX8, EY8]), [0.2, n], DK, n, 0.2)


@check
def flw3i8():
    D3 = m([2.0, 0.3, 0.1], [0.3, 1.5, 0.2], [0.1, 0.2, 1.1])
    for n in (1, 2, 3):
        if cfc.flw3i8e(EXH, EYH, EZH, [n], D3) is None:
            RESULTS.append((f'flw3i8e n={n}', False, 'returns None: not implemented'))
            continue
        flw_iso('flw3i8', N_h8, np.column_stack([EXH, EYH, EZH]), [n], D3, n, 1.0)


# ---------------------------------------------------------------- solids 2D
Ey_, nu_ = 2.0e9, 0.3


def hooke_doc(ptype, E_, v):
    if ptype == 1:
        return E_ / (1 - v**2) * m([1, v, 0], [v, 1, 0], [0, 0, (1 - v) / 2])
    if ptype in (2, 3):
        return E_ / ((1 + v) * (1 - 2 * v)) * m([1 - v, v, v, 0], [v, 1 - v, v, 0],
                                                [v, v, 1 - v, 0], [0, 0, 0, (1 - 2 * v) / 2])
    D = np.zeros((6, 6))
    D[:3, :3] = v
    np.fill_diagonal(D[:3, :3], 1 - v)
    D[3:, 3:] = np.eye(3) * (1 - 2 * v) / 2
    return E_ / ((1 + v) * (1 - 2 * v)) * D


@check
def hooke():
    for pt in (1, 2, 3, 4):
        same(f'hooke ptype={pt}', hooke_doc(pt, Ey_, nu_), cfc.hooke(pt, Ey_, nu_))


def reduce_D(D, ptype):
    """The page's rule: plane stress condenses rows 3, 5, 6; plane strain keeps 1, 2, 4."""
    n = D.shape[0]
    if n == 3:
        return D
    keep = [0, 1, 3]
    if ptype == 2:
        return D[np.ix_(keep, keep)]
    cond = [i for i in range(n) if i not in keep]
    return D[np.ix_(keep, keep)] - D[np.ix_(keep, cond)] @ np.linalg.solve(
        D[np.ix_(cond, cond)], D[np.ix_(cond, keep)])


def plant_doc(ex, ey):
    C = np.zeros((6, 6))
    for i in range(3):
        C[2 * i] = [1, ex[i], ey[i], 0, 0, 0]
        C[2 * i + 1] = [0, 0, 0, 1, ex[i], ey[i]]
    Bb = m([0, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 1], [0, 0, 1, 0, 1, 0])
    A_ = 0.5 * np.linalg.det(np.column_stack([np.ones(3), ex, ey]))
    return np.linalg.inv(C), Bb, A_


def full_strain(D, ptype, e3):
    """Expand [exx eyy gxy] to the size of D, as plants returns it."""
    n = D.shape[0]
    if n == 3:
        return e3
    e = np.zeros(n)
    e[[0, 1, 3]] = e3
    if ptype == 1 and n > 3:
        cond = [i for i in range(n) if i not in (0, 1, 3)]
        e[cond] = -np.linalg.solve(D[np.ix_(cond, cond)], D[np.ix_(cond, [0, 1, 3])] @ e3)
    return e


@check
def plante():
    t = 0.05
    b = np.array([1.0e3, -2.0e3])
    Ci, Bb, A_ = plant_doc(EXT, EYT)
    for ptype, Dfull in ((1, hooke_doc(1, Ey_, nu_)), (2, hooke_doc(2, Ey_, nu_)),
                         (1, hooke_doc(4, Ey_, nu_)), (2, hooke_doc(4, Ey_, nu_))):
        D = reduce_D(Dfull, ptype)
        K = Ci.T @ Bb.T @ D @ Bb @ Ci * t * A_
        f = A_ * t / 3 * np.tile(b, 3).reshape(-1, 1)
        Kc, fc = cfc.plante(EXT, EYT, [ptype, t], Dfull, b)
        lbl = f'ptype={ptype} D{Dfull.shape[0]}x{Dfull.shape[0]}'
        same(f'plante Ke {lbl}', K, Kc)
        same(f'plante fe {lbl}', f, fc)


@check
def plants():
    t = 0.05
    Ci, Bb, A_ = plant_doc(EXT, EYT)
    ed = np.array([1e-4, -2e-4, 3e-4, 0.5e-4, -1e-4, 2e-4])
    for ptype, Dfull in ((1, hooke_doc(1, Ey_, nu_)), (2, hooke_doc(2, Ey_, nu_)),
                         (1, hooke_doc(4, Ey_, nu_)), (2, hooke_doc(4, Ey_, nu_))):
        e3 = Bb @ Ci @ ed
        eps = full_strain(Dfull, ptype, e3)
        sig = Dfull @ eps
        es, et = cfc.plants(EXT, EYT, [ptype, t], Dfull, ed)
        lbl = f'ptype={ptype} D{Dfull.shape[0]}x{Dfull.shape[0]}'
        same(f'plants et {lbl}', eps.reshape(1, -1), et)
        same(f'plants es {lbl}', sig.reshape(1, -1), es)
        if ptype == 1 and Dfull.shape[0] > 3:
            same(f'plants sigma_zz = 0 {lbl}', 0.0, np.ravel(es)[2] / np.abs(sig).max(), atol=1e-12)


@check
def plantf():
    t = 0.05
    Ci, Bb, A_ = plant_doc(EXT, EYT)
    es = np.array([[2.0e6, -1.0e6, 0.5e6]])
    f = Ci.T @ Bb.T @ es.ravel() * t * A_
    same('plantf ef (3 stress comps)', f.reshape(1, -1), cfc.plantf(EXT, EYT, [1, t], es))
    es4 = np.array([[2.0e6, -1.0e6, 0.3e6, 0.5e6]])
    same('plantf ef (4 stress comps)', f.reshape(1, -1), cfc.plantf(EXT, EYT, [2, t], es4))
    es6 = np.array([[2.0e6, -1.0e6, 0.3e6, 0.5e6, 0.1e6, -0.2e6]])
    try:
        same('plantf ef (6 stress comps, as from plants with a 6x6 D)', f.reshape(1, -1),
             cfc.plantf(EXT, EYT, [2, t], es6))
    except ValueError as exc:
        RESULTS.append(('plantf ef (6 stress comps, as from plants with a 6x6 D)', False, str(exc)))


def planq_doc(ex, ey, ptype, t, Dfull, b):
    xc, yc = ex.mean(), ey.mean()
    D = reduce_D(Dfull, ptype)
    K, f, parts = np.zeros((10, 10)), np.zeros((10, 1)), []
    for i, j in ((0, 1), (1, 2), (2, 3), (3, 0)):
        tx, ty = np.array([ex[i], ex[j], xc]), np.array([ey[i], ey[j], yc])
        Ci, Bb, A_ = plant_doc(tx, ty)
        dofs = [2 * i, 2 * i + 1, 2 * j, 2 * j + 1, 8, 9]
        K[np.ix_(dofs, dofs)] += Ci.T @ Bb.T @ D @ Bb @ Ci * t * A_
        f[dofs] += A_ * t / 3 * np.tile(b, 3).reshape(-1, 1)
        parts.append((dofs, Ci, Bb, A_))
    return K, f, parts


@check
def planqe():
    t, b = 0.05, np.array([1.0e3, -2.0e3])
    for ptype, Dfull in ((1, hooke_doc(1, Ey_, nu_)), (2, hooke_doc(2, Ey_, nu_))):
        K, f, _ = planq_doc(EXQ, EYQ, ptype, t, Dfull, b)
        i, c = slice(0, 8), slice(8, 10)
        Kc = K[i, i] - K[i, c] @ np.linalg.solve(K[c, c], K[c, i])
        fc = f[i] - K[i, c] @ np.linalg.solve(K[c, c], f[c])
        Kl, fl = cfc.planqe(EXQ, EYQ, [ptype, t], Dfull, b)
        same(f'planqe Ke ptype={ptype}', Kc, Kl)
        same(f'planqe fe ptype={ptype}', fc, fl)


@check
def planqs():
    t, b = 0.05, np.array([1.0e3, -2.0e3])
    ed = np.array([1e-4, -2e-4, 3e-4, 0.5e-4, -1e-4, 2e-4, 0.7e-4, 0.1e-4])
    for ptype, Dfull in ((1, hooke_doc(1, Ey_, nu_)), (2, hooke_doc(2, Ey_, nu_))):
        K, f, parts = planq_doc(EXQ, EYQ, ptype, t, Dfull, b)
        c = slice(8, 10)
        ac = np.linalg.solve(K[c, c], f[c].ravel() - K[c, :8] @ ed)
        a = np.concatenate([ed, ac])
        eps = np.array([full_strain(Dfull, ptype, Bb @ Ci @ a[d]) for d, Ci, Bb, _ in parts])
        A_ = np.array([p_[3] for p_ in parts])
        et_d = A_ @ eps / A_.sum()
        es_d = A_ @ (Dfull @ eps.T).T / A_.sum()
        es, et = cfc.planqs(EXQ, EYQ, [ptype, t], Dfull, ed, b)
        same(f'planqs et (area weighted) ptype={ptype}', et_d, et)
        same(f'planqs es (area weighted) ptype={ptype}', es_d, es)


def B_plane(Bg):
    """Strain matrix [exx eyy gxy] from shape-function gradients (2 x nn)."""
    nn = Bg.shape[1]
    B = np.zeros((3, 2 * nn))
    B[0, 0::2] = Bg[0]
    B[1, 1::2] = Bg[1]
    B[2, 0::2] = Bg[1]
    B[2, 1::2] = Bg[0]
    return B


def Nmat_plane(N):
    nn = len(N)
    Nm = np.zeros((2, 2 * nn))
    Nm[0, 0::2] = N
    Nm[1, 1::2] = N
    return Nm


def plani_check(name, shape, X, fs=True):
    t, b = 0.05, np.array([1.0e3, -2.0e3])
    nn = X.shape[0]
    ed = 1e-4 * np.sin(np.arange(1, 2 * nn + 1))
    for n in (1, 2, 3):
        for ptype, Dfull in ((1, hooke_doc(1, Ey_, nu_)), (2, hooke_doc(2, Ey_, nu_)),
                             (1, hooke_doc(4, Ey_, nu_))):
            D = reduce_D(Dfull, ptype)
            pts = iso_points(shape, X, n)
            K = sum(B_plane(B).T @ D @ B_plane(B) * t * dv for N, B, dv, _ in pts)
            f = sum(Nmat_plane(N).T @ b * t * dv for N, B, dv, _ in pts).reshape(-1, 1)
            lbl = f'n={n} ptype={ptype} D{Dfull.shape[0]}'
            res = getattr(cfc, name + 'e')(X[:, 0], X[:, 1], [ptype, t, n], Dfull, b)
            if res is None:
                RESULTS.append((f'{name}e {lbl}', False, 'returns None'))
                continue
            Kc, fc = res
            same(f'{name}e Ke {lbl}', K, Kc)
            same(f'{name}e fe {lbl}', f, fc)
            if not fs:
                continue
            eps = np.array([full_strain(Dfull, ptype, B_plane(B) @ ed) for _, B, _, _ in pts])
            xyz = np.array([c for *_, c in pts])
            out = getattr(cfc, name + 's')(X[:, 0], X[:, 1], [ptype, t, n], Dfull, ed)
            if len(out) == 3:
                es, et, eci = out
                order = match_rows(xyz, np.asarray(eci), np.arange(len(pts)))
            else:           # no eci: find the code's point order from the strains
                es, et = out
                et = np.atleast_2d(et)
                order = np.array([int(np.argmin(np.linalg.norm(eps - r, axis=1))) for r in et])
                ORDERS[(name, n)] = order
            same(f'{name}s et {lbl}', eps[order], et)
            same(f'{name}s es {lbl}', (Dfull @ eps[order].T).T, es)


@check
def plani4():
    plani_check('plani4', N_q4, np.column_stack([EX4, EY4]))


def B_solid(Bg):
    nn = Bg.shape[1]
    B = np.zeros((6, 3 * nn))
    for i in range(3):
        B[i, i::3] = Bg[i]
    B[3, 0::3], B[3, 1::3] = Bg[1], Bg[0]
    B[4, 0::3], B[4, 2::3] = Bg[2], Bg[0]
    B[5, 1::3], B[5, 2::3] = Bg[2], Bg[1]
    return B


@check
def soli8():
    X = np.column_stack([EXH, EYH, EZH])
    D = hooke_doc(4, Ey_, nu_)
    b = np.array([1.0e3, -2.0e3, 0.5e3])
    ed = 1e-4 * np.sin(np.arange(1, 25))
    for n in (1, 2, 3):
        pts = iso_points(N_h8, X, n)
        K = sum(B_solid(B).T @ D @ B_solid(B) * dv for N, B, dv, _ in pts)
        f = sum(np.kron(N, np.eye(3)).T @ b * dv for N, B, dv, _ in pts).reshape(-1, 1)
        res = cfc.soli8e(EXH, EYH, EZH, [n], D, b)
        if res is None:
            RESULTS.append((f'soli8e n={n}', False, 'returns None'))
            continue
        same(f'soli8e Ke n={n}', K, res[0])
        same(f'soli8e fe n={n}', f, res[1])
        eps = np.array([B_solid(B) @ ed for _, B, _, _ in pts])
        xyz = np.array([c for *_, c in pts])
        et, es, eci = cfc.soli8s(EXH, EYH, EZH, [n], D, ed)
        order = match_rows(xyz, np.asarray(eci), np.arange(len(pts)))
        same(f'soli8s eci n={n} (same points)', xyz[order], eci)
        same(f'soli8s et n={n}', eps[order], et)
        same(f'soli8s es n={n}', (D @ eps[order].T).T, es)


# ---------------------------------------------------------------- plates
def platre_doc(ex, ey, t, D, qz):
    a, b = (ex[2] - ex[0]) / 2, (ey[2] - ey[0]) / 2

    def Nb(x, y):
        return np.array([1, x, y, x**2, x * y, y**2, x**3, x**2 * y, x * y**2, y**3,
                         x**3 * y, x * y**3])

    def dNdx(x, y):
        return np.array([0, 1, 0, 2 * x, y, 0, 3 * x**2, 2 * x * y, y**2, 0, 3 * x**2 * y, y**3])

    def dNdy(x, y):
        return np.array([0, 0, 1, 0, x, 2 * y, 0, x**2, 2 * x * y, 3 * y**2, x**3, 3 * x * y**2])

    def Bb(x, y):
        return m([0, 0, 0, 2, 0, 0, 6 * x, 2 * y, 0, 0, 6 * x * y, 0],
                 [0, 0, 0, 0, 0, 2, 0, 0, 2 * x, 6 * y, 0, 6 * x * y],
                 [0, 0, 0, 0, 2, 0, 0, 4 * x, 4 * y, 0, 6 * x**2, 6 * y**2])
    # rows of C: w, dw/dy, -dw/dx at the corners (-a,-b), (a,-b), (a,b), (-a,b)
    C = []
    for x, y in ((-a, -b), (a, -b), (a, b), (-a, b)):
        C += [Nb(x, y), dNdy(x, y), -dNdx(x, y)]
    C = np.array(C, float)
    page_row2 = np.array([0, 0, 1, 0, -a, -2 * b, 0, a**2, 2 * a * b, 3 * b**2, -a**3, -3 * a * b**2])
    page_row3 = np.array([0, -1, 0, 2 * a, b, 0, -3 * a**2, -2 * a * b, -b**2, 0, 3 * a**2 * b, b**3])
    assert np.allclose(C[1], page_row2) and np.allclose(C[2], page_row3)
    Ci = np.linalg.inv(C)
    g, w = gauss(4)
    Dt = t**3 / 12 * D
    I = sum(Bb(a * xi, b * et).T @ Dt @ Bb(a * xi, b * et) * wi * wj * a * b
            for xi, wi in zip(g, w) for et, wj in zip(g, w))
    fI = sum(Nb(a * xi, b * et) * qz * wi * wj * a * b for xi, wi in zip(g, w) for et, wj in zip(g, w))
    return Ci.T @ I @ Ci, (Ci.T @ fI).reshape(-1, 1)


@check
def platre():
    ex, ey, t, qz = np.array([0.2, 1.4, 1.4, 0.2]), np.array([0.1, 0.1, 0.9, 0.9]), 0.02, -1.0e3
    D = hooke_doc(1, Ey_, nu_)
    K, f = platre_doc(ex, ey, t, D, qz)
    Lx, Ly = ex[2] - ex[0], ey[2] - ey[0]
    f_page = qz * Lx * Ly * np.array([1 / 4, Ly / 24, -Lx / 24, 1 / 4, Ly / 24, Lx / 24,
                                      1 / 4, -Ly / 24, Lx / 24, 1 / 4, -Ly / 24, -Lx / 24])
    same('platre fe closed form = integral', f_page.reshape(-1, 1), f)
    Kc, fc = cfc.platre(ex, ey, [t], D, qz)      # eq=[qz] fails: list * float
    same('platre Ke', K, Kc)
    same('platre fe', f, fc)


# ---------------------------------------------------------------- system functions
KS = m([4, -2, 0, 0], [-2, 5, -2, 0], [0, -2, 4, -1], [0, 0, -1, 3])
MS = np.diag([2.0, 1.0, 1.5, 1.0])


@check
def eigen():
    L, X = cfc.eigen(KS, MS)
    L, X = np.ravel(L), np.asarray(X)
    same('eigen K X = M X diag(L)', KS @ X, MS @ X @ np.diag(L))
    same('eigen X^T M X = I', np.eye(4), X.T @ MS @ X)
    RESULTS.append(('eigen eigenvalues ascending', bool(np.all(np.diff(L) > 0)), str(np.round(L, 4))))
    L2, X2 = cfc.eigen(KS, MS, np.array([1, 4]))
    keep = [1, 2]
    Lr = np.sort(np.linalg.eigvals(np.linalg.solve(MS[np.ix_(keep, keep)], KS[np.ix_(keep, keep)])).real)
    same('eigen with b removes dofs 1 and 4', Lr, np.ravel(L2))


@check
def statcon():
    f = np.array([[1.0], [2.0], [3.0], [4.0]])
    K1, f1 = cfc.statcon(KS, f, np.array([[2], [4]]))
    r, c = [0, 2], [1, 3]
    Kd = KS[np.ix_(r, r)] - KS[np.ix_(r, c)] @ np.linalg.solve(KS[np.ix_(c, c)], KS[np.ix_(c, r)])
    fd = f[r] - KS[np.ix_(r, c)] @ np.linalg.solve(KS[np.ix_(c, c)], f[c])
    same('statcon K1', Kd, K1)
    same('statcon f1', fd, f1)


@check
def solveq():
    f = np.array([[1.0], [2.0], [3.0], [4.0]])
    a, r = cfc.solveq(KS, f, np.array([1, 3]), np.array([0.1, -0.2]))
    same('solveq prescribed values', [0.1, -0.2], np.ravel(a)[[0, 2]])
    same('solveq r = K a - f', KS @ a - f, r)
    same('solveq r is zero at free dofs', [0, 0], np.ravel(r)[[1, 3]], atol=1e-12)


@check
def red():
    A_ = np.arange(1, 17, dtype=float).reshape(4, 4)
    same('red page example', m([1, 3], [9, 11]), cfc.red(A_, np.array([2, 4])))


@check
def gfunc():
    G_ = m([0, 0], [0.5, 2], [1.5, 1], [2, 0])
    t, g = cfc.gfunc(G_, 0.25)
    same('gfunc t: (t_N - t_1)/dt segments', np.arange(0, 2.0001, 0.25), np.ravel(t))
    same('gfunc g: linear interpolation', np.interp(np.arange(0, 2.0001, 0.25), G_[:, 0], G_[:, 1]),
         np.ravel(g))


# ---------------------------------------------------------------- MATLAB-only functions
# Results computed by calfem-matlab (mlonly.m) are compared with the pages.
ML = {}


def ml(name):
    if not ML:
        import os
        import scipy.io
        path = os.environ.get('CALFEM_ML_MAT', '')
        if not path or not os.path.exists(path):
            raise RuntimeError('set CALFEM_ML_MAT to the mlonly.mat file')
        ML.update(scipy.io.loadmat(path))
    return ML[name]


EXR, EYR = np.array([0.2, 1.4]), np.array([0.1, 0.9])
ED8 = 1e-4 * np.sin(np.arange(1, 9))


def rect_pts(ex, ey, n=2):
    """Gauss points over the rectangle in global coordinates."""
    g, w = gauss(n)
    a, b = (ex[1] - ex[0]) / 2, (ey[1] - ey[0]) / 2
    xc, yc = ex.mean(), ey.mean()
    return [(xc + a * xi, yc + b * et, wi * wj * a * b) for xi, wi in zip(g, w) for et, wj in zip(g, w)], a, b


def planre_N(ex, ey, x, y):
    x1, x3, y1, y3 = ex[0], ex[1], ey[0], ey[1]
    x2, x4, y2, y4 = x3, x1, y1, y3
    a, b = (x3 - x1) / 2, (y3 - y1) / 2
    c = 1 / (4 * a * b)
    N = np.array([c * (x - x2) * (y - y4), -c * (x - x1) * (y - y3),
                  c * (x - x4) * (y - y2), -c * (x - x3) * (y - y1)])
    dN = np.array([[c * (y - y4), -c * (y - y3), c * (y - y2), -c * (y - y1)],
                   [c * (x - x2), -c * (x - x1), c * (x - x4), -c * (x - x3)]])
    return N, dN


@check
def ml_planre():
    t, b = 0.05, np.array([1.0e3, -2.0e3])
    pts, a, bb = rect_pts(EXR, EYR)
    for tag, ptype, Dfull in (('1', 1, hooke_doc(1, Ey_, nu_)), ('2', 2, hooke_doc(2, Ey_, nu_)),
                              ('6', 1, hooke_doc(4, Ey_, nu_))):
        D = reduce_D(Dfull, ptype)
        K = sum(B_plane(planre_N(EXR, EYR, x, y)[1]).T @ D @ B_plane(planre_N(EXR, EYR, x, y)[1]) * t * w
                for x, y, w in pts)
        f = a * bb * t * np.tile(b, 4).reshape(-1, 1)
        same(f'planre Ke ({tag})', K, ml(f'planre_K{tag}'))
        same(f'planre fe ({tag})', f, ml(f'planre_f{tag}'))
    for tag, ptype, Dfull in (('1', 1, hooke_doc(1, Ey_, nu_)), ('2', 2, hooke_doc(2, Ey_, nu_))):
        dN = planre_N(EXR, EYR, EXR.mean(), EYR.mean())[1]
        eps = full_strain(Dfull, ptype, B_plane(dN) @ ED8)
        same(f'planrs et ({tag}) at the centre', eps.reshape(1, -1), ml(f'planrs_t{tag}'))
        same(f'planrs es ({tag}) at the centre', (Dfull @ eps).reshape(1, -1), ml(f'planrs_s{tag}'))


def plantce_B(a, b, v, x, y):
    c = 1 / (4 * a * b)
    dN14 = np.array([[-c * (b - y), c * (b - y), c * (b + y), -c * (b + y)],
                     [-c * (a - x), -c * (a + x), c * (a + x), c * (a - x)]])
    N5x, N5y = -2 * v * x / (8 * a * b), -2 * y / (8 * a * b)
    N6x, N6y = -2 * x / (8 * a * b), -2 * v * y / (8 * a * b)
    # rows of N^e as printed:
    #   u_x: N1  N5  N2 -N5  N3  N5  N4 -N5
    #   u_y: N6  N1 -N6  N2  N6  N3 -N6  N4
    sgn = np.array([1, -1, 1, -1])
    Nx_dx = np.zeros(8); Nx_dy = np.zeros(8); Ny_dx = np.zeros(8); Ny_dy = np.zeros(8)
    Nx_dx[0::2], Nx_dx[1::2] = dN14[0], sgn * N5x
    Nx_dy[0::2], Nx_dy[1::2] = dN14[1], sgn * N5y
    Ny_dx[0::2], Ny_dx[1::2] = sgn * N6x, dN14[0]
    Ny_dy[0::2], Ny_dy[1::2] = sgn * N6y, dN14[1]
    return np.vstack([Nx_dx, Ny_dy, Nx_dy + Ny_dx])


@check
def ml_plantce():
    t, b = 0.05, np.array([1.0e3, -2.0e3])
    a, bb = (EXR[1] - EXR[0]) / 2, (EYR[1] - EYR[0]) / 2
    g, w = gauss(3)
    for ptype in (1, 2):
        D = reduce_D(hooke_doc(ptype, Ey_, nu_), ptype)
        K = sum(plantce_B(a, bb, nu_, a * xi, bb * et).T @ D @ plantce_B(a, bb, nu_, a * xi, bb * et)
                * t * wi * wj * a * bb for xi, wi in zip(g, w) for et, wj in zip(g, w))
        same(f'plantce Ke ptype={ptype}', K, ml(f'plantce_K{ptype}'))
        same(f'plantce fe ptype={ptype}', a * bb * t * np.tile(b, 4).reshape(-1, 1), ml(f'plantce_f{ptype}'))
        # Page (after TH9): es/et always [xx yy zz xy]; plane stress gives eps_zz != 0.
        D6 = hooke_doc(4, Ey_, nu_)
        eps = full_strain(D6, ptype, plantce_B(a, bb, nu_, 0, 0) @ ED8)
        same(f'plantcs et ptype={ptype}', eps[:4], np.ravel(ml(f'plantcs_t{ptype}')))
        same(f'plantcs es ptype={ptype}', (D6 @ eps)[:4], np.ravel(ml(f'plantcs_s{ptype}')))


@check
def ml_plani8():
    t, b = 0.05, np.array([1.0e3, -2.0e3])
    X = np.column_stack([EX8, EY8])
    D = hooke_doc(1, Ey_, nu_)
    ed = 1e-4 * np.sin(np.arange(1, 17))
    for n in (1, 2, 3):
        pts = iso_points(N_q8, X, n)
        K = sum(B_plane(B).T @ D @ B_plane(B) * t * dv for N, B, dv, _ in pts)
        f = sum(Nmat_plane(N).T @ b * t * dv for N, B, dv, _ in pts).reshape(-1, 1)
        same(f'plani8e Ke n={n}', K, ml(f'plani8e_K{n}'))
        same(f'plani8e fe n={n}', f, ml(f'plani8e_f{n}'))
        xyz = np.array([c for *_, c in pts])
        order = match_rows(xyz, ml(f'plani8s_c{n}'), np.arange(len(pts)))
        eps = np.array([B_plane(B) @ ed for _, B, _, _ in pts])[order]
        same(f'plani8s et n={n}', eps, ml(f'plani8s_t{n}'))
        sig = ml(f'plani8s_s{n}')
        fi = sum(B_plane(pts[k][1]).T @ sig[i] * t * pts[k][2] for i, k in enumerate(order))
        same(f'plani8f ef n={n}', fi.reshape(1, -1), ml(f'plani8f_{n}'))


@check
def ml_plani4f():
    t = 0.05
    X = np.column_stack([EX4, EY4])
    for n in (1, 2, 3):
        pts = iso_points(N_q4, X, n)
        xyz = np.array([c for *_, c in pts])
        order = match_rows(xyz, ml(f'plani4s_c{n}'), np.arange(len(pts)))
        sig = ml(f'plani4s_s{n}')
        fi = sum(B_plane(pts[k][1]).T @ sig[i] * t * pts[k][2] for i, k in enumerate(order))
        same(f'plani4f ef n={n}', fi.reshape(1, -1), ml(f'plani4f_{n}'))


@check
def ml_soli8f():
    X = np.column_stack([EXH, EYH, EZH])
    for n in (2, 3):
        pts = iso_points(N_h8, X, n)
        xyz = np.array([c for *_, c in pts])
        order = match_rows(xyz, ml(f'soli8s_c{n}'), np.arange(len(pts)))
        sig = ml(f'soli8s_s{n}')
        fi = sum(B_solid(pts[k][1]).T @ sig[i] * pts[k][2] for i, k in enumerate(order))
        same(f'soli8f ef n={n}', fi.reshape(1, -1), ml(f'soli8f_{n}'))


@check
def ml_platrs():
    ex, ey, t = np.array([0.2, 1.4, 1.4, 0.2]), np.array([0.1, 0.1, 0.9, 0.9]), 0.02
    D = hooke_doc(1, Ey_, nu_)
    a, b = (ex[2] - ex[0]) / 2, (ey[2] - ey[0]) / 2
    ed = 1e-3 * np.sin(np.arange(1, 13))
    K, _ = platre_doc(ex, ey, t, D, 0.0)
    # rebuild C^-1 as in platre_doc, at the centre (x = y = 0 in the local system)
    def Nb_dd(x, y):
        return m([0, 0, 0, 2, 0, 0, 6 * x, 2 * y, 0, 0, 6 * x * y, 0],
                 [0, 0, 0, 0, 0, 2, 0, 0, 2 * x, 6 * y, 0, 6 * x * y],
                 [0, 0, 0, 0, 2, 0, 0, 4 * x, 4 * y, 0, 6 * x**2, 6 * y**2])
    C = []
    for x, y in ((-a, -b), (a, -b), (a, b), (-a, b)):
        C += [[1, x, y, x**2, x * y, y**2, x**3, x**2 * y, x * y**2, y**3, x**3 * y, x * y**3],
              [0, 0, 1, 0, x, 2 * y, 0, x**2, 2 * x * y, 3 * y**2, x**3, 3 * x * y**2],
              [0, -1, 0, -2 * x, -y, 0, -3 * x**2, -2 * x * y, -y**2, 0, -3 * x**2 * y, -y**3]]
    al = np.linalg.solve(np.array(C, float), ed)
    kap = Nb_dd(0, 0) @ al
    Mo = t**3 / 12 * D @ kap
    # V = [dMxx/dx + dMxy/dy, dMxy/dx + dMyy/dy] from the cubic terms
    h = 1e-6
    def Mat(x, y):
        return t**3 / 12 * D @ (Nb_dd(x, y) @ al)
    dMdx = (Mat(h, 0) - Mat(-h, 0)) / (2 * h)
    dMdy = (Mat(0, h) - Mat(0, -h)) / (2 * h)
    # Page (after TH10): V = -[dMxx/dx, dMyy/dy]; et = -kappa
    V = -np.array([dMdx[0], dMdy[1]])
    es_ml, et_ml = np.ravel(ml('platrs_s')), np.ravel(ml('platrs_t'))
    same('platrs et = -kappa at the centre', -kap, et_ml[:3])
    same('platrs es[:3] = M at the centre', Mo, es_ml[:3])
    same('platrs es[3:5] = V = -[dMxx/dx, dMyy/dy]', V, es_ml[3:5], rtol=1e-6)
    RESULTS.append(('platrs es size', es_ml.size == 5, f'{es_ml.size} columns (page: 5)'))


# ---------------------------------------------------------------- main
# Failures caused by known calfem-python bugs (review/findings.md, Step 5
# library findings). They are reported but do not fail the run; remove an
# entry when the library is fixed.
KNOWN_LIBRARY_BUGS = (
    'flw3i8e n=1',          # n=1 not implemented (returns None)
    'flw3i8e Ke n=3',       # wrong Gauss points for n=3
    'flw3i8e fe n=3',
    'flw3i8s eci n=3',
    'plantf ef (6 stress',  # Python plantf accepts only 3 or 4 stress components
)


def main():
    import os
    names = sys.argv[1:] or list(CHECKS)
    if not os.environ.get('CALFEM_ML_MAT') and not sys.argv[1:]:
        skipped = [n for n in names if n.startswith('ml_')]
        names = [n for n in names if not n.startswith('ml_')]
        print(f'CALFEM_ML_MAT not set: skipping the MATLAB-only checks {skipped}')
    for name in names:
        try:
            CHECKS[name]()
        except Exception as exc:  # report and continue
            RESULTS.append((name, False, f'{type(exc).__name__}: {exc}'))
            traceback.print_exc(limit=1)
    known = lambda label: label.startswith(KNOWN_LIBRARY_BUGS)
    bad = [r for r in RESULTS if not r[1]]
    for label, ok, info in RESULTS:
        tag = 'ok  ' if ok else ('KNOWN' if known(label) else 'FAIL')
        print(f"{tag} {label:32s} {info}")
    unexpected = [r for r in bad if not known(r[0])]
    fixed = [k for k in KNOWN_LIBRARY_BUGS if not any(r[0].startswith(k) for r in bad)
             and any(r[0].startswith(k) for r in RESULTS)]
    print(f'\n{len(RESULTS) - len(bad)}/{len(RESULTS)} agree, '
          f'{len(bad) - len(unexpected)} known library bugs, {len(unexpected)} unexpected failures')
    if fixed:
        print('known bugs that now pass (remove from KNOWN_LIBRARY_BUGS):', fixed)
    for k, v in ORDERS.items():
        print('point order', k, v)
    return 1 if unexpected else 0


if __name__ == '__main__':
    sys.exit(main())
