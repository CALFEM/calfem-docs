.. _ritz:
.. index::
   single: ritz
   single: Lanczos method
   single: eigenvalue approximation
   single: modal analysis
   single: iterative eigenvalue
   pair: eigenvalue; approximation
   pair: Lanczos; method
   pair: modal; analysis
   pair: iterative; solver
   pair: Ritz; vectors

ritz
^^^^

.. include:: _snippets/matlab_only.rst

:Purpose:

    Compute approximative eigenvalues and eigenvectors by the Lanczos method.

:Syntax:

    .. code-block:: matlab

        L = ritz(K, M, f, m)
        L = ritz(K, M, f, m, b)
        [L, X] = ritz(K, M, f, m)
        [L, X] = ritz(K, M, f, m, b)

:Description:

    ``ritz`` computes, by the use of the Lanczos algorithm, ``m`` approximative eigenvalues and ``m`` corresponding eigenvectors for a given pair of *n*-by-*n* matrices ``K`` and ``M`` and a given non-zero starting vector ``f``.

    If certain rows and columns in matrices :math:`\mathbf{K}` and :math:`\mathbf{M}` are to be eliminated in computing the eigenvalues, :math:`\mathbf{b}` must be given in the command. The rows (and columns) to be eliminated are described in the vector :math:`\mathbf{b}` defined as

    .. math::

        \mathbf{b} = \begin{bmatrix}
        dof_1 \\
        dof_2 \\
        \vdots \\
        dof_{nb}
        \end{bmatrix}

    .. note::

        If the number of vectors, ``m``, is chosen less than the total number of degrees-of-freedom, :math:`n`, only about the first ``m/2`` Ritz vectors are good approximations of the true eigenvectors. Recall that the Ritz vectors satisfy the ``M``-orthonormality condition

    .. math::

        \mathbf{X}^T \mathbf{M} \mathbf{X} = \mathbf{I}

    where :math:`\mathbf{I}` is the identity matrix.

:Example:

    For a chain of four springs and unit masses, ``ritz`` with :math:`m = 4` vectors gives the same eigenvalues as ``eigen``. With :math:`m = 2` the lowest eigenvalue is still exact, while the second one is only an approximation.

    .. code-block:: matlab

        K = [ 2 -1  0  0;
             -1  2 -1  0;
              0 -1  2 -1;
              0  0 -1  1] * 1000;
        M = eye(4);
        f = [0; 0; 0; 1];

        L = ritz(K, M, f, 4)
        Le = eigen(K, M)
        L2 = ritz(K, M, f, 2)

    .. code-block:: none
        :caption: Output

        L =
           1.0e+03 *
            0.1206
            1.0000
            2.3473
            3.5321
        Le =
           1.0e+03 *
            0.1206
            1.0000
            2.3473
            3.5321
        L2 =
           1.0e+03 *
            0.1206
            1.0736
