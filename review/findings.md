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
| B2 | M | `exs_bar2.rst:154`, `exs_bar2_l.rst:120,175,214`, `exs_beam1.rst:113`, `exs_beam2.rst:157`, `exs_beambar2.rst:88,99,109,171`, `exs_flw_diff2.rst:162`, `exd_beam2_t.rst:40` | 16 `:func:` roles point at nothing, because function pages declare no `py:function` objects. They render as plain code, not links. `exs_bar2_l.rst:214` refers to `coord_extract`, but the manual documents `coordxtr` (see S6). The fix is either to change these to `:ref:` with the existing `.. _name:` labels, or to declare the functions. **Resolution:** R1: all 16 now use `:ref:`; `coord_extract` links to the `coordxtr` page. Nitpicky builds: 0 warnings. | fixed |
| B3 | H | LaTeX preamble (`conf_python/conf.py`, `conf_matlab/conf.py`) | **The PDF build is broken while reporting success.** xelatex stops with `! TeX capacity exceeded [input stack size=10000]` at the first table (`\sphinxhline` → `\color@sphinxTableRowColor`, the "Groups of functions" table in `introduction.rst`). Output is 4 pages (Python) and 7 pages (MATLAB), and `make latexpdf` still exits 0. This is most likely a preamble macro or package interaction (`xcolor` / `tcolorbox` loaded after Sphinx's table colouring). PDF output was turned off on Read the Docs in commit `59217fd`. **Resolution:** Caused by Sphinx 8.1.3's default `colorrows` table style with LaTeX 2026-06 (it fails even with the custom preamble removed). Set `latex_table_style = ['booktabs']` in both configs. `make-python.bat`/`make-matlab.bat` now scan the LaTeX log for `!` errors after `latexpdf` and exit 1, because Sphinx's Windows `latex\make.bat` swallows latexmk's exit code. | fixed |
| B4 | M | `conf_matlab/conf.py:159-161` | The MATLAB `latex_documents` setting still writes `calfem-python.tex`, titled **"CALFEM for Python"**. **Resolution:** Now `calfem-matlab.tex`, titled "CALFEM for MATLAB". | fixed |
| B5 | M | `conf_python/conf.py` vs `conf_matlab/conf.py` vs `index.rst` | The author lists differ. Python and `index.rst` name 15 people. MATLAB names 11; Carlsson, Heyden, A. Olsson, Peterson and Serrano are missing. Decision: the 15 names everywhere; `conf_matlab` now has the same list. | fixed |
| B6 | L | LaTeX preamble | fancyhdr warning: the `E` footer option is used without the `twoside` option. | fixed (step 8: one-sided `[R]`/`[L]` specifiers; the header now shows the chapter, it was empty) |
| T1 | H | `exd_beam2_m.rst:112,118`, `tests/test_exd_beam2_m.py:60` | The example runs `k, m, c = cfc.beam2de(Ex[i], Ey[i], epv)` with a 4-value `ep`, so `beam2de` returns only `Ke, Me` and the example raises `ValueError`. Fix: unpack two values, or pass a 6-value `ep` with damping `a, b`. The MATLAB `_ml` version should be checked too. Fixed in Step 6: `k, m = cfc.beam2de(...)`; MATLAB always returns `Ce`, so its page is correct. | fixed |
| T2 | L | `tests/test_exs_flw_diff2.py` | The script prints Unicode superscripts (`⁻`, `²`) and crashes on a cp1252 Windows console. It passes with `PYTHONIOENCODING=utf-8`. | fixed (step 8: `tests/` removed, E16) |
| T3 | M | `tests/` | The tests contain **no assertions**: they only show that the example code runs, not that the printed results match the manual. Address this in Step 6. Step 6: `review/scripts/run_examples.py` runs the pages themselves and compares the printed output. | fixed |
| T4 | L | `README.md`, `requirements.txt` | Nothing documents how to run the tests. `sphinx-env` has neither numpy nor calfem. | fixed (step 8: README section "Checks") |
| T5 | M | `exn_bar2g`, `exn_beam2g`, `exn_beam2g_b` | These three examples have no tests. Covered by `run_examples.py`. | fixed |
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
| S2 | H | `mesh_functions.rst` + 22 `mesh_api/*.rst` | The **mesh functions chapter appears in the MATLAB manual**, but it documents the Python-only GMSH library (`calfem.mesh`, `calfem.geometry`, `calfem.vis_mpl`). Its own first line says it is for Python. Wrap it in `only:: python` or exclude it in `conf_matlab`, as is already done for `utility_functions`. Step 3: `mesh_functions.rst` is in the MATLAB `exclude_patterns`; the MATLAB PDF drops from 249 to 220 pages. | fixed |
| S3 | H | `mises.rst`, `dmises.rst`, `elprinc2.rst` | The Python manual shows **Python syntax for functions that don't exist** in calfem-python (`cfc.mises`, `cfc.dmises`, `cfv.elprinc2`). **Resolution:** The Python syntax blocks are removed and the pages carry the MATLAB-only note (see S4). The Python syntax that was removed is in git history. | fixed |
| S4 | H | 18 pages, see below | The Python manual includes pages for functions that calfem-python doesn't provide, with MATLAB syntax only and no note saying so: `planre planrs plantce plantcs plani4f plani8e plani8s plani8f soli8f platrs dyna2 dyna2f fft freqresp ifft ritz spectra sweep`. **Decision needed:** hide them in the Python manual, or keep them with a "MATLAB only" note. **Resolution:** Decision: keep the pages with a note. `source/_snippets/matlab_only.rst` (shown only with `only:: python`) is included under the heading of all 19 pages: the 18 listed here except `fft`/`ifft`, plus `mises`, `dmises`, `elprinc2`. `fft`/`ifft` get a dedicated note pointing to `numpy.fft.fft`/`ifft`. | fixed |
| S5 | M | `fft.rst` vs `ifft.rst` | `ifft` is wrapped in `only:: matlab` but `fft` is not. The Python manual therefore shows `fft` (MATLAB syntax, not in calfem-python) without `ifft`. The S4 decision covers this. **Resolution:** `ifft` is no longer wrapped in `only:: matlab`, so it appears in both manuals. The `dyna2f` See-also list is merged into one. | fixed |
| S6 | M | calfem-python `core.py` | Public `calfem.core` functions with no page: **`coord_extract`**, **`extract_eldisp`** (documented only under its alias `extract_ed`), **`spsolveq`**, **`effmises`**, **`stress2nodal`**, **`beam2crd`**, **`create_dofs`/`createdofs`**, `dof_hash`, `enable/disable_friendly_errors`, `easy_on/off`. Internal helpers such as `error`, `info`, `user_warning`, `check_length`, `check_list_array`, `c_mul`, `beam2crd_old`, `dofHash` and `extractEldisp` are public but probably shouldn't be (library question). `coordxtr` exists only in `core_compat`; check which name the Python manual should use. | question |
| S7 | M | function pages | The section order varies (see table below). `dyna2` has no `:Purpose:`. 6 system pages have an `:Example:` and the other 15 don't. `mises`/`dmises` use `:Note:`. Field headings are written inconsistently: `:Purpose:` followed by an indented body vs a body on the next line, and some pages repeat the section per language. | partly fixed: field order and names are enforced by P4/P7 in CI; `dyna2` has `:Purpose:`. Open: 12 system pages have no `:Example:` (S7b) |
| S8 | M | examples | `exd_beam2_b/t/tr` (and their `_ml` versions) have no `:Example:` section, but `exd_beam2_m` does. **Resolution:** P5: an `:Example:` field was added before the example code, as in `exd_beam2_m`. | fixed |
| S9 | L | 24 files | Mixed `.. code::` (54 files) and `.. code-block::` (95 files) directives, 24 files use both. Pick one. Note that some MATLAB-syntax blocks sit in pages that are shared by both manuals. **Resolution:** C1/C2: everything is now `.. code-block::` with a language. | fixed |
| S10 | L | `exn_*` | The three nonlinear examples are Python-only. That is probably intentional, but `examples.rst` doesn't say so. Step 3: the legacy MATLAB manual (`Manual_Full.tex`) has MATLAB versions of all three, plus `exn_bar2m` (material nonlinearity, no Python version). See P8. | wontfix (see P8) |
| S11 | L | `introduction.rst` | 6 `only:: python` blocks against 5 `only:: matlab` blocks. Check in Step 3 (parity). Step 3: the blocks pair up; the MATLAB side lacked the counterpart of the Python import section (now: CALFEM `fem` directory on the MATLAB path). See P4. | fixed |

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

## Step 2: Style sheet and mechanical checks

The style sheet is [`review/style.md`](style.md), derived from majority practice with
`review/scripts/style_survey.py`. The checker is `review/scripts/style_check.py`
(`-v` lists every hit as file:line; `-r <id>` limits it to one rule; the exit code is 1 on any hit).

### Checker baseline (2026-12-15)

| Rule | Hits | Files | What | Fix type | After fixes |
|---|---:|---:|---|---|---:|
| F1 | 20 | 20 | no final newline | automatic | 0 |
| F2 | 918 | 124 | trailing whitespace | automatic | 0 |
| F3 | 4 | 2 | tabs (`exn_bar2g`, `exs_beambar2_ml`) | automatic | 0 |
| P1 | 45 | 45 | page label missing as first line (all 27 examples, 16 function pages, 2 utility pages) | automatic | 0 |
| P2 | 26 | 26 | no `.. index::` (22), or a comma-list index (4: `dyna2 fft gfunc ifft`) | manual (choose terms) | 26 (manual) |
| P3 | 5 | 5 | title underline length (`exd_beam2_b/t` + `_ml`, `soli8f`) | automatic | 0 |
| P4 | 3 | 3 | `dyna2` has no Purpose; `mises`/`dmises` have no Theory | manual | 3 (manual) |
| P5 | 337 | 67 | field body layout: 259 have no blank line after the field name; 52 bodies at column 0 break the field list (`assem coordxtr eigen extract_ed red solveq statcon` …); 9 have text on the same line | automatic, then check the rendering | 0 |
| C1 | 103 | 54 | `.. code::` → `.. code-block::` | automatic | 0 |
| C2 | 22 | 8 | code block without a language (program output in the examples) → `none` | automatic | 0 |
| M1 | 4 | 4 | LaTeX inside `:code:`, rendered literally (see X2 below) | manual | 4 (manual, X2) |
| M2 | 338 | 53 | `{\mathbf{X}}` / `\bf` / `\boldsymbol` → `\mathbf{X}` | automatic, then check the rendering | 0 |
| R1 | 16 | 7 | `:func:` → `:ref:` (= B2) | automatic | 0 |
| T1 | 115 | 57 | terminology, outside code: "two/one/three dimensional" 74, "dof(s)" 17, "cross section area" 12, "Young's modulus" 6, British spellings 4, "eigen value" 2 | automatic for unambiguous cases, after the **[decide]** items | 0 |

### Automatic fixes applied (2026-12-15, branch `review/baseline-fixes`)

One commit per rule. After each one, both HTML manuals were rebuilt and the visible text of
every page was compared with the previous build. Pages also had to have no build warnings.
At the end, both PDFs were built through the batch files.

* **F1–F3, P1, P3, C1/C2, M2:** the rendered text is unchanged.
* **P5/P7:** 337 field layouts were normalised. Content that had escaped its field list is now inside it: the system function bodies at column 0, `dispbeam2`'s Python syntax, and the example code in `exd_beam2_b/t`. Every code block and figure on the function and example pages now sits inside a field. `:Example Code:` is now `:Example:`. The only text changes are those Example headings.
* **R1:** the links resolve; see B2.
* **T1:** rendered text changes only in the replaced words. Variable names in code and in backtick spans (`dofs`) are untouched.
* **Caught by the PDF build:** M2 had stripped braces that are the argument of an accent (`\bar{\mathbf{K}}` became `\bar\mathbf{K}`). MathJax renders that, but LaTeX stopped after 14 pages. 264 places were restored, and the fixer and checker are corrected. The PDFs are 268 (Python) and 246 (MATLAB) pages with no LaTeX errors. **Lesson: a math-touching change is only verified once the PDF builds.**
* Greek bold (`\boldsymbol{\sigma}`, 44 uses) is deliberately kept, because `\mathbf` cannot bold Greek letters.

### Content errors found while surveying

| ID | Sev | Where | Finding | Status |
|---|---|---|---|---|
| X1 | H | `solveq.rst` | The MATLAB syntax lists `solveq(K, f, bcP, bc)`, a variant that is not described. The Python syntax uses `bcPrescr`, but the text calls it `bcPresc`. `:code:\`\mathbf{r}\`` shows literal LaTeX. The Syntax and Description bodies sit at column 0. **Resolution:** The MATLAB syntax is checked against `calfem-matlab/fem/solveq.m`: there is no `bcP` form. Python with boundary conditions always returns `(a, r)`, so the syntax now shows `a, r = …`. `bcPrescr` is used throughout, and `r` is plain code (`7922019`). | fixed |
| X2 | M | `eldraw2.rst:88`, `general_purpose_matlab.rst:168`, `general_purpose_python.rst:97` | Literal LaTeX in `:code:`: `\texttt{Edof}` shows as-is; `\%` should be `%` (the MATLAB comment character); `\\` should be `\` (Python line continuation). **Resolution:** MATLAB keeps `Edof(:,1)`, Python gets `np.arange(1, edof.shape[0] + 1)`; `%` and `\` are fixed (`7922019`). | fixed |
| X3 | M | `general_purpose_python.rst:97` | It says `...` is used "for line continuation in some contexts (e.g., multi-line lambdas or function definitions)". That is wrong: in Python, `...` is the `Ellipsis` literal and never continues a line. **Resolution:** Replaced with a correct `\` entry: a trailing backslash continues a line, as does an open bracket (`7922019`). | fixed |
| X4 | L | `exs_flw_diff2_ml.rst:4-6` | `:Purpose:` and `:Description:` have their text on the same line, unlike the Python twin. | fixed |
| X5 | M | `general_purpose_matlab.rst` (`format` table) | The table lists `format short` twice; the second row (16 digits, `3.141592653589793`) should be `format long`. **Resolution:** Second row is now `format long` (`7922019`). | fixed |
| X6 | L | `mesh_functions.rst` | Broken markup: `` `bdofs`` `` (mismatched backticks). The page uses single backticks (the default role) for code everywhere, instead of `:code:` or double backticks. **Resolution:** Backticks fixed (`7922019`). Step 8: the 37 default-role uses are now ``literals``, and style rule R2 rejects single backticks. | fixed |

### Decisions (2026-12-15)

Hyphenated forms: yes. Example styles: keep as they are. Automatic fixes: applied, see above.
Still open: **B5** (author lists).

### Remaining manual style work: done (`c1e3703`)

* **P2:** index entries were written for the 22 pages without one, modelled on their siblings. The 4 comma lists were rewritten.
* **P4:** `dyna2` now has its Purpose field. `mises`/`dmises` keep having no Theory: the original CALFEM manual (`calfem-manual/material.tex`) has none either, so the rule now requires Theory only on element pages and `hooke`.
* **M1/X2:** fixed.

`style_check.py` reports 0 hits on all rules. Both HTML builds have 0 warnings (also with `-n`), and the PDFs build at 270 (Python) and 246→247 (MATLAB) pages.

---

## Step 4: API against the code

Reference code: calfem-python @ `03bfb42` (local), calfem-matlab @ `d408aad` (2023-01-09, `D:\Users\Jonas\Development\calfem-matlab`).
Tool: `review/scripts/signature_check.py` (`-v` for every hit). It checks 147 Python and 183 MATLAB syntax lines:

* **Python:** the function exists, the argument count fits the signature, the output count matches the function's `return` statements, and argument names match.
* **MATLAB:** the `.m` file exists, and the inputs and outputs fit the `function` line.

### Fixed (`cd1c11a`)

| ID | Sev | Where | Finding |
|---|---|---|---|
| A1 | H | 22 pages: `flw2i4e/s flw2i8e/s flw2qe/s flw2te/s flw3i8e/s gfunc plani4e/s planqe/s plante/f/s platre soli8e/s step1 step2` | The function exists in calfem-python, but the page showed only MATLAB syntax, so the Python manual displayed MATLAB code. Python syntax added. Every new line was **executed** with sample inputs (40 lines, 0 failures), and single-output lines were checked to return an array, not a tuple. |
| A2 | H | `plani4e`, `plani4s`, `soli8s`, `step1`, `step2` | The Python API differs from MATLAB. Python-only notes now explain it: `plani4e` always returns `(Ke, fe)`; `plani4s` has no `eci`; `soli8s` returns `(et, es, eci)` (intentional according to its docstring); `step1`/`step2` require `times`/`dofs` and return two dicts. |
| A3 | H | `bar2gs`, `beam2gs`, `beam2gxs` | The Python lines `es, Qx, edi = …(…, n)` cannot work, because the code returns 2 or 4 values. Removed. |
| A4 | H | `eigen` | `L = cfc.eigen(K, M)` binds a tuple: Python always returns `(L, X)`. Only the `L, X = …` forms are kept, plus a note. |
| A5 | H | `red` | `[B, b] = red(A, b)` / `B, b = cfc.red(A, b)`: both implementations return only `B`. Removed. |
| A6 | H | `freqresp` | The MATLAB code returns `[Resp, Freq]`; the page said `[Freq, Resp]`. |
| A7 | M | `sweep` | The optional 6th argument `b` (prescribed DOFs) was undocumented. Syntax and description added. |
| A8 | M | `scalfact2`, `beam2ds`, `flw2i4s`, `flw2i8s` | Empty MATLAB syntax block / a stray empty block / syntax written inline with no language split. |

### Open

| ID | Sev | Where | Finding | Status |
|---|---|---|---|---|
| E1 | H | `exd_beam2_b`, `exd_beam2_t`, `exd_beam2_tr` (Python) | The examples call `a, da, d2a, ahist, dahist, d2ahist = cfc.step2(…)`, which is the MATLAB form; Python returns `modelhist, dofhist`. Their printed output ("Time integration completed successfully") cannot come from a real run. The tests have exactly these lines commented out, so they pass anyway. Fix in **Step 6** by chaining `K`/`M` from `exd_beam2_m` and running the examples. Fixed in Step 6, see E2. | fixed |
| A9 | L | 68 Python lines | Argument names differed from the code (`n`/`nep`, `Qx`/`QX`, `Ex`/`ex` and similar, `plotpar`/`plotcolor`, `arr`/`a`, `Edof/Coord/Dof`/`edof/coords/dofs`). Decision: follow the code. The Python syntax now uses the code's names; the shared Description text uses `|arg-*|` substitutions from `rst_prolog` in both `conf.py` files, so each manual shows its own name. The MATLAB text is unchanged (checked by snapshot diff). | fixed |
| A10 | L | MATLAB: `statcon` (`b` vs `cd`), `dyna2` (`X` vs `Y`), `solveq` (`a, r` vs `d, Q`) | Name-only differences, consistent within each page. | wontfix |
| A11 | L | `elflux2` | The Python `ax` parameter and the `plotcolor` codes are now documented in a python-only block. Other `vis_mpl` functions that take `ax` remain for Step 3. | fixed |
| A12 | M | calfem-matlab | `.m` files with no page (`beam2w`, `flw2tt`, `soli8d`, acoustics, `fsi_*` and others). Decision: leave them out of the manual. | wontfix |
| A13 | M | `coordxtr` | The Python syntax `ex, ey, ez = ...` failed for 2D coordinates: the number of outputs follows the columns of `coords`. The page now has one line per dimension, the optional `nen` argument, and a python-only note (edof without element numbers; `coord_extract` alias). | fixed |
| A14 | M | `cfu_disp_array` | The Description named `disp_h1` and `arr`; it now says `disp_array` and `a`. | fixed |
| L2 | M | calfem-python | *(Library.)* Several functions `return None` (or `(None, None)`) on invalid input instead of raising: `flw2i4e`, `flw2i8e`, `flw2i8s`, `flw3i8e`, `flw3i8s`, `plante`, `plantf`, `beam2gs`, `beam2gxs`. `flw2te` and `platre` return a `MatrixCompat` object, where the other element functions return an `ndarray`. | open |

## Step 6: Running the examples

### How it was run

* `review/scripts/run_examples.py` extracts the `code-block:: python` blocks of
  each Python example page, runs them in order in one namespace (the
  `exd_beam2_b/t/tr` pages after `exd_beam2_m`) and compares the printed output
  with the documented output: inline doctest output, or the `code-block:: none`
  block that follows. Numbers are compared with a tolerance, table borders are
  ignored, and the `beam2de` debug prints (L1) are filtered out. `--figs DIR`
  saves every figure; all were checked by eye.
* `review/scripts/run_examples_ml.py` does the same for the `_ml` pages in
  MATLAB R2022b with calfem-matlab @ d408aad: console blocks (`>>`) are split
  into commands, the displayed matrices are parsed (scale factors, column
  chunks) and compared at the displayed precision. Layouts it cannot parse (two
  variables side by side, elided rows) were checked by hand.
* Result: **15 of 15 Python pages and 12 of 12 MATLAB pages run without error
  and print what the manual shows.** The peak values of the dynamic examples
  agree between Python and MATLAB to six digits.

Run with:

    PYTHONPATH=<calfem-python>/src MPLBACKEND=Agg PYTHONIOENCODING=utf-8 python review/scripts/run_examples.py
    python review/scripts/run_examples_ml.py <calfem-matlab>/fem <workdir>

### Fixed

"Legacy" marks errors already present in the LaTeX manual (`calfem-manual`).

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| E2 | H | `exd_beam2_b`, `exd_beam2_t`, `exd_beam2_tr` (Python) | `step2` was called with sparse matrices (Python `step2` needs dense), 0-based DOF numbers in `bc` and `dofs` (it takes 1-based), 1-D `a0`/`da0`, and the six MATLAB return values. Now `modelhist, dofhist = cfc.step2(K, [], M, ...)` with `a = modelhist["a"]`, `ahist = dofhist["a"]`. The printed peak values had been made up; replaced with computed ones (b: DOF 4 0.015 to 0.022394, DOF 11 0.010 to 0.003043; t: 0.0125 to 0.015895, 0.00875 to 0.002914; tr: 0.018 to 0.015171, 0.0125 to 0.001986), all confirmed in MATLAB. `import calfem.vis` changed to `calfem.vis_mpl`. | fixed |
| E3 | H | `exd_beam2_tr`, `exd_beam2_tr_ml` | Legacy. The load was `9000*g`; the figure in the manual shows the response to `1000*g` (peak 0.0152 m), the load of `exd_beam2_t`. Changed to 1000. `fr` was built with an extra first column of DOF numbers, which current `step2` reads as a load at t = 0 and which delays the load by one step; removed in both manuals. | fixed |
| E4 | H | `exd_beam2_b_ml`, `exd_beam2_t_ml`, `exd_beam2_tr_ml` | `title('...'... ' ...')` and `text(x,y,'...'... ' ...')` split one string over two literals without brackets: a syntax error, so none of the three scripts ran. Wrapped in `[...]` (8 places). | fixed |
| E5 | M | `exd_beam2_m` | `cfv.figure(figsize=...)`: the keyword is `fig_size` (3 places). | fixed |
| E6 | H | `exn_bar2g` | Legacy. The Description gave E = 200 GPa, A1 = 6e-4, A2 = 3e-4 while the code (and the results) use 10 GPa, 4e-2, 1e-2: Description aligned with the code. "Axial force in Element 2 is 1.483 kN": 1.483 MN. "1.6 times larger": 1.65. The text said `QX1` is set to 1.0 where the code sets `QX01`. The output blocks were marked `python`, the first had no code printing it (display lines added), the second was a MATLAB-style side-by-side listing (now a small `none` table). | fixed |
| E7 | L | `exs_beam2` | The Output tab showed the load vector, but the code did not print it: `disp_h1`/`disp_array` lines added. | fixed |
| E8 | M | `exs_flw_diff2` | The display code was indented inside the element loop and printed eight times. The concentration table was headed "×10⁻³ kg/m³" but printed kg/m³; it now prints the values scaled by 1e3, consistent with the header and the "1.000" boundary line. | fixed |
| E9 | M | `exs_flw_diff2_ml` | The flux loop overwrote `Es` with a `;` and printed nothing, while the results show all eight rows: now `Es(i,:)=...` and `>> Es`. An output line `Ke =` carried a `>>` prompt. | fixed |
| E10 | M | `exs_bar2_ml`, `exs_bar2_l_ml`, `exs_beam1_ml` | Legacy. Commands in console blocks without the `>>` prompt (`f=zeros(8,1)...`, `ed=extract_ed(...)`, `[a,r]=solveq(...)`), so a reader takes them for output. | fixed |
| E11 | H | `exs_beam1_ml` | Legacy. `ep=[E A I]` with `A` undefined (`beam1e` takes `[E I]`, as the Python page does); `eq` undefined (MATLAB then calls the built-in `eq`), now `eq=0` with a sentence; `beam1s(...,6)` and `(...,11)` while the results and the plot need 4 and 7 points. The output-only block was marked `matlab`: now `none`. | fixed |
| E12 | M | `exs_bar2_ml` | Legacy. The normal force plot used `N1`, `N2`, `N3`, never defined: now `es1`, `es2`, `es3`. | fixed |
| E13 | H | `exs_beam2_ml` | Legacy. `ey1=[0 4]; ey2=[0 4]` put the columns upside down relative to `Edof` (first node is the top node); the documented results come from `[4 0]`, which the Python page uses. With the fix MATLAB reproduces the documented `a`, `r` and `es1..3`. | fixed |
| E14 | H | `exs_beambar2`, `exs_beambar2_ml` | Legacy. Bar forces given as -35.4 and -152.5 kN in the text of both pages and in the MATLAB output blocks; the computation gives -17.7 and -76.2 kN, which balance the support reactions (checked by hand). The MATLAB text gave the maximum moment as 10.00 kNm: 20.0 kNm. The MATLAB page defined `ep4` but used `ep2` for `es4`/`es5` (text says `ep2`): renamed to `ep2`. A stray Python line "Maximum vertical displacement: 0.009 m = 9.5 mm" contradicted the 13.0 mm above it: removed. | fixed |
| E15 | L | `exs_flw_temp1_ml` | The reaction vector `r` was listed with 7 rows for 6 DOFs. | fixed |

### Open

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| E16 | M | `tests/` | The test scripts are copies of the page code and had drifted from it (they kept the broken `step2` lines commented out). `run_examples.py` makes them redundant; proposal for Step 8: run `run_examples.py` in CI and remove `tests/`. | fixed (step 8: `tests/` removed; `run_examples.py` runs in CI) |
| L3 | M | calfem-python `core.py` `step2` | *(Library.)* `dofhist` is filled only when `times` is given: the `if ndofs:` block sits inside `elif sa==2`. Without `times`, the history of the DOFs in `dofs` stays zero. The examples pass `times`, so they are not affected. | open |

## Step 3: Python/MATLAB parity

### How it was checked

* `review/scripts/parity_check.py` scans the built HTML of both manuals for
  code blocks in the other manual's language and for prose patterns of the other
  language (`Ed(1,:)`, `zeros(`, `.m`-file in the Python manual; `np.`, `cfc.`,
  `Python`, `None` in the MATLAB manual). Sections with the "MATLAB only" note
  and the pages that compare the languages on purpose are allowed. Now 0 hits.
* `review/scripts/compare_examples.py` runs each Python example page and loads
  the workspace of its MATLAB twin (saved by `run_examples_ml.py`), then compares
  every variable present on both sides. **All 12 pairs agree** (eigenvectors and
  modal quantities up to sign); the only unmatched names hold different things
  (`k` is an element matrix in Python and `sparse(K)` in MATLAB, and so on).
* The numbers stated in the prose of each pair were compared; the differences
  are details mentioned on one side only, except P6.

### Fixed

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| P1 | M | both manuals, index and labels | Sphinx reads the content of `only::` blocks for the other language too: its index entries appeared in the wrong manual (`np.abs`, `np.linalg.inv` and 11 more in the MATLAB index, MATLAB names in the Python index) and its labels were registered twice (hidden by `suppress_warnings = ['ref.duplicate']`). New extension `source/_ext/only_language.py` resolves `only:: python` / `only:: matlab` while reading (each manual is a separate build); blocks that also involve `html`/`latex` are left to Sphinx. Page text is unchanged (snapshot diff: only the two index pages), and `ref.duplicate` is no longer suppressed. | fixed |
| P2 | M | `step1`, `step2` | The Python manual showed `step1`'s `f`, `bc` and `ip` layouts as MATLAB code blocks: now `.. math::` matrices, as on `step2`. The advice to define `f` as `sparse` is MATLAB-only: calfem-python's `step1`/`step2` fail on a sparse `f` (tested). | fixed |
| P3 | L | `exd_beam2_m` (Python) | "The following `.m`-file defines the finite element model": "The following code". | fixed |
| P4 | M | `introduction` | The MATLAB text did not say that the CALFEM `fem` directory must be on the MATLAB path (the Python text explains the imports): added. The Python text called `cfv.eldraw` (does not exist; `eldraw2`), said "The these functions" and "transpose operator is denoted by a T", and used default-role backticks; `calfem.utils as cfu` (used in every example) was not mentioned. The chapter table listed a "Statement functions" chapter that does not exist and missed Mesh and Utility functions: now one table per manual in chapter order. A commented-out copy of the old table was removed. | fixed |
| P5 | L | `exn_bar2g`, `exn_beam2g` (Python) | "`Edof`, containing element numbers": the Python `edof` has none. | fixed |
| P6 | M | `exs_beam1` (Python) | "Maximum deflection: 22.8 mm at the loading point": 22.8 mm is the deflection under the load; the maximum is 24.8 mm about 1 m to the right of it (checked against the closed-form solution). | fixed |
| A11b | L | graphics pages | Rest of A11: `elflux2` is the only `vis_mpl` function with an `ax` parameter, and it is documented. | fixed |

### Open

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| P7 | L | `exn_beam2g`, `exn_beam2g_b` (Python) | They print no results (the legacy MATLAB pages give the iteration count, the axial forces and the linear and nonlinear displacements), and `es1 = cfc.beam2gs(...)` followed by `QX1 = es1[1]` names the returned tuple `es1`. | wontfix (examples left as they are) |
| P8 | M | MATLAB manual | No nonlinear examples (S10). Porting `exn_bar2g`, `exn_beam2g`, `exn_beam2g_b` from the legacy manual needs more than conversion: the legacy code plots `edi1`, `edi10` and others that it never computes. Each port would be verified with `run_examples_ml.py` and `compare_examples.py`. `exn_bar2m` would need a Python version as well. | wontfix (focus is the Python manual; nothing is ported) |

---

## Step 5: Theory and equations

### How it was checked

* `review/scripts/theory_check.py` rebuilds each quantity from the formulas
  printed on a page (stiffness and mass matrices, load vectors, section forces,
  B and N matrices, Gauss point order, the system functions) and compares it
  with calfem-python. MATLAB-only functions (`planre`, `plantce`, `plani8`,
  `plani4f`, `soli8f`, `platrs`) are compared with results from calfem-matlab
  R2022b, read from a `.mat` file (`CALFEM_ML_MAT`). `step1`/`step2` are
  compared with reference trapezoidal and Newmark integrators.
* `review/scripts/math_diff.py` diffs the math on each page against the legacy
  LaTeX manual (`calfem-manual/*.tex`), to find transcription errors. Its
  output is noisy; it is a reading aid.
* Sign errors found by the check were confirmed by hand derivation (beam2gs)
  or by the boundary conditions (beam2gxs) before the page was changed.
* Result after the fixes: **252/257 agree**. The 5 failures are library bugs
  (below).

### Fixed

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| TH1 | H | `beam2gs` | The Q terms in v_p, θ_p, M_p and V_p had the wrong sign (as in the legacy manual). Both codes and a hand derivation use +Q. | fixed |
| TH2 | H | `beam2gxs` | The C⁻¹ prefactor 1/(k(kL sin kL − 2(1 − cos kL))) was missing; v_p, θ_p and M_p each had a sign error; V_p was copied from `beam2gs`; the tension case (cosh/sinh) was not documented. All as in the legacy manual. Rewritten and checked against the code for compression, tension and Q = 0. | fixed |
| TH3 | H | `beam2ts` | v_p: `L²x̄²/2` should be `L²x̄²/24` (legacy typo). | fixed |
| TH4 | M | `beam2ds` | `es` is one row per time step, `[-N1 -V1 -M1 N2 V2 M2]`, not a 2 × 3 matrix; "described in `beam2d`" → `beam2de`. | fixed |
| TH5 | M | `beam3s` | Last row of `es` had T(x̄ₙ₋₁) for T(L); `q_ω` → `q_ω̄`, as in `beam3e`. | fixed |
| TH6 | M | `flw2qs` | The code takes the plain mean of the four triangles, not an area-weighted mean (`planqs` is area-weighted and the page is right there). The note said Ex, Ey and Ed are matrices (only Ed has one row per element), and "column i" of Ed should be row i. | fixed |
| TH7 | M | `step1`, `step2` | With `times`, `a` has one column per requested time, not "+1" (checked in both libraries). "Crank-Nicholson" → Crank–Nicolson. | fixed |
| TH8 | M | `flw3i8e` | Only n = 2 and 3 are supported (both libraries); the page said n = 1, 2, 3. | fixed |
| TH9 | M | `plantcs` | `es`/`et` always have four components [xx yy zz xy]; the page said "follows the size of D", but `plantcs` takes no D. | fixed |
| TH11 | L | `planre` | `3 \\times 3` (six times) rendered as a line break: `\times`. | fixed |
| TH12 | M | 13 `*s` pages, `platrs` | "obtained by the function `extract`": no such function in either library; `extract_ed`. Example pages left as they are. | fixed |
| TH13 | L | `beam3e` | Added: `eo` need not be perpendicular to the beam axis; only its perpendicular part is used. | fixed |
| TH14 | L | `platre` | Added: x and y in N̄ are measured from the element centre. | fixed |
| TH15 | M | `spring1e` (Python) | `cfc.spring1s([k], ed)` fails; a Python note says to give `ep` as the scalar k. | fixed |
| TH16 | M | `platre` (Python) | `eq` as a list fails; a Python note says to give the scalar q_z or an array. | fixed |

### Open

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| TH10 | H | `platrs` (MATLAB only) | The page disagreed with `platrs.m`. The code returns et = −κ (`et=-inv(D)*M`), where the page said κ. Its shear forces are V = −[∂Mxx/∂x, ∂Myy/∂y] (Mxy does not contribute), not ∇̃M; this was confirmed by porting the code and fitting it on random displacements, including anisotropic D. It uses only D11, D12, D22 and D33, so D13 = D23 = 0 is required. Decision: correct the page to match the code. The page now gives et = −κᵀ and the code's V, adds the D restriction, and replaces `\mathtt` with `:code:`. | fixed |
| TH17 | L | several pages | Notation: dB/dx versus dB/dx̄ differed between beam pages (now d/dx̄ throughout, as the functions depend on x̄; `\mathrm{beam}` → `\text{beam}` in beam2gs); `platrs` used `\mathtt` (fixed with TH10); `planre` had unformatted code names, `\mbox`, "coordinate axis" and "see Section Material" (now code formatting, `\text`, axes and a link). | fixed (step 7) |

### Library findings (reported, not fixed here)

* Section functions (`bar1s` and every `*s` function with `n`) build the
  evaluation points with `np.arange`, which sometimes gives n + 1 points:
  `bar1s` failed in 319 of 3,600 tested L/n pairs (e.g. L = 0.05, n = 3).
* Python `flw3i8e`/`flw3i8s` are wrong for n = 3 (wrong Gauss points) and
  return None for n = 1. MATLAB agrees with the page.
* Lists are rejected where the pages show them: `spring1s([k], ed)`, `platre`
  with `eq=[qz]`, `beam3e` with a list `eo`, `step1`/`step2` with list
  `dofs`/`times`.
* Python `plantf` accepts only 3 or 4 stress components; MATLAB accepts more.
* Python `flw2te` with eq = 0 returns only `Ke`.
* MATLAB `soli8f.m` declares the function name `soli8e`; MATLAB `soli8s` and
  `flw3i8e` print debug output (Python `beam2de` too, L1).

---

## Step 7: Readability

### How it was checked

* Read the introduction, the chapter introductions, the general-purpose
  chapter and the examples chapter in reading order, as a new Python user.
  The example pages themselves were not changed (see the Python-focus
  decision under Step 3).
* Figures: rendered the SVGs on a dark background, and screenshotted a
  test page that uses the built site's stylesheets in dark mode (headless Chrome).
* Navigation: counted the cross-references between function pages.

### Fixed

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| R1 | H | all figures, dark theme | Most figures are black line art on a transparent background (88 of 186 SVGs have black strokes; 99 of 156 PNGs are mostly transparent) and were almost invisible in the dark theme. `custom.css` now gives content images a white card in dark mode; the logos (light-only/dark-only) are left alone. | fixed |
| R2 | M | all function pages | No function page linked to another: names such as `bar2e`, `assem`, `extract_ed` were plain code. New extension `source/_ext/autolink_functions.py` turns inline code that exactly matches a documented function (a label whose section title is the name, optionally with a `cfc.`/`cfv.`/`cfu.` prefix) into a link, keeping the code formatting; it skips the function's own section, titles and existing links. It works in HTML and LaTeX. About 250 links per manual. | fixed |
| R3 | M | `introduction` (Python) | No installation instructions and no mention of NumPy, although every example uses `np`. Added `pip install calfem-python`, its dependencies, the Python version and `import numpy as np`; the `C = A + B.T` example now says how A and B are created. "The function of this package" → functions. | fixed |
| R4 | M | `introduction` | Nothing told a new user how the functions fit together; that was only in the element chapter. New section "A typical analysis" (model, element matrices and assembly, solve, element results, plots) with a pointer to the first example. | fixed |
| R5 | L | `graphics_functions` | Said the functions are divided into two-dimensional and general graphics functions; there is only the two-dimensional group. "To use this functions" → these. | fixed |
| R6 | M | `general_purpose_python` | Section headings were MATLAB names (`what`, `clear`, `disp`, `diary`, `echo`, `\\`), unlike the matrix chapter, which uses the Python names. Headings are now the Python commands with the MATLAB name in parentheses (`del, %reset (clear)`); the intro explains this and that `%` commands need IPython. `what` duplicated `who, whos` and `echo` had no equivalent: removed. `type` described Python's `type()`, which is not MATLAB's `type` (list a file): now `inspect.getsource` and `%pycat`. | fixed |
| R7 | L | `examples` | The chapter had no text: now an intro that explains the `exs_`/`exd_`/`exn_` naming and where to start. | fixed |

### Open

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| R8 | L | function pages | No function page points to an example that uses it. A short "Used in" line, generated from the example code, would close the loop (step 8). | fixed (step 8: `_ext/used_in_examples.py`) |
| R9 | L | PDF | Figures were not checked in the PDF in this step. | fixed (step 8: checked, see R10) |

---

## Step 8: Batch fixes and CI

### CI

`.github/workflows/docs.yml` runs on pushes to `main`, `develop` and
`review/**`, on pull requests and by hand (with a choice of calfem-python
branch). The `build` job:

* runs `style_check.py` (all rules, including the new R2);
* builds both HTML manuals with `-W --keep-going -n` (warnings are errors);
* runs `parity_check.py` on the built HTML.

The `checks` job installs calfem-python from GitHub (`develop` by default) and runs:

* `signature_check.py` (Python side; exit 1 on any Python issue);
* `api_check.py` (exit 1 when a page shows Python syntax for a missing function);
* `run_examples.py`;
* `theory_check.py`. Known library bugs print as `KNOWN` and don't fail the run; the MATLAB-only checks are skipped without `CALFEM_ML_MAT`.

The PDF and the MATLAB checks are not in CI: they need LaTeX fonts and MATLAB. They were run locally.
Every step passes locally on `develop`.

### Fixed

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| CI1 | M | review scripts | `signature_check.py` required the MATLAB directory, and `api_check.py`/`theory_check.py` always exited 0. Now the MATLAB directory is optional, and both exit 1 on real failures. `theory_check.py` has a `KNOWN_LIBRARY_BUGS` list and says when an entry starts passing. | fixed |
| CI2 | M | `source/_ext/used_in_examples.py` | R8: each function page gets a "Used in" field after Syntax that links the examples calling it, in chapter order. It is generated from the example code of the manual being built. 28 functions in the Python manual and 26 in the MATLAB manual get one; it also appears in the PDF. | fixed |
| CI3 | L | `README.md` | How to run the checks locally. | fixed |

### Open

| ID | Sev | Where | Finding | Status |
|----|-----|-------|---------|--------|
| R10 | L | PDF | The 12 × 12 matrices on `beam3e` run into the right margin. A field heading can end up alone at the bottom of a page (`flw2i8e` Syntax, p. 37). **Resolution:** no formula, table or index entry now extends past the margin in either PDF (no overfull box above the 22 pt field-list indent), and no page ends with a field heading or tab label. Matrices: `beam3e` K̄ as 2 × 2 blocks of 6 × 6 and G as block-diagonal with λ (checked against `cfc.beam3e`); `platre` C as two 12 × 6 halves; `beam2gxs` C⁻¹ written with s and c for sin/cos kL (sinh/cosh); `soli8e` u, a and N on separate lines; `assem` Edof with one dots column. The MATLAB PDF now uses the same 8 pt math as the Python PDF. The index is printed in one column (long names ran into the next column). Field headings are kept with their body (`\Needspace` and `\clubpenalty` in `\sphinxlineitem`); `_ext/latex_keep_tab_label.py` does the same for tab labels on the example pages. The "Output:" paragraphs of the S7b examples are now `:caption: Output` of their code block. | fixed |
| S7b | L | 12 system pages | No `:Example:` section: `assem`, `coordxtr`, `eigen`, `solveq`, `statcon`, `dyna2`, `fft`, `gfunc`, `ifft`, `ritz`, `step1`, `step2`. **Resolution:** each page now has a small runnable example with its printed output. The shared pages have a Python and a MATLAB version, `dyna2`/`ritz` are MATLAB only, and `fft`/`ifft` use `numpy.fft` in the Python manual. The outputs come from running the code with calfem-python and calfem-matlab (R2022b). `run_examples.py` now also runs the Python code of `:Example:` fields, so CI checks the 10 Python examples. | fixed |

### Library findings from the S7b examples (reported, not fixed here)

* MATLAB `step1.m` line 111: `da0=C\(tf(1)-K*a0)` uses only the first
  element of the load; it should be `tf(:,1)`. When the loads at t = 0 differ
  between DOFs, every step is wrong. Example: a load of 1 at DOF 2 from t = 0
  gives half the Python result, and Python agrees with a hand calculation. The
  `step1` example switches the load on after t = 0, so both libraries give the
  same numbers.
* MATLAB `dyna2.m`:
  * it never uses `f`; the result is the response to g(t) with f_i = 1;
  * it needs `g` as a column vector, but `gfunc` returns a row, which silently
    gives a zero result;
  * it prints `np` and `nr`.

  The example uses unit forces and `g'`.
* `step1`/`step2` in both libraries truncate T/dt (`int(tottime/dt)` in Python,
  `1:ns` in MATLAB). With dt = 0.05 and T = 0.3 they take 5 steps, not 6. The
  examples use step sizes that divide T exactly.

Library findings L1–L3 and the Step 5 library list, and the S6 question about undocumented calfem-python functions, are for the calfem-python maintainers.

---

## Web site (after step 8)

| ID | Sev | Where | Finding | Status |
|---|---|---|---|---|
| W1 | M | HTML | Function pages were included into their chapter pages: `element_functions.html` was 512 KB with 68 functions and about 2,160 formulas, search knew only 12 pages and found the chapter, not the function. **Resolution:** chapter and group pages list their pages in a hidden `toctree`, so each function and each group has its own page (134 pages in the Python manual, 108 in the MATLAB manual; a function page is about 20 KB). The overview tables link to the pages (function names as inline code, autolinked); `system_functions` and `graphics_functions` got such tables, generated from the Purpose fields; `utility_functions` and `mesh_functions` show a list of links. The MATLAB build also excludes the pages under its excluded chapters (`_toctree_children` in the confs). The PDF keeps the same chapters and numbering. `api_check.py` reads the toctrees, `parity_check.py` also scans `mesh_api/`. | fixed |
| W2 | L | HTML | The copy button copied the `>>>` prompts of the interactive examples (5 pages). **Resolution:** `copybutton_prompt_text` strips `>>> ` and `... `; output lines are left out. | fixed |
| W3 | L | `plate_functions` | The overview table listed `planre`/`planrs` instead of `platre`/`platrs`. | fixed |
| W4 | L | group titles | "Heat Flow Elements" and "Solid elements functions" differ from the other group titles. **Resolution:** "Heat flow element functions", "Solid element functions". | fixed |
| W5 | L | `dyna2f` | The Purpose is the same as for `dyna2` ("Compute the dynamic solution to a set of uncoupled second-order differential equations"), so the new overview table shows two identical descriptions. | open |
| W6 | L | `mesh_functions` | The mesh API pages were titled with the full name (`calfem.mesh.create_mesh`), unlike every other function page, and the chapter showed a plain list of links. **Resolution:** the pages are titled with the function name and have a label equal to it; the module stays visible in the chapter's module headings and in the Syntax (`cfm.`, `cfu.`, `cfv.`, `cfg.`). Each module heading has an overview table like the other chapters. | fixed |
| W7 | L | `mesh_api` pages | Four Purposes were wrong, copied from calfem-python docstrings: `geometry` ("No purpose text is available"), `draw_displacements` (text of `draw_element_values`), `draw_elements` and `draw_node_circles` (text of `draw_mesh`). **Resolution:** rewritten from what the code does. In calfem-python: `geometry()` has no docstring, and the docstrings of `draw_elements` and `draw_node_circles` are copies of `draw_mesh`'s (reported, not fixed here). | fixed (docs) |
| W8 | L | `mesh_functions` | The output of the hole DOF example was not indented under its `code-block::`, so it showed as a paragraph after an empty block, and printed `np.int64(9)` although the code calls `.tolist()` on integers. | fixed |
