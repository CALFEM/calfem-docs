.. _solveq:
.. index::
   single: solveq
   single: equation solver
   single: linear system
   single: boundary conditions
   pair: finite element; solver
   pair: linear algebra; solver
   pair: boundary conditions; enforcement
   pair: system; solution

solveq
^^^^^^

:Purpose:

    Solve equation system.

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            a = solveq(K, f)
            [a, r] = solveq(K, f, bc)

    .. only:: python

        .. code-block:: python

            a = cfc.solveq(K, f)
            a, r = cfc.solveq(K, f, bcPrescr)
            a, r = cfc.solveq(K, f, bcPrescr, bcVal)

:Description:

    The function :code:`solveq` solves the equation system

    .. math::

        \mathbf{K}\;\mathbf{a} = \mathbf{f}

    where :math:`\mathbf{K}` is a matrix and :math:`\mathbf{a}` and :math:`\mathbf{f}` are vectors.

    The matrix :math:`\mathbf{K}` and the vector :math:`\mathbf{f}` must be predefined. The solution of the system of equations is stored in a vector :math:`\mathbf{a}` which is created by the function.

    .. only:: matlab

        If some values of :math:`\mathbf{a}` are to be prescribed, the row number and the corresponding values are given in the boundary condition matrix

        :code:`bc`:math:`= \left[
        \begin{array}{c}
        dof_1 \\
        dof_2 \\
        \vdots \\
        dof_{nbc}
        \end{array}
        \quad
        \begin{array}{c}
        u_1 \\
        u_2 \\
        \vdots \\
        u_{nbc}
        \end{array}
        \right]`

        where the first column contains the row numbers and the second column the corresponding prescribed values.

    .. only:: python

        If some values of :math:`\mathbf{a}` are to be prescribed, the row number and the corresponding values are given in the boundary condition matrices

        :code:`bcPrescr`:math:`= \left[
        \begin{array}{c}
        dof_1 \\
        dof_2 \\
        \vdots \\
        dof_{nbc}
        \end{array}
        \right]`
        :math:`\qquad`
        :code:`bcVal`:math:`= \left[
        \begin{array}{c}
        u_1 \\
        u_2 \\
        \vdots \\
        u_{nbc}
        \end{array}
        \right]`

        where :code:`bcPrescr` contains the row numbers and :code:`bcVal` the corresponding prescribed values. If :code:`bcVal` is omitted, all prescribed values are assumed to be 0.

    When boundary conditions are given, the support forces :code:`r` can also be returned. They are computed according to

    :code:`r`:math:`= \mathbf{K}\;\mathbf{a} - \mathbf{f}`

:Example:

    The spring system from the :code:`assem` example is fixed at degree of freedom 1 and loaded by a force of 100 at degree of freedom 3. :code:`solveq` returns the displacements :code:`a` and the support reactions :code:`r`; the reaction at the fixed degree of freedom balances the applied load.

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

            bc = np.array([1])
            a, r = cfc.solveq(K, f, bc)
            print(a)
            print(r)

        .. code-block:: none
            :caption: Output

            [[0.        ]
             [0.06666667]
             [0.16666667]]
            [[-100.]
             [   0.]
             [   0.]]

    .. only:: matlab

        .. code-block:: matlab

            K = [ 1500 -1500     0;
                 -1500  2500 -1000;
                     0 -1000  1000];
            f = [0; 0; 100];

            bc = [1 0];
            [a, r] = solveq(K, f, bc)

        .. code-block:: none
            :caption: Output

            a =
                     0
                0.0667
                0.1667
            r =
             -100.0000
                     0
               -0.0000
