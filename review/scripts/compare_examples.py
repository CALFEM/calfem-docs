"""Compare the results of each Python example page with its MATLAB twin.

Runs the Python example pages (as run_examples.py does) and loads the MATLAB
workspaces saved by run_examples_ml.py (WORKDIR/<page>_ml.mat). Numeric
variables present on both sides are compared: same name, or the same name up to
case when that is unambiguous (``edof``/``Edof``). Arrays are squeezed before
comparison; an ``Edof``-style MATLAB matrix with a leading element-number
column is compared without that column. Matrices that agree up to the sign of
whole columns or rows (eigenvectors) count as agreeing; variables with
different shapes on the two sides hold different things and are listed but not
compared; loop counters are ignored.

Usage:

    python review/scripts/compare_examples.py MATLAB_WORKDIR [page ...]

Prints, per page, the variables that agree, differ, or cannot be compared.
Exit status 1 if any variable differs.
"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np
import scipy.io
import scipy.sparse

sys.path.insert(0, str(Path(__file__).parent))
import run_examples as R  # noqa: E402


def as_array(v):
    if scipy.sparse.issparse(v):
        v = v.toarray()
    if isinstance(v, (list, tuple)):
        try:
            v = np.array(v, dtype=float)
        except (TypeError, ValueError):
            return None
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        v = np.array(v, dtype=float)
    if isinstance(v, np.ndarray) and v.dtype.kind in "iuf":
        return np.squeeze(v.astype(float))
    return None


IGNORE = {"i", "j", "n"}  # loop counters: 0-based in Python


def close(py, ml):
    scale = max(np.abs(ml).max() if ml.size else 0, 1e-300)
    return (np.abs(py - ml).max() if ml.size else 0) <= 1e-6 * scale + 1e-12


def sign_flipped(py, ml):
    """Equal up to the sign of whole columns or rows (eigenvectors, modal coordinates)."""
    if py.ndim != 2:
        return False
    for axis in (0, 1):
        s = np.sign(np.sum(py * ml, axis=axis, keepdims=True))
        s[s == 0] = 1
        if close(py * s, ml):
            return True
    return False


def compare(py, ml):
    if py.shape != ml.shape:
        # Edof with element numbers in the first column
        if ml.ndim == 2 and py.ndim == 2 and ml.shape == (py.shape[0], py.shape[1] + 1):
            ml = ml[:, 1:]
        elif ml.ndim == 1 and py.ndim == 1 and ml.shape[0] == py.shape[0] + 1:
            ml = ml[1:]
        else:
            return "shape"
    if sign_flipped(py, ml):
        return "sign"
    scale = max(np.abs(ml).max() if ml.size else 0, 1e-300)
    err = np.abs(py - ml).max() if ml.size else 0
    if err > 1e-6 * scale + 1e-12:
        i = np.unravel_index(np.argmax(np.abs(py - ml)), py.shape)
        return f"max difference {err:.3g} at {tuple(int(x) for x in i)}: {py[i]:.6g} vs MATLAB {ml[i]:.6g}"
    return None


def main(argv):
    work = Path(argv[0])
    names = argv[1:] or sorted(
        p.stem[:-3] for p in work.glob("ex*_ml.mat")
        if (R.SOURCE / f"{p.stem[:-3]}.rst").exists()
    )
    import calfem.vis_mpl as cfv

    cfv.show_and_wait = lambda *a, **k: None
    R.plt.show = lambda *a, **k: None
    differs = 0
    for name in names:
        ns = {"__name__": "__main__"}
        with contextlib.redirect_stdout(io.StringIO()):
            if name in R.PREREQ:
                R.run_page(R.PREREQ[name], ns, [])
            R.run_page(name, ns, [])
        ml = {k: v for k, v in scipy.io.loadmat(work / f"{name}_ml.mat").items() if not k.startswith("__")}
        lower = {}
        for k in ml:
            lower.setdefault(k.lower(), []).append(k)
        same, diff, skipped = [], [], []
        for k, v in sorted(ns.items()):
            pv = as_array(v)
            if pv is None or k.startswith("_") or k in IGNORE:
                continue
            mk = k if k in ml else (lower.get(k.lower(), [None])[0] if len(lower.get(k.lower(), [])) == 1 else None)
            if mk is None:
                continue
            mv = as_array(ml[mk])
            if mv is None:
                skipped.append(k)
                continue
            why = compare(pv, mv)
            label = k if k == mk else f"{k}/{mk}"
            if why == "shape":
                skipped.append(f"{label} {pv.shape} vs {mv.shape}")
            elif why == "sign":
                same.append(label + " (up to signs)")
            elif why:
                diff.append(f"{k}: {why}")
            else:
                same.append(label)
        differs += bool(diff)
        print(f"{'DIFF' if diff else 'ok  '} {name}: {len(same)} agree ({', '.join(same)})")
        for d in diff:
            print(f"       {d}")
        if skipped:
            print(f"       not compared (different content): {', '.join(skipped)}")
    return 1 if differs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
