"""Compare function pages in the Python manual with what calfem-python exports.

Usage (needs numpy/scipy/matplotlib; point PYTHONPATH at the calfem-python src):

    PYTHONPATH=<calfem-python>/src MPLBACKEND=Agg python review/scripts/api_check.py source

The exit code is 1 when a page shows Python syntax for a function that
calfem-python does not export, so the script can run in CI. Functions without
a page are only listed.
"""
import importlib, inspect, re, sys
from pathlib import Path

src = Path(sys.argv[1] if len(sys.argv) > 1 else "source")
MODULES = ["calfem.core", "calfem.utils", "calfem.vis_mpl", "calfem.mesh", "calfem.geometry"]
GROUPS = ["material_functions", "spring_functions", "bar_functions", "heat_functions",
          "solid_functions", "beam_functions", "plate_functions", "system_functions",
          "graphics_functions", "utility_functions"]
# Pages whose file name differs from the function(s) they document.
PAGE_FUNCS = {"cfu_disp_hx": ["disp_h1", "disp_h2", "disp_h3"], "cfu_disp_array": ["disp_array"]}

import calfem
print("calfem imported from", calfem.__file__)
exported = set()
for m in MODULES:
    exported |= {n for n in dir(importlib.import_module(m)) if not n.startswith("_")}

def toctree_entries(text):
    """Document names listed in the toctrees of an rst file."""
    entries, inside, indent = [], False, 0
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(".. toctree::"):
            inside, indent = True, len(line) - len(line.lstrip())
        elif inside:
            if stripped and len(line) - len(line.lstrip()) <= indent:
                inside = False
            elif stripped and not stripped.startswith(":"):
                entries.append(stripped)
    return entries


documented = {}
for g in GROUPS:
    # function pages are listed in the toctree of their group page
    for page in toctree_entries((src / f"{g}.rst").read_text(encoding="utf-8")):
        documented[page] = g

print("\nDocumented but not exported by calfem-python:")
broken = []
for page, g in documented.items():
    names = PAGE_FUNCS.get(page, [page])
    if not all(n in exported for n in names):
        text = (src / f"{page}.rst").read_text(encoding="utf-8")
        # An Example section may show Python that uses other libraries
        # (fft/ifft use numpy.fft), so only the part before it counts.
        text = text.split(":Example:")[0]
        shows_python = bool(re.search(r"code(-block)?::\s*python|cf[cvu]\.\w+\(", text))
        print(f"  {g:20s} {page:12s} {'SHOWS PYTHON SYNTAX' if shows_python else 'matlab syntax only'}")
        if shows_python:
            broken.append(page)

core = importlib.import_module("calfem.core")
pub = sorted(n for n in dir(core) if not n.startswith("_")
             and inspect.isfunction(getattr(core, n)) and getattr(core, n).__module__ == "calfem.core")
covered = set(documented) | {n for v in PAGE_FUNCS.values() for n in v}
print(f"\ncalfem.core public functions ({len(pub)}) without a function page:")
print(" ", [n for n in pub if n not in covered])
print(f"\nPages with Python syntax for a missing function: {len(broken)}")
sys.exit(1 if broken else 0)
