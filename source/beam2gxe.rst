.. _beam2gxe:
.. index:: 
   single: beam2gxe
   single: geometric nonlinear beam
   single: exact solution
   single: 2D beam
   single: nonlinear analysis
   single: large deformation
   pair: finite element; nonlinear
   pair: geometric; nonlinearity
   pair: beam; nonlinear
   pair: exact; solution
   pair: 2D; nonlinear
   pair: large; deformation

beam2gxe
^^^^^^^^

:Purpose:

    Compute element stiffness matrix for a two dimensional beam element with geometric nonlinearity considering exact solution.

    .. only:: html
 
         .. figure:: images/beam2g.svg
             :align: center
             :width: 400px
 
    .. only:: latex

        .. figure:: images/beam2g.svg
            :align: center
            :width: 70%

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            Ke = beam2gxe(ex, ey, ep, Qx)
            [Ke, fe] = beam2gxe(ex, ey, ep, Qx, eq)

    .. only:: python

        .. code-block:: python

            Ke = cfc.beam2gxe(ex, ey, ep, Qx)
            Ke, fe = cfc.beam2gxe(ex, ey, ep, Qx, eq)

:Description:

    :code:`beam2gxe` provides the global element stiffness matrix :math:`{\mathbf{K}}^e` for a two dimensional beam element with geometric nonlinearity considering exact solution.

    The input variables:

    :code:`ex`:math:`= [x_1 \;\; x_2]`
    :math:`\qquad` 
    :code:`ey`:math:`= [y_1 \;\; y_2]`
    :math:`\qquad` 
    :code:`ep`:math:`=  [E \; A\; I]`

    supply the element nodal coordinates :math:`x_1`, :math:`y_1`, :math:`x_2`, and :math:`y_2`, the modulus of elasticity :math:`E`, the cross section area :math:`A`, and the moment of inertia :math:`I`.

    The input variable

    :code:`Qx`:math:`= [Q_{\bar{x}}]`

    contains the value of the predefined axial force :math:`Q_{\bar{x}}`, which is positive in tension.

    The element load vector :code:`fe` can also be computed if a uniformly distributed transverse load is applied to the element. The optional input variable
        
    :code:`eq`:math:`= [q_{\bar{y}}]`

    then contains the distributed transverse load per unit length, :math:`q_{\bar{y}}`. Note that :code:`eq` is a scalar and not a vector as in :code:`beam2e`.

:Theory:

    The element stiffness matrix :math:`\mathbf{K}^e`, stored in the variable :code:`Ke`, is computed according to

    .. math::

        \mathbf{K}^e = \mathbf{G}^T \bar{\mathbf{K}}^e \mathbf{G}

    where :math:`\mathbf{G}` is described in :code:`beam2e`
    and :math:`\bar{\mathbf{K}}^e` is given by

    .. math::

        \bar{\mathbf{K}}^e = \begin{bmatrix}
        \frac{D_{EA}}{L} & 0 & 0 & -\frac{D_{EA}}{L} & 0 & 0 \\
        0 & \frac{12 D_{EI}}{L^3} \phi_5 & \frac{6 D_{EI}}{L^2} \phi_2 & 0 & -\frac{12 D_{EI}}{L^3} \phi_5 & \frac{6 D_{EI}}{L^2} \phi_2 \\
        0 & \frac{6 D_{EI}}{L^2} \phi_2 & \frac{4 D_{EI}}{L} \phi_3 & 0 & -\frac{6 D_{EI}}{L^2} \phi_2 & \frac{2 D_{EI}}{L} \phi_4 \\
        -\frac{D_{EA}}{L} & 0 & 0 & \frac{D_{EA}}{L} & 0 & 0 \\
        0 & -\frac{12 D_{EI}}{L^3} \phi_5 & -\frac{6 D_{EI}}{L^2} \phi_2 & 0 & \frac{12 D_{EI}}{L^3} \phi_5 & -\frac{6 D_{EI}}{L^2} \phi_2 \\
        0 & \frac{6 D_{EI}}{L^2} \phi_2 & \frac{2 D_{EI}}{L} \phi_4 & 0 & -\frac{6 D_{EI}}{L^2} \phi_2 & \frac{4 D_{EI}}{L} \phi_3
        \end{bmatrix}

    where the axial stiffness :math:`D_{EA}`, the bending stiffness :math:`D_{EI}` and the length :math:`L` are given by

    .. math::

        D_{EA} = EA \qquad D_{EI} = EI \qquad L = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}

    For axial compression (:math:`Q_{\bar{x}} < 0`):

    .. math::

        \phi_2 = \frac{1}{12} \frac{k^2 L^2}{1 - \phi_1} \qquad
        \phi_3 = \frac{1}{4} \phi_1 + \frac{3}{4} \phi_2

    .. math::

        \phi_4 = -\frac{1}{2} \phi_1 + \frac{3}{2} \phi_2 \qquad
        \phi_5 = \phi_1 \phi_2

    with

    .. math::

        k = \sqrt{\frac{-Q_{\bar{x}}}{D_{EI}}} \qquad \phi_1 = \frac{kL}{2} \cot \frac{kL}{2}

    For axial tension (:math:`Q_{\bar{x}} > 0`):

    .. math::

        \phi_2 = -\frac{1}{12} \frac{k^2 L^2}{1 - \phi_1} \qquad
        \phi_3 = \frac{1}{4} \phi_1 + \frac{3}{4} \phi_2

    .. math::

        \phi_4 = -\frac{1}{2} \phi_1 + \frac{3}{2} \phi_2 \qquad
        \phi_5 = \phi_1 \phi_2

    with

    .. math::

        k = \sqrt{\frac{Q_{\bar{x}}}{D_{EI}}} \qquad \phi_1 = \frac{kL}{2} \coth \frac{kL}{2}

    The element loads :math:`\mathbf{f}^e_l`, stored in the variable :code:`fe`, are computed according to

    .. math::

        \mathbf{f}^e_l = \mathbf{G}^T \bar{\mathbf{f}}^e_l

    where

    .. math::

        \bar{\mathbf{f}}^e_l = q_{\bar{y}} L \begin{bmatrix} 0 \\ \frac{1}{2} \\ \frac{L}{12} \psi \\ 0 \\ \frac{1}{2} \\ -\frac{L}{12} \psi \end{bmatrix}

    For an axial compressive force (:math:`Q_{\bar{x}} < 0`):

    .. math::

        \psi = 6 \left( \frac{2}{(kL)^2} - \frac{1 + \cos kL}{kL \sin kL} \right)

    and for an axial tensile force (:math:`Q_{\bar{x}} > 0`):

    .. math::

        \psi = -6 \left( \frac{2}{(kL)^2} - \frac{1 + \cosh kL}{kL \sinh kL} \right)
