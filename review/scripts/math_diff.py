"""Compare the math of each function page with the legacy LaTeX manual.

Usage: python math_diff.py SOURCE_DIR LEGACY_DIR [page ...]

For each rst page with a legacy .tex of the same name, the math of the
Description and Theory sections is reduced to a token stream (font,
spacing and layout commands dropped) and the two streams are diffed.
Every difference is printed with some context, so a reader can decide
whether the conversion changed a formula.
"""
import difflib
import re
import sys
from pathlib import Path

DROP = {
    r'\;', r'\,', r'\:', r'\!', r'\quad', r'\qquad', r'\left', r'\right',
    r'\displaystyle', r'\ds', r'\scriptsize', r'\scriptstyle', r'\small',
    r'\bf', r'\mathbf', r'\boldsymbol', r'\bmm', r'\boldmath', r'\rm',
    r'\mathrm', r'\it', r'\mathit', r'\big', r'\Big', r'\bigg', r'\lefteqn',
    r'\nonumber', r'\\', '&', r'\ ', '~', r'\mathsf', r'\textsf', r'\sf',
    r'\text', r'\mbox', r'\tt', r'\mathtt', r'\textrm', r'\hbox', '\\\n',
    r'\cdot', r'\notag',
}
ALIAS = {r'\dfrac': r'\frac', r'\tfrac': r'\frac', r'\ldots': r'\dots',
         r'\cdots': r'\dots', r'\varphi': r'\phi', r'\epsilon': r'\varepsilon',
         r'\T': 'T', r'\le': r'\leq', r'\ne': r'\neq'}
TOK = re.compile(r'\\[a-zA-Z]+|\\.|[0-9.]+|[a-zA-Z]|\S')


def tokens(math):
    math = re.sub(r'\\(hspace|vspace|rule)\*?\{[^}]*\}(\{[^}]*\})?', ' ', math)
    math = re.sub(r'\\arraycolsep\s*=?\s*[0-9.]+\s*[a-z]+', ' ', math)
    math = re.sub(r'\\begin\{array\}\{(?:[^{}]|\{[^{}]*\})*\}', ' ', math)
    math = re.sub(r'\\(begin|end)\{[a-zA-Z*]+\}', ' ', math)
    math = re.sub(r'\\label\{[^}]*\}', ' ', math)
    math = re.sub(r'\\\\\*?\s*\[[^\]]*\]', ' ', math)        # \\[2mm]
    # code names are not math: \sf{ex}, {\sf ex}, \bm{ex}, \mathtt{ex}
    math = re.sub(r'\\(sf|bm|mathtt|texttt|tt|mathsf|textsf)\s*\{([^}]*)\}', ' ', math)
    math = re.sub(r'\\(sf|tt)\s+[A-Za-z0-9_]+', ' ', math)
    out = []
    for t in TOK.findall(math):
        t = ALIAS.get(t, t)
        if t in DROP or t in '{}()[]|.,;:':
            continue
        if t == '-' and out and out[-1] == r'\frac':   # \frac{-a}{b} = -\frac{a}{b}
            out[-1:] = ['-', r'\frac']
            continue
        out.append(t)
    return out


def sections(text, start, ends):
    """Return {name: body} for Description and Theory."""
    res = {}
    for name in ('Description', 'Theory'):
        m = re.search(start.format(name=name), text)
        if not m:
            continue
        rest = text[m.end():]
        e = re.search(ends, rest)
        res[name] = rest[:e.start()] if e else rest
    return res


def rst_math(body):
    out, keep = [], []
    lines = body.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'\s*\.\. (math|code-block)::', line)
        if m:
            ind = len(line) - len(line.lstrip())
            i += 1
            block = []
            while i < len(lines) and (not lines[i].strip() or
                                      len(lines[i]) - len(lines[i].lstrip()) > ind):
                if not re.match(r'\s*:(label|nowrap|linenos|caption):', lines[i]):
                    block.append(lines[i])
                i += 1
            if m.group(1) == 'math':
                out.append('\n'.join(block))
            keep.append('@@MATH@@' if m.group(1) == 'math' else '')
            continue
        keep.append(line)
        i += 1
    text = '\n'.join(keep)
    res = []
    blocks = iter(out)
    for m in re.finditer(r'@@MATH@@|:math:`(.*?)`', text, re.S):
        res.append(next(blocks) if m.group(0) == '@@MATH@@' else m.group(1))
    return res


def tex_math(body):
    body = re.sub(r'(?<!\\)%.*', '', body)
    pat = re.compile(r'\\begin\{(eqnarray\*?|equation\*?|displaymath|align\*?)\}(.*?)'
                     r'\\end\{\1\}|\$\$(.*?)\$\$|\$(.*?)\$|\\\[(.*?)\\\]', re.S)
    return [next(g for g in m.groups()[1:] if g is not None) for m in pat.finditer(body)]


def stream(chunks):
    toks = []
    for c in chunks:
        toks.extend(tokens(c))
    return toks


def show(a, b, i1, i2, j1, j2, ctx=8):
    left = ' '.join(a[max(0, i1 - ctx):i1])
    right = ' '.join(a[i2:i2 + ctx])
    return (f"    ...{left} [[ {' '.join(a[i1:i2]) or '-'} ]] {right}...\n"
            f"    legacy:          [[ {' '.join(b[j1:j2]) or '-'} ]]")


def main():
    src, leg = Path(sys.argv[1]), Path(sys.argv[2])
    only = set(sys.argv[3:])
    total = 0
    for rst in sorted(src.glob('*.rst')):
        name = rst.stem
        tex = leg / f'{name}.tex'
        if only and name not in only or not tex.exists() or name.startswith('ex'):
            continue
        rtext = rst.read_text(encoding='utf-8')
        if ':Theory:' not in rtext and ':Description:' not in rtext:
            continue
        ttext = tex.read_text(encoding='latin-1')
        rs = sections(rtext, r'(?m)^:{name}:', r'(?m)^:[A-Z][A-Za-z ]+:')
        ts = sections(ttext, r'\\tag\{{{name}:?\}}', r'\\tag\{|\\end\{tagx\}')
        report = []
        for sec in ('Description+Theory',):
            a = stream(rst_math(rs.get('Description', '') + '\n' + rs.get('Theory', '')))
            b = stream(tex_math(ts.get('Description', '') + '\n' + ts.get('Theory', '')))
            if not a and not b:
                continue
            sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
            ops = [o for o in sm.get_opcodes() if o[0] != 'equal']
            # a block that only moved shows up as a delete plus an insert
            dels = [tuple(a[o[1]:o[2]]) for o in ops if o[0] == 'delete']
            ins = [tuple(b[o[3]:o[4]]) for o in ops if o[0] == 'insert']
            moved = set(dels) & set(ins)
            for op, i1, i2, j1, j2 in ops:
                if op == 'delete' and tuple(a[i1:i2]) in moved or \
                   op == 'insert' and tuple(b[j1:j2]) in moved:
                    continue
                report.append(f'  {op}\n' + show(a, b, i1, i2, j1, j2))
        if report:
            total += len(report)
            print(f'== {name} ({len(report)})')
            print('\n'.join(report))
    print(f'\n{total} differences')


if __name__ == '__main__':
    main()
