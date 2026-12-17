.. _statcon:
.. index::
   single: statcon
   single: static condensation
   single: model reduction
   single: equation reduction
   pair: finite element; reduction
   pair: static; condensation
   pair: model; reduction
   pair: equation; elimination

statcon
^^^^^^^

:Purpose:

    Reduce system of equations by static condensation.

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            [K1, f1] = statcon(K, f, b)

    .. only:: python

        .. code-block:: python

            K1, f1 = cfc.statcon(K, f, cd)

:Description:

    :code:`statcon` reduces a system of equations

    .. math::

        \mathbf{K}\;\mathbf{a} = \mathbf{f}

    by static condensation.

    The degrees of freedom to be eliminated are supplied to the function by the vector

    |arg-cd|:math:`= \begin{bmatrix}
    dof_1 \\
    dof_2 \\
    \vdots \\
    dof_{nb}
    \end{bmatrix}`

    where each row in |arg-cd| contains one degree of freedom to be eliminated.

    The elimination gives the reduced system of equations

    .. math::

        \mathbf{K}_1\;\mathbf{a}_1 = \mathbf{f}_1

    where :math:`\mathbf{K}_1` and :math:`\mathbf{f}_1` are stored in :code:`K1` and :code:`f1` respectively.

:Example:

    Degree of freedom 2 of the spring system from the :code:`assem` example is eliminated. The reduced system connects degrees of freedom 1 and 3 by the two springs in series, with the stiffness :math:`1500 \cdot 1000 / 2500 = 600`.

    .. only:: python

        .. code-block:: python

            import numpy as np
            import calfem.core as cfc

            K = np.array([
                [ 1500.0, -1500.0,     0.0],
                [-1500.0,  2500.0, -1000.0],
                [    0.0, -1000.0,  1000.0]
            ])
            f = np.array([[0.0], [0.0], [100.0]])

            K1, f1 = cfc.statcon(K, f, np.array([2]))
            print(K1)
            print(f1)

        .. code-block:: none
            :caption: Output

            [[ 600. -600.]
             [-600.  600.]]
            [[  0.]
             [100.]]

    .. only:: matlab

        .. code-block:: matlab

            K = [ 1500 -1500     0;
                 -1500  2500 -1000;
                     0 -1000  1000];
            f = [0; 0; 100];

            [K1, f1] = statcon(K, f, [2])

        .. code-block:: none
            :caption: Output

            K1 =
               600  -600
              -600   600
            f1 =
                 0
               100
