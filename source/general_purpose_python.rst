.. only:: python

    General purpose functions
    =========================

    The following are general purpose commands for managing variables, workspace, and output in Python and IPython sessions. They correspond to the general purpose functions of the MATLAB version of CALFEM; the corresponding MATLAB command is given in parentheses in each heading. Commands that start with :code:`%` are IPython magic commands and are not available in a plain Python session.

    General functions
    -----------------

    help, ?, ?? (help)
    ^^^^^^^^^^^^^^^^^^

    .. index:: help

    :Purpose:

        Display documentation for a specific function or object.

    :Syntax:

        .. code-block:: ipython

            help(function_name)
            function_name?
            function_name??

    :Description:

        :code:`help(function_name)` displays the docstring/documentation for the specified function.
        :code:`function_name?` shows a summary in IPython.
        :code:`function_name??` shows the full docstring and source if available.

    :Example:

        Typing

        .. code-block:: ipython

            help(len)
            len?
            len??

        yields documentation for the :code:`len` function.

    :Note:

        In IPython, :code:`?` and :code:`??` are convenient shortcuts.

    inspect.getsource, %pycat (type)
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    .. index:: type

    :Purpose:

        List the source code of a function or the contents of a file.

    :Syntax:

        .. code-block:: python

            import inspect
            print(inspect.getsource(cfc.spring1e))
            %pycat filename.py

    :Description:

        :code:`inspect.getsource(function)` returns the source code of a Python function as a string.
        :code:`%pycat filename.py` (IPython) displays the contents of a file with syntax highlighting. In IPython, :code:`function_name??` also shows the source.

    :Note:

        The Python built-in :code:`type(obj)` is different: it returns the type of an object, for example :code:`numpy.ndarray`.

    Line continuation (...)
    ^^^^^^^^^^^^^^^^^^^^^^^

    .. index:: line continuation

    :Purpose:

        Line continuation.

    :Syntax:

        .. code-block:: python

            total = a + b + \
                    c

            total = (a + b +
                     c)

    :Description:

        A statement continues on the next line when the line ends with a backslash ``\``. Inside parentheses, brackets and braces no marker is needed, which is usually the clearer choice.

        Unlike MATLAB, :code:`...` does not continue a line in Python. It is the :code:`Ellipsis` object.

    :Note:

        In IPython, multi-line statements are handled automatically.

    # (%)
    ^^^^^

    :Purpose:

        Write a comment line.

    :Syntax:

        .. code-block:: python

            # arbitrary text

    :Description:

        Any text after :code:`#` is a comment.

    :Note:

        This is standard Python syntax.

    Variables and workspace
    -----------------------

    del, %reset (clear)
    ^^^^^^^^^^^^^^^^^^^

    .. index:: clear

    :Purpose:

        Remove variables from workspace.

    :Syntax:

        .. code-block:: python

            del var1, var2
            %reset

    :Description:

        :code:`del var1` deletes a variable.
        :code:`%reset` (IPython magic) clears all variables (asks for confirmation).

    :Note:

        Use with caution; :code:`%reset` cannot be undone.

    print, display (disp)
    ^^^^^^^^^^^^^^^^^^^^^

    .. index:: disp

    :Purpose:

        Display a variable.

    :Syntax:

        .. code-block:: python

            print(A)
            display(A)  # in Jupyter/IPython

    :Description:

        :code:`print(A)` prints the value of :code:`A`.
        :code:`display(A)` (from :code:`IPython.display`) can be used for rich display in Jupyter.

    np.load, np.loadtxt (load)
    ^^^^^^^^^^^^^^^^^^^^^^^^^^

    .. index:: load

    :Purpose:

        Load variables from disk.

    :Syntax:

        .. code-block:: python

            import numpy as np
            A = np.load('filename.npy')
            data = np.loadtxt('filename.txt')

    :Description:

        Use :code:`np.load` for binary NumPy files, :code:`np.loadtxt` or :code:`pandas.read_csv` for text files.

    :Note:

        There is no direct equivalent to MATLAB's :code:`load` for .mat files, but :code:`scipy.io.loadmat` can be used for MATLAB files.

    np.save, np.savetxt (save)
    ^^^^^^^^^^^^^^^^^^^^^^^^^^

    .. index:: save

    :Purpose:

        Save variables to disk.

    :Syntax:

        .. code-block:: python

            np.save('filename.npy', A)
            np.savetxt('filename.txt', A)

    :Description:

        Use :code:`np.save` for binary, :code:`np.savetxt` for text files. For multiple variables, consider using :code:`np.savez` or :code:`pickle`.

    %who, %whos (who, whos)
    ^^^^^^^^^^^^^^^^^^^^^^^

    .. index:: who
    .. index:: whos

    :Purpose:

        List variables in the workspace.

    :Syntax:

        .. code-block:: python

            %who
            %whos

    :Description:

        :code:`%who` lists variable names.
        :code:`%whos` gives detailed info.

    :Note:

        These are IPython magic commands.

    Files and command window
    ------------------------

    %logstart, %logstop (diary)
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^

    .. index:: diary

    :Purpose:

        Save session output to a file.

    :Syntax:

        .. code-block:: python

            %logstart filename
            %logstop

    :Description:

        :code:`%logstart filename` begins logging input/output to a file.
        :code:`%logstop` stops logging.

    :Note:

        These are IPython magic commands.

    np.set_printoptions (format)
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    .. index:: format

    :Purpose:

        Control output display format.

    :Syntax:

        .. code-block:: python

            # For NumPy arrays:
            np.set_printoptions(precision=5)
            np.set_printoptions(precision=15, suppress=True)

    :Description:

        Use :code:`np.set_printoptions` to control NumPy array display precision.

    :Note:

        For pandas DataFrames, use :code:`pd.set_option`.

    exit, quit (quit)
    ^^^^^^^^^^^^^^^^^

    .. index:: quit

    :Purpose:

        Terminate session.

    :Syntax:

        .. code-block:: python

            exit()
            quit()

    :Description:

        :code:`exit()` or :code:`quit()` exits the Python interpreter or IPython session.

    :Note:

        In Jupyter, use :code:`exit()` in a cell.

