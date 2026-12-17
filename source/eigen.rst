.. _eigen:
.. index::
   single: eigen
   single: eigenvalue problem
   single: modal analysis
   single: natural frequencies
   single: mode shapes
   pair: dynamics; eigenvalues
   pair: modal; analysis
   pair: vibration; analysis
   pair: generalized; eigenvalue

eigen
^^^^^

:Purpose:

    Solve the generalized eigenvalue problem.

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            L = eigen(K, M)
            L = eigen(K, M, b)
            [L, X] = eigen(K, M)
            [L, X] = eigen(K, M, b)

    .. only:: python

        .. code-block:: python

            L, X = cfc.eigen(K, M)
            L, X = cfc.eigen(K, M, b)

:Description:

    :code:`eigen` solves the eigenvalue problem

    .. math::

        | \mathbf{K} - \lambda \mathbf{M} | = 0

    where :math:`\mathbf{K}` and :math:`\mathbf{M}` are square matrices. The eigenvalues :math:`\lambda` are stored in the vector :math:`\mathbf{L}` and the corresponding eigenvectors in the matrix :math:`\mathbf{X}`.

    .. only:: python

        In Python, :code:`eigen` always returns both :code:`L` and :code:`X`.

    If certain rows and columns in matrices :math:`\mathbf{K}` and :math:`\mathbf{M}` are to be eliminated in computing the eigenvalues, :code:`b` must be given in the function. The rows (and columns) that are to be eliminated are described in the vector :code:`b` defined as

    :code:`b`:math:`=\begin{bmatrix}
    dof_1 \\
    dof_2 \\
    \vdots \\
    dof_{nb}
    \end{bmatrix}`

    The computed eigenvalues are given in order ranging from the smallest to the largest. The eigenvectors are normalized so that

    .. math::

        \mathbf{X}^T \mathbf{M} \mathbf{X} = \mathbf{I}

    where :math:`\mathbf{I}` is the identity matrix.

:Example:

    Two masses, :math:`m_1 = 2` and :math:`m_2 = 1`, are connected by springs. The eigenvalues are the squared circular frequencies :math:`\omega^2`, and the natural frequencies in Hz follow as :math:`\sqrt{\lambda}/2\pi`. The eigenvectors are normalized so that :math:`\mathbf{X}^T\mathbf{M}\mathbf{X} = \mathbf{I}`; their signs are arbitrary.

    .. only:: python

        .. code-block:: python

            import numpy as np
            import calfem.core as cfc

            K = np.array([
                [ 2000.0, -1000.0],
                [-1000.0,  1000.0]
            ])
            M = np.array([
                [2.0, 0.0],
                [0.0, 1.0]
            ])

            L, X = cfc.eigen(K, M)
            print(L)
            print(X)
            print(np.sqrt(L) / (2 * np.pi))

        .. code-block:: none
            :caption: Output

            [ 292.89321881 1707.10678119]
            [[ 0.5        -0.5       ]
             [ 0.70710678  0.70710678]]
            [2.72379733 6.57582846]

    .. only:: matlab

        .. code-block:: matlab

            K = [ 2000 -1000;
                 -1000  1000];
            M = [2 0;
                 0 1];

            [L, X] = eigen(K, M)
            freq = sqrt(L) / (2*pi)

        .. code-block:: none
            :caption: Output

            L =
               1.0e+03 *
                0.2929
                1.7071
            X =
               -0.5000   -0.5000
               -0.7071    0.7071
            freq =
                2.7238
                6.5758
