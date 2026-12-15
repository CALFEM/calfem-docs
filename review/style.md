# CALFEM manual style sheet

These are the conventions that every page in `source/` should follow. They are
taken from what most pages already do; the counts come from
`review/scripts/style_survey.py`, run on 2026-12-15. Rules marked
**[decide]** depart from the majority or settle an even split. They need an
author decision before the checker enforces them.

`review/scripts/style_check.py` checks the mechanical rules (those marked ✓).

---

## 1. Files

| Rule | Majority today |
|---|---|
| ✓ UTF-8 with CRLF line endings | 138/138 CRLF |
| ✓ File ends with a newline | 118/138 |
| ✓ No trailing whitespace | 124/138 files have some |
| ✓ No tabs | 2 files have tabs |

## 2. Function page skeleton

```rst
.. _bar2e:
.. index::
   single: bar2e
   pair: finite element; bar

bar2e
^^^^^

:Purpose:

    Compute element stiffness matrix for a two-dimensional bar element.

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            Ke = bar2e(ex, ey, ep)
            [Ke, fe] = bar2e(ex, ey, ep, eq)

    .. only:: python

        .. code-block:: python

            Ke = cfc.bar2e(ex, ey, ep)
            Ke, fe = cfc.bar2e(ex, ey, ep, eq)

:Description:

    ...

:Theory:

    ...
```

* ✓ **Label first:** the first line is `.. _<file name>:`. Today 75/138 pages have one; every function page needs one, because "See also" links and cross-references use it.
  This includes `_ml` example pages (`.. _exs_bar2_ml:`). `.. only::` hides content but not labels, so a label shared by the Python and MATLAB twins would be registered twice, and a reference could resolve to the hidden page.
* ✓ **Index:** `.. index::` with `single:` / `pair:` entries (70 pages). Rewrite the 27 comma-list indexes in that form.
* ✓ **Title:** the function name, underlined with `^`, with the underline exactly as long as the title (5 mismatches today). Group pages use `=`, and chapters use `*` above and below the title.
* ✓ **Field order:** `Purpose › Syntax › Description › Theory › Limitations › Example(s) › Figures › Note › See also`. `Examples` (plural) is for pages showing several examples of one function. No other field names (`:Example Code:` → `:Example:`). Purpose, Syntax and Description are required on function pages. Theory is required on element pages (`*e`, `*s`, `*f`) and on `hooke`. `mises`/`dmises` have none, as in the original CALFEM manual.
* ✓ **Field layout:** the field name on its own line, then a blank line, then the body indented 4 spaces (387 uses, against 259 without the blank line).
  A body at column 0, or content after the body that returns to column 0, ends the field list. In the output the following fields lose their formatting (52 cases in 9 files, e.g. `solveq`, `assem`, `eigen`).
* **Python-only or MATLAB-only pages** include `_snippets/matlab_only.rst` directly under the title.

## 3. Purpose

* ✓ One sentence ending in a period (114/122).
* Function pages start with an imperative verb: *Compute*, *Draw*, *Solve*, *Assemble*. This is how 69 pages start with "Compute".
* Example pages use a noun phrase: *Analysis of a plane truss.*

## 4. Syntax

* ✓ The MATLAB and Python variants each sit in their own `.. only::` block, inside the Syntax field, each with `.. code-block:: <language>`.
* MATLAB: `[out1, out2] = name(in1, in2)`, with a space after commas. A single output takes no brackets: `Ke = bar2e(...)`.
* Python: `out1, out2 = cfc.name(in1, in2)`. Module aliases:
  `cfc` = `calfem.core`, `cfv` = `calfem.vis_mpl`, `cfu` = `calfem.utils`, `cfm` = `calfem.mesh`, `cfg` = `calfem.geometry`.
* Argument names must match the Description (and the library). Example: `solveq` shows `bcPrescr` in Syntax but writes `bcPresc` in the text.

## 5. Code blocks

* ✓ Always `.. code-block:: <language>` (now 389 uses), never `.. code::` (now 79).
* ✓ Always give a language: `matlab`, `python`, or `none` for program output and plain text.
* Examples (decided 2026-12-15): keep each example's current style. The MATLAB `_ml` examples are `>>` console transcripts. The Python examples are either script blocks followed by `code-block:: none` output, or doctest `>>>` sessions (`exd_beam2_*`).

## 6. Inline markup

* Variables, function names and literals use `` :code:`Ke` `` (996 uses) or ` ``Ke`` ` (836 uses). Both render the same. Prefer `:code:` in new text, and convert ` ``…`` ` only when a page is being edited anyway.
* ✓ Never put LaTeX inside `:code:` (4 cases, e.g. `` :code:`\mathbf{r}` `` in `solveq`). It is printed literally.
* Defining an input variable: `` :code:`ep`:math:`= [E \; A]` ``, with `:math:`\qquad`` between definitions on one line.
* Cross-references to other functions use `` :ref:`solveq` ``, not `` :func:`solveq` ``, which resolves to nothing (finding B2).

## 7. Mathematics

* Matrices and vectors are bold: `\mathbf{K}`, without extra braces (1050 uses against 292 `{\mathbf{K}}`). Do not use `\bf` for matrices. Bold Greek symbols use `\boldsymbol{\sigma}`, because `\mathbf` does not bold Greek letters.
* Element quantities take a superscript `e`: `\mathbf{K}^e`, `\mathbf{f}_l^e`. Local-coordinate quantities take a bar: `\bar{\mathbf{K}}^e`, `q_{\bar{x}}`.
* Displayed equations go in `.. math::` blocks; inline math uses `:math:`.
* Units in prose are upright and outside math: `:math:`E = 200` GPa`.

## 8. Figures

* Every figure has an `.. only:: html` / `.. only:: latex` pair (already the norm).
* Function pages: HTML `:width: 400px`, LaTeX `:width: 70%`.
* Example pages: HTML `600px` to `700px`, LaTeX `70%` to `80%`. Outliers today: `1000px` in `exs_flw_temp1`, `61mm` in `spring_functions`.

## 9. Language and terminology

US English throughout (*visualization*, *initialized*; 43:2 and 17:1 today).

| Use | Not | Today |
|---|---|---|
| two-dimensional, three-dimensional (as adjectives) | two dimensional | 46 unhyphenated, 5 hyphenated |
| cross-sectional area | cross section area, cross-section area | 10 / 2 |
| modulus of elasticity | Young's modulus | 18 / 8 (examples use "Young's") |
| degrees of freedom, abbreviated *DOF* / *DOFs* | dof, dofs | prose (code excluded): 30 "DOF(s)", 17 "dof(s)" |
| eigenvalue (one word) | eigen value | 26 / 2 |
| isoparametric | iso-parametric | 63 / 0 |
| Poisson's ratio (straight apostrophe) | Poisson’s ratio | |

Variable names in code (`edof`, `Edof`, `ndof`) are not affected. All terminology counts exclude code and math blocks and inline code.

## 10. Python / MATLAB parity

* Both variants say the same thing. Only syntax, indexing and container types differ.
* Python text states 0-based indexing where it matters (e.g. `f[5]` is dof 6). `edof` and `Edof` hold 1-based dof numbers in both languages.
* A page that is only relevant to one language either sits in that manual alone (`exclude_patterns` or `only::` around the include) or carries the `matlab_only` note.
