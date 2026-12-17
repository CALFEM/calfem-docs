# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------# Fix field list 

import sys
import os
import shutil

# Shown as the title in the site header.
project = 'CALFEM - A Finite Element Toolbox (MATLAB)'
copyright = '2025, ...'
author = 'Per-Erik Austrell, Håkan Carlsson, Ola Dahlblom, Henrik Danielsson, Susanne Heyden, Jonas Lindemann, Anders Olsson, Karl-Gunnar Olsson, Kent Persson, Anders Peterson, Hans Petersson, Matti Ristinmaa, Göran Sandberg, Erik Serrano, Per-Anders Wernberg'
author_names = [name.strip() for name in author.split(',')]
latex_author = r'\\'.join(
    ', '.join(author_names[i:i + 2])
    for i in range(0, len(author_names), 2)
)

release = '0.1'

target_lang = "matlab"

if target_lang == 'matlab':
    tags.add('matlab')
else:
    tags.add('python')

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = ['sphinx.ext.autodoc',
    'sphinx.ext.doctest',
    'sphinx.ext.todo',
    'sphinx.ext.mathjax',
    'sphinx_copybutton',
    'sphinx_design',
    'sphinx_tabs.tabs',
    'sphinxcontrib.rsvgconverter',
    'myst_parser',
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.napoleon'
]

myst_enable_extensions = [
    "amsmath",
    "colon_fence",
    "deflist",
    "dollarmath",
    "html_admonition",
    "html_image",
    "linkify",
    "replacements",
    "smartquotes",
    "substitution",
    "tasklist",
    "fieldlist",
]

# Configure MathJax settings
mathjax_path = 'https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js'

# Set the source directory relative to conf.py location
import os
conf_dir = os.path.dirname(__file__)
source_dir = os.path.abspath(os.path.join(conf_dir, '..'))
sys.path.insert(0, source_dir)

# Resolve 'only:: python' / 'only:: matlab' while reading, so that labels and
# index entries of the other language are not registered (see _ext/only_language.py).
sys.path.insert(0, os.path.join(source_dir, '_ext'))
extensions.append('only_language')
# Inline code naming a documented function links to its page (see _ext/autolink_functions.py).
extensions.append('autolink_functions')
# Each function page lists the examples that call it (see _ext/used_in_examples.py).
extensions.append('used_in_examples')
# In the PDF a tab label ("Output") stays on the page of its code block
# (see _ext/latex_keep_tab_label.py).
extensions.append('latex_keep_tab_label')

# The copy button leaves out the >>> and ... prompts of interactive examples,
# so copied code runs as it is. Lines without a prompt (output) are skipped.
copybutton_prompt_text = r">>> |\.\.\. "
copybutton_prompt_is_regexp = True

templates_path = [os.path.join(source_dir, '_templates')]


def _included_files(src):
    """Files pulled into other pages with ``.. include::``.

    The example pages are included into examples.rst, and _snippets/ into
    the pages that use them. Excluding them stops Sphinx from also building
    each one as a separate page, which would define every label twice.
    Excluded files can still be included. (Function pages are separate pages,
    listed in the toctree of their group page.)
    """
    import re
    pattern = re.compile(r'^\s*\.\. include::\s+(\S+)', re.MULTILINE)
    found = set()
    for root, _dirs, files in os.walk(src):
        for name in files:
            if name.endswith('.rst'):
                with open(os.path.join(root, name), encoding='utf-8') as f:
                    found.update(m.replace('\\', '/') for m in pattern.findall(f.read()))
    return sorted(found)


def _toctree_children(src, pages):
    """Pages listed, directly or further down, in the toctrees of ``pages``.

    The function pages are their own HTML pages, listed in the toctree of their
    group page. When a group page is excluded from a manual, its function pages
    must be excluded too.
    """
    import re
    found, todo = [], list(pages)
    while todo:
        page = todo.pop()
        with open(os.path.join(src, page), encoding='utf-8') as f:
            text = f.read().replace('\r\n', '\n')
        for m in re.finditer(r'^([ \t]*)\.\. toctree::[^\n]*\n((?:\1[ \t]+.*\n|[ \t]*\n)*)', text, re.MULTILINE):
            for line in m.group(2).splitlines():
                name = line.strip()
                if name and not name.startswith(':'):
                    doc = name + '.rst'
                    if doc not in found:
                        found.append(doc)
                        todo.append(doc)
    return found


exclude_patterns = _included_files(source_dir)

# Pages that only have content for the other language. index.rst lists both
# variants in its toctree; the excluded one is skipped (see suppress_warnings).
# mesh_functions documents the Python-only GMSH library (calfem.mesh, calfem.geometry).
_other_language = ['general_purpose_python.rst', 'utility_functions.rst', 'mesh_functions.rst']
exclude_patterns += _other_language
exclude_patterns += _toctree_children(source_dir, _other_language)

# Argument names that differ between the MATLAB and Python implementations.
# Shared description text writes |arg-n| etc.; each manual shows its own name.
rst_prolog = """
.. |arg-n| replace:: :code:`n`
.. |arg-Qx| replace:: :code:`Qx`
.. |arg-Ex| replace:: :code:`Ex`
.. |arg-Ey| replace:: :code:`Ey`
.. |arg-Ez| replace:: :code:`Ez`
.. |arg-Ed| replace:: :code:`Ed`
.. |arg-Es| replace:: :code:`Es`
.. |arg-Edof| replace:: :code:`Edof`
.. |arg-Coord| replace:: :code:`Coord`
.. |arg-Dof| replace:: :code:`Dof`
.. |arg-cd| replace:: :code:`b`
.. |arg-eqp| replace:: :code:`eq`
"""

# index.rst lists pages that are excluded from one of the manuals.
suppress_warnings = ['toc.excluded']

rsvg_converter_bin = ""

if sys.platform.startswith('win'):
    # On Windows, rsvg-convert isn't typically available; rely on PATH if installed
    rsvg_converter_bin = shutil.which('rsvg-convert') or 'rsvg-convert'
else:
    # On other platforms, prefer an absolute path if available
    rsvg_converter_bin = shutil.which('rsvg-convert') or '/usr/bin/rsvg-convert'

rsvg_converter_args = ['--format=pdf']

# Enable SVG to PDF conversion for LaTeX
svg_converter = 'rsvg'

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'shibuya'

html_static_path = [os.path.join(source_dir, '_static')]

# Header logo: the CALFEM symbol, shown next to the title (see custom.css).
html_logo = os.path.join(source_dir, 'images', 'calfem-symbol-farg-mork-text.svg')
html_css_files = ['custom.css']

# Set the HTML title explicitly
html_title = 'CALFEM - A Finite Element Toolbox for MATLAB'

# Optional: Set a shorter title for the browser tab
html_short_title = 'CALFEM for MATLAB'

html_theme_options = {
    "github_url": "https://github.com/CALFEM/calfem-matlab/",
    "accent_color": "blue",
    "color_mode": "auto",
    "toctree_collapse": True,
    "toctree_titles_only": True,
}


#html_theme = 'alabaster'
#html_static_path = ['_static']

html_use_index = True

# Enable index generation for LaTeX
latex_use_index = True

# Force use of makeindex instead of xindy (which has Windows issues)
latex_use_xindy = False

# -- Options for LaTeX output ------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-latex-output

latex_engine = 'xelatex'

# Sphinx's default ['booktabs', 'colorrows'] stripes table rows. With
# LaTeX 2026-06 the colorrows code recurses until xelatex aborts with
# "TeX capacity exceeded" at the first table, truncating the PDF.
latex_table_style = ['booktabs']

latex_documents = [
    ('index', 'calfem-matlab.tex', 'CALFEM for MATLAB', latex_author, 'manual'),
]

#     'makeindex': r'\usepackage{makeidx}\makeindex',    


latex_elements = {
    'papersize': '',
    'makeindex': r'\usepackage{makeidx}\makeindex',
    # One column: long names such as calfem.vis_mpl.draw_nodal_values_contourf
    # do not fit in half the text width and ran into the other column.
    'printindex': r'\def\twocolumn[#1]{#1}\printindex',
    'pointsize': '10pt',
    'preamble': r"""
\geometry{
  paperwidth=170mm,
  paperheight=240mm,
  left=31mm,
  right=26mm,
  top=20mm,
  bottom=20mm
}

\makeatletter
\renewcommand{\sphinxcode}[1]{{\footnotesize\texttt{#1}}}
\renewcommand{\sphinxmaketitle}{%
  \let\sphinxrestorepageanchorsetting\relax
  \ifHy@pageanchor\def\sphinxrestorepageanchorsetting{\Hy@pageanchortrue}\fi
  \hypersetup{pageanchor=false}%
  \begin{titlepage}%
    \let\footnotesize\small
    \let\footnoterule\relax
    \noindent\rule{\textwidth}{1pt}\par
      \begingroup
       \def\endgraf{ }\def\and{\& }%
       \pdfstringdefDisableCommands{\def\\{, }}%
       \hypersetup{pdfauthor={\@author}, pdftitle={\@title}}%
      \endgroup
    \begin{flushright}%
      \sphinxlogo
      \py@HeaderFamily
      {\Huge \@title \par}
      {\itshape\LARGE \py@release\releaseinfo \par}
      \vfill
      {\LARGE
        \begin{minipage}{\textwidth}
          \raggedleft
          \@author
        \end{minipage}
        \par}
      \vfill\vfill
      {\large
       \@date \par
       \vfill
       \py@authoraddress \par
      }%
    \end{flushright}%
    \@thanks
  \end{titlepage}%
  \setcounter{footnote}{0}%
  \let\thanks\relax\let\maketitle\relax
  \clearpage
  \ifdefined\sphinxbackoftitlepage\sphinxbackoftitlepage\fi
  \if@openright\cleardoublepage\else\clearpage\fi
  \sphinxrestorepageanchorsetting
}
\makeatother

% Same math setup as the Python manual: 8pt math in 10pt text keeps the
% wide matrices inside the margins.
\usepackage{graphicx}
\usepackage{amsmath}

% Allow equations to break at binary operators and relations
\allowdisplaybreaks

% Use smaller math font globally - proper way
\DeclareMathSizes{10}{8}{6}{5}   % for 10pt text: 8pt math, 6pt script, 5pt scriptscript

\usepackage{fontspec}
\usepackage{sectsty}

\allsectionsfont{\sffamily}

% — Main text (serif): Crimson Text (installed system-wide)
\setmainfont[
  BoldFont       = {Crimson Text Bold},
  ItalicFont     = {Crimson Text Italic},
  BoldItalicFont = {Crimson Text Bold Italic},
  Script         = Latin
]{Crimson Text}

% — Headings (sans-serif): PT Sans
\setsansfont[
  BoldFont       = {PT Sans Bold},
  ItalicFont     = {PT Sans Italic},
  BoldItalicFont = {PT Sans Bold Italic},
  Script         = Latin
]{PT Sans}

% — Code (monospace): Noto Sans Mono
%\setmonofont[
%  BoldFont   = {Noto Sans Mono},
%  Script     = Latin
%]{Noto Sans Mono}

\setmonofont{Fira Code}


% — Force all headings into PT Sans:
\chapterfont   {\sffamily\fontsize{18}{22}\selectfont}
\sectionfont   {\sffamily\fontsize{14}{16}\selectfont}
\subsectionfont{\sffamily\fontsize{12}{14}\selectfont}

\usepackage{xcolor}
\definecolor{codebg}{rgb}{0.95,0.95,0.95}

\usepackage{fancyvrb}
\usepackage{fvextra}
\usepackage{tcolorbox}
\tcbuselibrary{skins,breakable}

\makeatletter
\renewenvironment{sphinxVerbatim}[1][]{%
  \VerbatimEnvironment
  % Start the shaded, rounded box:
  \begin{tcolorbox}[
      enhanced,
      breakable,
      colback=codebg,      % fill
      colframe=codebg,     % invisible border
      boxrule=0pt,
      arc=4pt,             % rounded corners
      outer arc=4pt,
      left=0pt,right=0pt,
      top=1mm,bottom=1mm
    ]%
  % Now the actual FV code with all your options:
  \begin{Verbatim}[%
    commandchars=\\\{\},%
    framesep=4pt,%
    framerule=0pt,%
    breaklines=true,%
    breakanywhere=true,%    
    xleftmargin=4pt,%
    xrightmargin=4pt,%
    fontsize=\scriptsize,%
    #1% preserve any per‐block overrides
  ]%
}{%
  \end{Verbatim}
  \end{tcolorbox}
}
\makeatother

\usepackage{fancyhdr}

% Define custom page style
\fancypagestyle{normal}{
    \fancyhf{}
    % One-sided document (extraclassoptions oneside): chapter name on the right
    \fancyhead[R]{\small\nouppercase{\leftmark}}
    
    % Footers: Page numbers on outer edges
    \fancyfoot[R]{\thepage}
    \fancyfoot[L]{\sffamily \tiny \copyright\ Structural Mechanics and Solid Mechanics}
    
    \renewcommand{\headrulewidth}{0.4pt}
    \renewcommand{\footrulewidth}{0pt}
}

% Apply the style
\pagestyle{normal}

% Override the plain style used by chapter pages
\fancypagestyle{plain}{
    \fancyhf{}
    \fancyfoot[R]{\thepage}
    \fancyfoot[L]{\sffamily \tiny \copyright\ FÖRFATTAREN OCH STUDENTLITTERATUR}
    \renewcommand{\headrulewidth}{0pt}
    \renewcommand{\footrulewidth}{0pt}
}

% Ensure proper chapter and section marking
\renewcommand{\chaptermark}[1]{\markboth{\chaptername\ \thechapter.\ #1}{}}
% \renewcommand{\sectionmark}[1]{\markright{\thesection.\ #1}}
\renewcommand{\sectionmark}[1]{\markright{#1}}

% Force the page style after Sphinx sets its own
\AtBeginDocument{\pagestyle{normal}}

% Fix field list alignment - remove quote indentation and add spacing between field name and description
\renewenvironment{quote}
  {\list{}{\leftmargin0pt \rightmargin0pt}\item\relax}
  {\endlist}

\makeatletter
% Redefine field list formatting
\def\sphinxfieldlistitem#1#2{%
  \item[{\sffamily\bfseries #1}] {\sffamily #2}%
}
\makeatother

\makeatletter
\renewenvironment{description}%
{\list{}{\labelwidth\z@ \itemindent-\leftmargin
         \let\makelabel\descriptionlabel}}%
{\endlist}
\renewcommand*\descriptionlabel[1]{\hspace\labelsep
                                   \sffamily\bfseries\fontsize{9}{11}\selectfont #1}

% Keep a field heading (Syntax, Description, ...) on the same page as the
% first lines of its body. The heading is the first line of the paragraph
% that holds the body text, so \clubpenalty forbids a break right after it.
\let\calfem@lineitem\sphinxlineitem
\renewcommand\sphinxlineitem{\Needspace{7\baselineskip}\clubpenalty\@M\calfem@lineitem}

% \sffamily\bfseries #1                                   
                                   
\makeatother

""",
    #'fvset': r"""\fvset{frame=none, framerule=0pt, framesep=20pt, xleftmargin=0pt, xrightmargin=0pt, fontsize=\scriptsize}""",
    'figure_align': 'htbp',
    'sphinxsetup': 'verbatimwithframe=false'
}


# latex_elements = {
#     # The paper size ('letterpaper' or 'a4paper').
#     'papersize': 'a5paper',

#     # The font size ('10pt', '11pt' or '12pt').
#     'pointsize': '10pt',

#     # Additional stuff for the LaTeX preamble.
#     'preamble': '',

#     # Latex figure (float) alignment
#     'figure_align': 'htbp',

#     'sphinxsetup': r'''
#         hmargin=1.5cm, 
#         vmargin=2cm,
#     ''',
# }

# latex_logo = 'images/calfem.logo.bw.svg'
