.. _bar2ge:
.. index:: 
   single: bar2ge
   single: geometric nonlinear
   single: bar element
   single: 2D bar
   single: nonlinear analysis
   single: large deformation
   pair: finite element; nonlinear
   pair: geometric; nonlinearity
   pair: bar; nonlinear
   pair: 2D; nonlinear
   pair: large; deformation

bar2ge
^^^^^^

:Purpose:
    Compute element stiffness matrix for a two dimensional bar element with geometric nonlinearity.

    .. only:: html
        
        .. figure:: images/bar2g.svg
            :align: center
            :width: 400px

    .. only:: latex

        .. figure:: images/bar2g.svg
            :align: center
            :width: 70%

:Syntax:

    .. only:: matlab

        .. code:: matlab
            
            Ke = bar2ge(ex, ey, ep, Qx)

    .. only:: python

        .. code-block:: python

            Ke = cfc.bar2ge(ex, ey, ep, Qx)
    
:Description:
    :code:`bar2ge` provides the global element stiffness matrix :math:`{\mathbf{K}}^e` for a two dimensional bar element with geometric nonlinearity.

    The input variables

    :code:`ex`:math:`= [x_1 \;\; x_2]`
    :math:`\qquad` 
    :code:`ey`:math:`= [y_1 \;\; y_2]`
    :math:`\qquad` 
    :code:`ep`:math:`=  [E \; A]`

    supply the element nodal coordinates
    :math:`x_1`, :math:`y_1`, :math:`x_2`, and :math:`y_2`, the modulus of elasticity :math:`E`,
    and the cross section area :math:`A`.

    The input variable

    :code:`Qx`:math:`= [Q_{\bar{x}}]`

    contains the value of the axial force, which is positive in tension.

:Theory:
    The global element stiffness matrix :math:`\mathbf{K}^e`, stored in :code:`Ke`,
    is computed according to

    .. math::

        \mathbf{K}^e = \mathbf{G}^T\,\bar{\mathbf{K}}^e\,\mathbf{G}

    where :math:`\bar{\mathbf{K}}^e` is given by

    .. math::

        \bar{\mathbf{K}}^e = \bar{\mathbf{K}}^e_0 + \bar{\mathbf{K}}^e_{\sigma}

    with

    .. math::

        \bar{\mathbf{K}}^e_0 = \frac{D_{EA}}{L}
        \begin{bmatrix}
        1 & 0 & -1 & 0 \\
        0 & 0 & 0 & 0 \\
        -1 & 0 & 1 & 0 \\
        0 & 0 & 0 & 0
        \end{bmatrix}
    
    .. math::
        \bar{\mathbf{K}}^e_{\sigma} = \frac{Q_{\bar{x}}}{L}
        \begin{bmatrix}
        0 & 0 & 0 & 0 \\
        0 & 1 & 0 & -1 \\
        0 & 0 & 0 & 0 \\
        0 & -1 & 0 & 1
        \end{bmatrix}

    .. math::

        \mathbf{G} =
        \begin{bmatrix}
        n_{x\bar{x}} & n_{y\bar{x}} & 0 & 0 \\
        n_{x\bar{y}} & n_{y\bar{y}} & 0 & 0 \\
        0 & 0 & n_{x\bar{x}} & n_{y\bar{x}} \\
        0 & 0 & n_{x\bar{y}} & n_{y\bar{y}}
        \end{bmatrix}

    where the axial stiffness :math:`D_{EA}` and the length :math:`L` are given by

    .. math::

        D_{EA} = EA \qquad L = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}

    and the transformation matrix :math:`\mathbf{G}` contains the direction cosines

    .. math::

        n_{x\bar{x}} = n_{y\bar{y}} = \frac{x_2 - x_1}{L} \qquad
        n_{y\bar{x}} = -n_{x\bar{y}} = \frac{y_2 - y_1}{L}