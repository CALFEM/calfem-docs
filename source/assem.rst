.. _assem:
.. index::
   single: assem
   single: assembly
   single: element matrices
   single: stiffness matrix
   pair: finite element; assembly
   pair: global; stiffness matrix

assem
^^^^^

:Purpose:

    Assemble element matrices.

    .. only:: html

        .. figure:: images/assem.svg
            :align: center
            :width: 400px

    .. only:: latex

        .. figure:: images/assem.svg
            :align: center
            :width: 70%

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            K = assem(edof, K, Ke)
            [K, f] = assem(edof, K, Ke, f, fe)

    .. only:: python

        .. code-block:: python

            K = cfc.assem(edof, K, Ke)
            K, f = cfc.assem(edof, K, Ke, f, fe)

:Description:

    :code:`assem` adds the element stiffness matrix
    :math:`\mathbf{K}^e`, stored in :code:`Ke`, to the structure stiffness matrix :math:`\mathbf{K}`, stored in :code:`K`, according to the topology matrix :code:`edof`.

    The element topology matrix :code:`edof` is defined as

    .. only:: matlab

        :code:`edof`:math:`= [el \quad  \underbrace{dof_1\quad dof_2\quad\ldots \quad dof_{ned}}_{\text{global dof.}} ]`

    .. only:: python

        :code:`edof`:math:`= [\underbrace{dof_1\quad dof_2\quad\ldots \quad dof_{ned}}_{\text{global dof.}} ]`

    where the first column contains the element number, and columns 2 to :math:`(ned+1)` contain the corresponding global degrees of freedom (:math:`ned` = number of element degrees of freedom).

    In the case where the matrix :math:`\mathbf{K}^e` is identical for several elements, assembling of these can be carried out simultaneously. Each row in :code:`edof` then represents one element, i.e. :math:`nel` is the total number of considered elements.

    .. only:: matlab

        :code:`Edof`:math:`= \left. \left[
        \begin{array}{c}
        el_1 \\
        el_2 \\
        \vdots \\
        el_{nel}
        \end{array}
        \quad
        \begin{array}{cccccc}
        dof_1 & dof_2 & \cdots & \cdots & \cdots & dof_{ned} \\
        dof_1 & dof_2 & \cdots & \cdots & \cdots & dof_{ned} \\
        \vdots & \vdots &  &  &  & \vdots \\
        dof_1 & dof_2 & \cdots & \cdots & \cdots & dof_{ned}
        \end{array}
        \right] \right\} \text{one row for each element}`

    .. only:: python

        :code:`Edof`:math:`= \left. \left[
        \begin{array}{c}
        \end{array}
        \quad
        \begin{array}{cccccc}
        dof_1 & dof_2 & \cdots & \cdots & \cdots & dof_{ned} \\
        dof_1 & dof_2 & \cdots & \cdots & \cdots & dof_{ned} \\
        \vdots & \vdots &  &  &  & \vdots \\
        dof_1 & dof_2 & \cdots & \cdots & \cdots & dof_{ned}
        \end{array}
        \right] \right\} \text{one row for each element}`

    If :math:`\mathbf{fe}` and :math:`\mathbf{f}` are given in the function, the element load vector :math:`\mathbf{f}^e` is also added to the global load vector :math:`\mathbf{f}`.

:Example:

    Two springs with the stiffnesses 1500 and 1000 are connected in series between the degrees of freedom 1, 2 and 3. Each element stiffness matrix is added to the global stiffness matrix at the degrees of freedom given by its row in the topology matrix.

    .. only:: python

        .. code-block:: python

            import numpy as np
            import calfem.core as cfc

            edof = np.array([
                [1, 2],
                [2, 3]
            ])

            K = np.zeros((3, 3))
            Ke1 = cfc.spring1e(1500.0)
            Ke2 = cfc.spring1e(1000.0)

            K = cfc.assem(edof[0, :], K, Ke1)
            K = cfc.assem(edof[1, :], K, Ke2)
            print(K)

        Output:

        .. code-block:: none

            [[ 1500. -1500.     0.]
             [-1500.  2500. -1000.]
             [    0. -1000.  1000.]]

    .. only:: matlab

        .. code-block:: matlab

            Edof = [1 1 2;
                    2 2 3];

            K = zeros(3);
            Ke1 = spring1e(1500);
            Ke2 = spring1e(1000);

            K = assem(Edof(1,:), K, Ke1);
            K = assem(Edof(2,:), K, Ke2)

        Output:

        .. code-block:: none

            K =
                    1500       -1500           0
                   -1500        2500       -1000
                       0       -1000        1000
