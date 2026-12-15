# CALFEM manual review: findings log

Review of the Sphinx sources in `source/`, which build the Python and MATLAB
manuals. Each finding has an ID that later steps and commits can refer to.

**Severity:** **H** = wrong or misleading for readers, or breaks a build.
**M** = inconsistent or missing. **L** = cosmetic or tooling.
**Status:** `open` · `fixed` · `wontfix` · `question` (needs an author decision)

Baseline taken 2026-12-15 on `main` @ `76ea513`, against calfem-python @ `03bfb42` (local checkout).

---

## Step 0: Baseline

### How it was run

| Check | Command | Result |
|---|---|---|
| HTML, Python | `sphinx-build -E -b html source <out> -c source/conf_python -t python` | 0 warnings |
| HTML, MATLAB | same with `conf_matlab`, `-t matlab` | 0 warnings |
| Nitpicky HTML (`-n`) | as above plus `-n` | 16 warnings in each manual (see B2) |
| PDF, both | `sphinx-build -M latexpdf …` | exits 0, but **the PDFs are truncated** (see B3) |
| Example tests | `tests/test_*.py`, run with `calfem-dev-latest` env and `PYTHONPATH=<calfem-python>/src` | 10/12 run; 1 real failure, 1 encoding failure |

Re-run the structure checks with:

```
python -I review/scripts/inventory.py .
PYTHONPATH=<calfem-python>/src MPLBACKEND=Agg python review/scripts/api_check.py source
```

### Findings

| ID | Sev | Where | Finding | Status |
|---|---|---|---|---|
| B1 | – | both manuals | The HTML builds are clean (0 warnings). | ok |
| B2 | M | `exs_bar2.rst:154`, `exs_bar2_l.rst:120,175,214`, `exs_beam1.rst:113`, `exs_beam2.rst:157`, `exs_beambar2.rst:88,99,109,171`, `exs_flw_diff2.rst:162`, `exd_beam2_t.rst:40` | 16 `:func:` roles point at nothing, because function pages declare no `py:function` objects. They render as plain code, not links. `exs_bar2_l.rst:214` refers to `coord_extract`, but the manual documents `coordxtr` (see S6). The fix is either to change these to `:ref:` with the existing `.. _name:` labels, or to declare the functions. | open |
| B3 | H | LaTeX preamble (`conf_python/conf.py`, `conf_matlab/conf.py`) | **The PDF build is broken while reporting success.** xelatex stops with `! TeX capacity exceeded [input stack size=10000]` at the first table (`\sphinxhline` → `\color@sphinxTableRowColor`, the "Groups of functions" table in `introduction.rst`). Output is 4 pages (Python) and 7 pages (MATLAB), and `make latexpdf` still exits 0. This is most likely a preamble macro or package interaction (`xcolor` / `tcolorbox` loaded after Sphinx's table colouring). PDF output was turned off on Read the Docs in commit `59217fd`. **Resolution:** Caused by Sphinx 8.1.3's default `colorrows` table style with LaTeX 2026-06 (it fails even with the custom preamble removed). Set `latex_table_style = ['booktabs']` in both configs. `make-python.bat`/`make-matlab.bat` now scan the LaTeX log for `!` errors after `latexpdf` and exit 1, because Sphinx's Windows `latex\make.bat` swallows latexmk's exit code. | fixed |
| B4 | M | `conf_matlab/conf.py:159-161` | The MATLAB `latex_documents` setting still writes `calfem-python.tex`, titled **"CALFEM for Python"**. **Resolution:** Now `calfem-matlab.tex`, titled "CALFEM for MATLAB". | fixed |
| B5 | M | `conf_python/conf.py` vs `conf_matlab/conf.py` vs `index.rst` | The author lists differ. Python and `index.rst` name 15 people. MATLAB names 11; Carlsson, Heyden, A. Olsson, Peterson and Serrano are missing. | question |
| B6 | L | LaTeX preamble | fancyhdr warning: the `E` footer option is used without the `twoside` option. | open |
| T1 | H | `exd_beam2_m.rst:112,118`, `tests/test_exd_beam2_m.py:60` | The example runs `k, m, c = cfc.beam2de(Ex[i], Ey[i], epv)` with a 4-value `ep`, so `beam2de` returns only `Ke, Me` and the example raises `ValueError`. Fix: unpack two values, or pass a 6-value `ep` with damping `a, b`. The MATLAB `_ml` version should be checked too. | open |
| T2 | L | `tests/test_exs_flw_diff2.py` | The script prints Unicode superscripts (`⁻`, `²`) and crashes on a cp1252 Windows console. It passes with `PYTHONIOENCODING=utf-8`. | open |
| T3 | M | `tests/` | The tests contain **no assertions**: they only show that the example code runs, not that the printed results match the manual. Address this in Step 6. | open |
| T4 | L | `README.md`, `requirements.txt` | Nothing documents how to run the tests. `sphinx-env` has neither numpy nor calfem. | open |
| T5 | M | `exn_bar2g`, `exn_beam2g`, `exn_beam2g_b` | These three examples have no tests. | open |
| L1 | M | calfem-python `core.py` `beam2de` (~L2401) | *(Library, not the docs.)* Leftover debug `print("E, A, I, m, a, b, L")` statements. Any `ep` size other than 4 or 6 raises `UnboundLocalError` instead of a clear error. | open |

---

## Step 1: Inventory and structure

### How the manuals are assembled

* `index.rst` has a toctree of 12 chapters. Chapters pull in function pages with
  `.. include::`. Toctrees are not used for that, so pages are listed in the
  configs' `exclude_patterns` and nothing appears orphaned.
* Python manual: **147** source files (125 top level + 22 `mesh_api/`).
  MATLAB manual: **141**.
* Python-only: the 15 Python examples, `general_purpose_python`, and
  `utility_functions` (`cfu_disp_hx`, `cfu_disp_array`).
  MATLAB-only: the 12 `_ml` examples and `general_purpose_matlab`.
* No file is in neither manual. No file is pulled in twice. All `*e`/`*s` element pairs are complete.

### Findings

| ID | Sev | Where | Finding | Status |
|---|---|---|---|---|
| S1 | M | `incoming/250925/` | A stale snapshot. All 130 files exist in `source/`; 10 are identical and every one that differs is older. `source/` has 8 files that `incoming` lacks. Nothing in it is newer. **Recommendation:** delete it, or move it to an archive branch. **Resolution:** Ignored by decision (2026-12-15). | wontfix |
| S2 | H | `mesh_functions.rst` + 22 `mesh_api/*.rst` | The **mesh functions chapter appears in the MATLAB manual**, but it documents the Python-only GMSH library (`calfem.mesh`, `calfem.geometry`, `calfem.vis_mpl`). Its own first line says it is for Python. Wrap it in `only:: python` or exclude it in `conf_matlab`, as is already done for `utility_functions`. | open |
| S3 | H | `mises.rst`, `dmises.rst`, `elprinc2.rst` | The Python manual shows **Python syntax for functions that don't exist** in calfem-python (`cfc.mises`, `cfc.dmises`, `cfv.elprinc2`). **Resolution:** The Python syntax blocks are removed and the pages carry the MATLAB-only note (see S4). The Python syntax that was removed is in git history. | fixed |
| S4 | H | 18 pages, see below | The Python manual includes pages for functions that calfem-python doesn't provide, with MATLAB syntax only and no note saying so: `planre planrs plantce plantcs plani4f plani8e plani8s plani8f soli8f platrs dyna2 dyna2f fft freqresp ifft ritz spectra sweep`. **Decision needed:** hide them in the Python manual, or keep them with a "MATLAB only" note. **Resolution:** Decision: keep the pages with a note. `source/_snippets/matlab_only.rst` (shown only with `only:: python`) is included under the heading of all 19 pages: the 18 listed here except `fft`/`ifft`, plus `mises`, `dmises`, `elprinc2`. `fft`/`ifft` get a dedicated note pointing to `numpy.fft.fft`/`ifft`. | fixed |
| S5 | M | `fft.rst` vs `ifft.rst` | `ifft` is wrapped in `only:: matlab` but `fft` is not. The Python manual therefore shows `fft` (MATLAB syntax, not in calfem-python) without `ifft`. The S4 decision covers this. **Resolution:** `ifft` is no longer wrapped in `only:: matlab`, so it appears in both manuals. The `dyna2f` See-also list is merged into one. | fixed |
| S6 | M | calfem-python `core.py` | Public `calfem.core` functions with no page: **`coord_extract`**, **`extract_eldisp`** (documented only under its alias `extract_ed`), **`spsolveq`**, **`effmises`**, **`stress2nodal`**, **`beam2crd`**, **`create_dofs`/`createdofs`**, `dof_hash`, `enable/disable_friendly_errors`, `easy_on/off`. Internal helpers such as `error`, `info`, `user_warning`, `check_length`, `check_list_array`, `c_mul`, `beam2crd_old`, `dofHash` and `extractEldisp` are public but probably shouldn't be (library question). `coordxtr` exists only in `core_compat`; check which name the Python manual should use. | question |
| S7 | M | function pages | The section order varies (see table below). `dyna2` has no `:Purpose:`. 6 system pages have an `:Example:` and the other 15 don't. `mises`/`dmises` use `:Note:`. Field headings are written inconsistently: `:Purpose:` followed by an indented body vs a body on the next line, and some pages repeat the section per language. | open |
| S8 | M | examples | `exd_beam2_b/t/tr` (and their `_ml` versions) have no `:Example:` section, but `exd_beam2_m` does. | open |
| S9 | L | 24 files | Mixed `.. code::` (54 files) and `.. code-block::` (95 files) directives, 24 files use both. Pick one. Note that some MATLAB-syntax blocks sit in pages that are shared by both manuals. | open |
| S10 | L | `exn_*` | The three nonlinear examples are Python-only. That is probably intentional, but `examples.rst` doesn't say so. | question |
| S11 | L | `introduction.rst` | 6 `only:: python` blocks against 5 `only:: matlab` blocks. Check in Step 3 (parity). | open |

### Section-order patterns (from `inventory.py`)

| Count | Order | Pages |
|---:|---|---|
| 62 | Purpose › Syntax › Description › Theory | all element pages, `hooke`, `scalfact2` |
| 21 | Purpose › Syntax › Description | system/graphics/utility functions |
| 21 | Purpose › Description › Example | most examples |
| 6 | Purpose › Syntax › Description › Example | `dyna2f extract_ed freqresp red spectra sweep` |
| 6 | Purpose › Description | `exd_beam2_b/t/tr` (+ `_ml`) |
| 2 | Purpose › Syntax › Description › Note | `mises dmises` |
| 1 | Syntax › Description | `dyna2` |

`scalfact2` (a graphics function) is grouped with the element pages because it has a `:Theory:` section. Check that this is intended.

---

## Decisions needed before Step 2

1. **S4/S5:** In the Python manual, should functions without a Python implementation be hidden, or shown with a "MATLAB only" note?
2. **S1:** Delete `incoming/250925/`?
3. **B5:** Which author list is correct for each manual?
4. **B3:** Is the PDF manual still a deliverable? If so, fixing the preamble comes first, because the Step 5 and 7 reviews need the PDF.
