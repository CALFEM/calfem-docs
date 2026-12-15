.. _beam2gxs:
.. index::
   single: beam2gxs
   single: geometric nonlinear stress
   single: exact solution stress
   single: beam stress
   single: 2D beam stress
   single: nonlinear stress
   single: section forces
   pair: finite element; stress
   pair: geometric; nonlinear
   pair: beam; stress
   pair: exact; solution
   pair: 2D; stress
   pair: nonlinear; stress
   pair: section; forces

beam2gxs
^^^^^^^^

:Purpose:

    Compute section forces in a two-dimensional beam element with geometric nonlinearity considering exact solution.

    .. only:: html

        .. figure:: images/beam2s.svg
            :align: center
            :width: 400px
            :alt: Two-dimensional geometric nonlinear exact beam element

    .. only:: latex

        .. figure:: images/beam2s.svg
            :align: center
            :width: 70%
            :alt: Two-dimensional geometric nonlinear exact beam element

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            [es,Qx] = beam2gxs(ex, ey, ep, ed, Qx)
            [es,Qx] = beam2gxs(ex, ey, ep, ed, Qx, eq)
            [es,Qx,edi] = beam2gxs(ex, ey, ep, ed, Qx, eq, n)
            [es,Qx,edi,eci] = beam2gxs(ex, ey, ep, ed, Qx, eq, n)

    .. only:: python

        .. code-block:: python

            es, QX = cfc.beam2gxs(ex, ey, ep, ed, QX)
            es, QX = cfc.beam2gxs(ex, ey, ep, ed, QX, eq)
            es, QX, edi, eci = cfc.beam2gxs(ex, ey, ep, ed, QX, eq, nep)

:Description:

    :code:`beam2gxs` computes the section forces, axial force and displacements in local directions along the beam element :code:`beam2gxe`.

    The input variables :code:`ex`, :code:`ey`, :code:`ep`, |arg-Qx| and :code:`eq`, are described in :code:`beam2gxe`. The element displacements, stored in :code:`ed`, are obtained by the function :code:`extract_ed`. If a distributed transversal load is applied to the element, the variable :code:`eq` must be included. The number of evaluation points for section forces and displacements are determined by |arg-n|. If |arg-n| is omitted, only the ends of the beam are evaluated.

    The output variable |arg-Qx| contains :math:`Q_{\bar{x}}` and the output variables

    :code:`es`:math:`= \begin{bmatrix}
    N(0) & V(0) & M(0) \\
    N(\bar{x}_2) & V(\bar{x}_2) & M(\bar{x}_2) \\
    \vdots & \vdots & \vdots \\
    N(\bar{x}_{n-1}) & V(\bar{x}_{n-1}) & M(\bar{x}_{n-1}) \\
    N(L) & V(L) & M(L)
    \end{bmatrix}`
    :math:`\quad`
    :code:`edi`:math:`= \begin{bmatrix}
    u(0) & v(0) \\
    u(\bar{x}_2) & v(\bar{x}_2) \\
    \vdots & \vdots \\
    u(\bar{x}_{n-1}) & v(\bar{x}_{n-1}) \\
    u(L) & v(L)
    \end{bmatrix}`
    :math:`\quad`
    :code:`eci`:math:`= \begin{bmatrix}
    0 \\
    \bar{x}_2 \\
    \vdots \\
    \bar{x}_{n-1} \\
    L
    \end{bmatrix}`

    contain the section forces, the displacements, and the evaluation points on the local :math:`\bar{x}`-axis. :math:`L` is the length of the beam element.

:Theory:

    The nodal displacements in local coordinates are given by

    .. math::

        \bar{\mathbf{a}}^e =
        \begin{bmatrix}
        \bar{u}_1 \\ \bar{u}_2 \\ \bar{u}_3 \\ \bar{u}_4 \\ \bar{u}_5 \\ \bar{u}_6
        \end{bmatrix}
        = \mathbf{G} \mathbf{a}^e

    where :math:`\mathbf{G}` is described in :code:`beam2ge` and the transpose of :math:`\mathbf{a}^e` is stored in :code:`ed`. The displacements associated with bar action and beam action are determined as

    .. math::

        \bar{\mathbf{a}}^e_{\text{bar}} =
        \begin{bmatrix}
        \bar{u}_1 \\
        \bar{u}_4
        \end{bmatrix}
        \qquad
        \bar{\mathbf{a}}^e_{\text{beam}} =
        \begin{bmatrix}
        \bar{u}_2 \\ \bar{u}_3 \\ \bar{u}_5 \\ \bar{u}_6
        \end{bmatrix}

    The displacement :math:`u(\bar{x})` is computed from

    .. math::

        u(\bar{x}) = \mathbf{N}_{\text{bar}} \bar{\mathbf{a}}^e_{\text{bar}}

    where

    .. math::

        \mathbf{N}_{\text{bar}} =
        \begin{bmatrix}
        1 & \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{bar}} =
        \begin{bmatrix}
        1-\frac{\bar{x}}{L} & \frac{\bar{x}}{L}
        \end{bmatrix}

    where :math:`L` is defined in :code:`beam2gxe` and

    .. math::

        \mathbf{C}^{-1}_{\text{bar}} =
        \begin{bmatrix}
        1 & 0 \\
        -\frac{1}{L} & \frac{1}{L}
        \end{bmatrix}

    The displacement :math:`v(\bar{x})`, the rotation :math:`\theta(\bar{x})`, the bending moment :math:`M(\bar{x})` and the shear force :math:`V(\bar{x})` are computed from

    .. math::

        v(\bar{x}) = \mathbf{N}_{\text{beam}} \bar{\mathbf{a}}^e_{\text{beam}} + v_p(\bar{x})

    .. math::

        \theta(\bar{x}) = \frac{d\mathbf{N}_{\text{beam}}}{dx} \bar{\mathbf{a}}^e_{\text{beam}} + \theta_p(\bar{x})

    .. math::

        M(\bar{x}) = D_{EI} \mathbf{B}_{\text{beam}} \bar{\mathbf{a}}^e_{\text{beam}} + M_p(\bar{x})

    .. math::

        V(\bar{x}) = -D_{EI} \frac{d\mathbf{B}_{\text{beam}}}{d\bar{x}} \bar{\mathbf{a}}^e_{\text{beam}} + V_p(\bar{x})

    For an axial compressive force (:math:`Q_{\bar{x}} < 0`) we have

    .. math::

        \mathbf{N}_{\text{beam}} =
        \begin{bmatrix}
        1 & \bar{x} & \cos k \bar{x} & \sin k \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{beam}}

    .. math::

        \frac{d\mathbf{N}_{\text{beam}}}{dx} =
        \begin{bmatrix}
        0 & 1 & -k \sin k \bar{x} & k \cos k \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{beam}}

    .. math::

        \mathbf{B}_{\text{beam}} =
        \begin{bmatrix}
        0 & 0 & -k^2 \cos k \bar{x} & -k^2 \sin k \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{beam}}

    .. math::

        \frac{d\mathbf{B}_{\text{beam}}}{d\bar{x}} =
        \begin{bmatrix}
        0 & 0 & k^3 \sin k \bar{x} & -k^3 \cos k \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{beam}}

    .. math::

        v_p(\bar{x}) =
        \frac{q_{\bar{y}}L^4}{2D_{EI}}
        \left[
            \frac{1 + \cos kL}{(kL)^3 \sin kL}(-1 + \cos k \bar{x})
            +\frac{1}{(kL)^3} \sin k \bar{x}
            + \frac{1}{(kL)^2} \left(\frac{\bar{x}^2}{L^2}-\frac{\bar{x}}{L}\right)
        \right]

    .. math::

        \theta_p(\bar{x}) =
        \frac{q_{\bar{y}}L^3}{2D_{EI}}
        \left[
            -\frac{1 + \cos kL}{(kL)^2 \sin kL} \sin k \bar{x}
            +\frac{1}{(kL)^2} \cos k \bar{x}
            + \frac{1}{(kL)^2} \left(\frac{2\bar{x}}{L}-1\right)
        \right]

    .. math::

        M_p(\bar{x}) =
        \frac{q_{\bar{y}}L^2}{2}
        \left[
            -\frac{1 + \cos kL}{(kL) \sin kL} \cos k \bar{x}
            -\frac{1}{(kL)} \sin k \bar{x}
            + \frac{2}{(kL)^2}
        \right]

    .. math::

        V_p(\bar{x}) =
        -\frac{q_{\bar{y}}L}{2}
        \left[
            \frac{1 + \cos kL}{\sin kL} \sin k \bar{x}
            - \cos k \bar{x}
        \right]

    in which :math:`D_{EI}`, :math:`L`, :math:`k`, and :math:`q_{\bar{y}}` are defined in :code:`beam2gxe` and

    .. math::

        \mathbf{C}^{-1}_{\text{beam}} =
        \frac{1}{k\,(kL \sin kL - 2(1-\cos kL))}
        \begin{bmatrix}
        k (kL \sin kL+\cos kL-1) & -kL \cos kL+\sin kL & -k (1-\cos kL) & -\sin kL+kL \\
        - k^2  \sin kL & -k (1-\cos kL) &  k^2  \sin kL & -k (1-\cos kL) \\
        -k(1-\cos kL) & kL \cos kL-\sin kL & k (1-\cos kL) & \sin kL-kL \\
        k\sin kL & kL \sin kL+\cos kL-1 & -k \sin kL & 1-\cos kL
        \end{bmatrix}

    For an axial tensile force (:math:`Q_{\bar{x}} > 0`) we have

    .. math::

        \mathbf{N}_{\text{beam}} =
        \begin{bmatrix}
        1 & \bar{x} & \cosh k \bar{x} & \sinh k \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{beam}}

    .. math::

        \frac{d\mathbf{N}_{\text{beam}}}{dx} =
        \begin{bmatrix}
        0 & 1 & k \sinh k \bar{x} & k \cosh k \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{beam}}

    .. math::

        \mathbf{B}_{\text{beam}} =
        \begin{bmatrix}
        0 & 0 & k^2 \cosh k \bar{x} & k^2 \sinh k \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{beam}}

    .. math::

        \frac{d\mathbf{B}_{\text{beam}}}{d\bar{x}} =
        \begin{bmatrix}
        0 & 0 & k^3 \sinh k \bar{x} & k^3 \cosh k \bar{x}
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{beam}}

    .. math::

        v_p(\bar{x}) =
        \frac{q_{\bar{y}}L^4}{2D_{EI}}
        \left[
            \frac{1 + \cosh kL}{(kL)^3 \sinh kL}(-1 + \cosh k \bar{x})
            -\frac{1}{(kL)^3} \sinh k \bar{x}
            - \frac{1}{(kL)^2} \left(\frac{\bar{x}^2}{L^2}-\frac{\bar{x}}{L}\right)
        \right]

    .. math::

        \theta_p(\bar{x}) =
        \frac{q_{\bar{y}}L^3}{2D_{EI}}
        \left[
            \frac{1 + \cosh kL}{(kL)^2 \sinh kL} \sinh k \bar{x}
            -\frac{1}{(kL)^2} \cosh k \bar{x}
            - \frac{1}{(kL)^2} \left(\frac{2\bar{x}}{L}-1\right)
        \right]

    .. math::

        M_p(\bar{x}) =
        \frac{q_{\bar{y}}L^2}{2}
        \left[
            \frac{1 + \cosh kL}{(kL) \sinh kL} \cosh k \bar{x}
            -\frac{1}{(kL)} \sinh k \bar{x}
            - \frac{2}{(kL)^2}
        \right]

    .. math::

        V_p(\bar{x}) =
        -\frac{q_{\bar{y}}L}{2}
        \left[
            \frac{1 + \cosh kL}{\sinh kL} \sinh k \bar{x}
            - \cosh k \bar{x}
        \right]

    with

    .. math::

        \mathbf{C}^{-1}_{\text{beam}} =
        \frac{1}{k\,(2(\cosh kL - 1) - kL \sinh kL)}
        \begin{bmatrix}
        k (-kL \sinh kL+\cosh kL-1) & -kL \cosh kL+\sinh kL & k (\cosh kL-1) & -\sinh kL+kL \\
        k^2 \sinh kL & k (\cosh kL-1) & -k^2 \sinh kL & k (\cosh kL-1) \\
        k (\cosh kL-1) & kL \cosh kL-\sinh kL & -k (\cosh kL-1) & \sinh kL-kL \\
        -k \sinh kL & -kL \sinh kL+\cosh kL-1 & k \sinh kL & 1-\cosh kL
        \end{bmatrix}

    If :math:`Q_{\bar{x}}` is zero, the displacement, the rotation, and the section forces are computed as in :code:`beam2s`.

    An updated value of the axial force is computed as

    .. math::

        Q_{\bar{x}} = D_{EA}
        \begin{bmatrix}
        0 & 1
        \end{bmatrix}
        \mathbf{C}^{-1}_{\text{bar}}
        \bar{\mathbf{a}}^e_{\text{bar}}

    The normal force :math:`N(\bar{x})` is then computed as

    .. math::

        N(\bar{x}) = Q_{\bar{x}} + \theta(\bar{x}) V(\bar{x})
