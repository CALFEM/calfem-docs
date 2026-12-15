************
Introduction
************

.. only:: matlab

    CALFEM is a MATLAB toolbox for finite element applications. This manual concerns mainly the finite element functions, but it also contains descriptions of some often-used MATLAB functions.

    The finite element analysis can be carried out either interactively or in a batch-oriented fashion. In the interactive mode, the functions are evaluated one by one in the MATLAB command window. In the batch-oriented mode, a sequence of functions is written in a file with the extension :code:`.m` (an m-file) and evaluated by writing the file name in the command window. The batch-oriented mode is a more flexible way of performing finite element analysis because the :code:`.m` file can be written in an ordinary editor. This way of using CALFEM is recommended because it gives a structured organization of the functions. Changes and reruns are also easily executed in the batch-oriented mode.

    The CALFEM functions are m-files in the :code:`fem` directory of the CALFEM distribution. To use them, this directory must be on the MATLAB search path, for example:

    .. code-block:: matlab

        addpath('path/to/calfem/fem')

.. only:: python

    CALFEM is a Python package for finite element applications. This manual concerns mainly the finite element functions, but it also contains descriptions of some often-used Python functions.

    The finite element analysis can be carried out either interactively or in a batch-oriented fashion. In the interactive mode, the functions are evaluated one by one in an interactive Python session. In the batch-oriented mode, a sequence of functions is written in a file with the extension :code:`.py` and evaluated by running the Python interpreter with the file name as an argument. The batch-oriented mode is a more flexible way of performing finite element analysis because the :code:`.py` file can be written in an ordinary editor. This way of using CALFEM is recommended because it gives a structured organization of the functions. Changes and reruns are also easily executed in the batch-oriented mode.

    CALFEM for Python is installed from the Python Package Index with

    .. code-block:: none

        pip install calfem-python

    which also installs NumPy, SciPy, Matplotlib and Gmsh (used by the mesh functions). Python 3.9 or later is required. Vectors and matrices in CALFEM are NumPy arrays, so most programs also import NumPy:

    .. code-block:: python

        import numpy as np

    To use the CALFEM package, it must first be imported. This is done by the command:

.. only:: python

    .. code-block:: python

        import calfem.core as cfc

    The functions of this package are then available with the prefix :code:`cfc`. So the function :code:`spring1e` is called as :code:`cfc.spring1e`.

    Plot functions are available in the :code:`calfem.vis_mpl` package. To use these functions, this package must also be imported:

    .. code-block:: python

        import calfem.vis_mpl as cfv

    These functions are then called with the prefix :code:`cfv`. So the function :code:`eldraw2` is called as :code:`cfv.eldraw2`.

    Functions for printing arrays and text, used in the examples, are in the :code:`calfem.utils` package:

    .. code-block:: python

        import calfem.utils as cfu

A command line typically consists of functions for vector and matrix operations, calls to functions in the CALFEM finite element library, or commands for workspace operations. An example of a command line for a matrix operation is:

.. only:: matlab

    .. code-block:: matlab

        C = A + B'

    where the two-by-two matrices :code:`A` and :code:`B` are added together, and the result is stored in matrix :code:`C`. The matrix :code:`B'` is the transpose of :code:`B`. In MATLAB, the transpose operator is denoted by a single quote :code:`'`.

.. only:: python

    .. code-block:: python

        C = A + B.T

    where the two-by-two matrices :code:`A` and :code:`B`, created for example as :code:`A = np.array([[1, 2], [3, 4]])`, are added together, and the result is stored in matrix :code:`C`. The matrix :code:`B.T` is the transpose of :code:`B`. In Python, the transpose of a NumPy array is given by its attribute :code:`.T`.

An example of a call to the element library is:

.. only:: matlab

  .. code-block:: matlab

    Ke = spring1e(ep)

.. only:: python

    .. code-block:: python

        Ke = cfc.spring1e(ep)

where the two-by-two element stiffness matrix :math:`\mathbf{K}^e` for a spring element is computed and stored in the variable :code:`Ke`. The input argument is given within parentheses :code:`( )` after the name of the function and is in this case :code:`ep`, containing the spring stiffness :math:`k`. Some functions have multiple input arguments and/or multiple output arguments. For example:

.. only:: matlab

    .. code-block:: matlab

        [L, X] = eigen(K, M)

    computes the eigenvalues and eigenvectors of a pair of matrices
    :code:`K` and :code:`M`. The output variables, the eigenvalues :math:`\lambda`, stored in the vector :code:`L` and the corresponding eigenvectors stored in the matrix :code:`X` are surrounded by brackets :code:`[ ]` and separated by commas. The input arguments are given inside the parentheses :code:`( )` and also separated by commas.

.. only:: python

    .. code-block:: python

        L, X = cfc.eigen(K, M)

    computes the eigenvalues and eigenvectors of a pair of matrices
    :code:`K` and :code:`M`. The output variables, the eigenvalues :math:`\lambda`, stored in the vector :code:`L` and the corresponding eigenvectors stored in the matrix :code:`X` are separated by commas. The input arguments are given inside the parentheses :code:`( )` and also separated by commas.

The statement:

.. only:: matlab

    .. code-block:: matlab

        help function

.. only:: python

    .. code-block:: python

        help(function)

provides information about the purpose and syntax for the specified function.

The available functions are organized in groups as follows. Each group is described in a separate chapter.

.. only:: matlab

    .. list-table:: Groups of functions
        :widths: 40 100
        :header-rows: 0

        * - Material functions
          - For computing material matrices
        * - Element functions
          - For computing element matrices and element forces
        * - System functions
          - For setting up and solving systems of equations
        * - Graphics functions
          - For plotting
        * - General purpose commands
          - For managing variables, workspace, output etc.
        * - Statements and macros
          - For algorithm definitions
        * - Matrix functions
          - For matrix handling

.. only:: python

    .. list-table:: Groups of functions
        :widths: 40 100
        :header-rows: 0

        * - Material functions
          - For computing material matrices
        * - Element functions
          - For computing element matrices and element forces
        * - System functions
          - For setting up and solving systems of equations
        * - Mesh functions
          - For generating meshes with GMSH and applying boundary conditions
        * - Graphics functions
          - For plotting
        * - General purpose commands
          - For managing variables, workspace, output etc.
        * - Utility functions
          - For printing arrays and text and controlling log output
        * - Statements and macros
          - For algorithm definitions
        * - Matrix functions
          - For matrix handling

A typical analysis
==================

A finite element analysis with CALFEM follows the same steps whatever the type of problem:

1. Describe the model: the topology matrix :code:`edof`, which connects the degrees of freedom of each element to the global ones, the element coordinates and the element properties.
2. Compute the element matrices with an element function, for example :code:`bar2e`, and assemble them into the global system with :code:`assem`.
3. Apply the loads and boundary conditions and solve the system with :code:`solveq`.
4. Extract the nodal values of each element with :code:`extract_ed` and compute section forces, stresses or flows with the corresponding element function, for example :code:`bar2s`.
5. Present the results with the graphics functions.

.. only:: python

    The examples chapter shows these steps for a range of problems. The first example, :ref:`exs_spring`, is a small spring system that can be followed by hand.

.. only:: matlab

    The examples chapter shows these steps for a range of problems. The first example, :ref:`exs_spring_ml`, is a small spring system that can be followed by hand.
