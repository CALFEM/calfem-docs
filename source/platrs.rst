.. _platrs:
.. index::
   single: platrs
   single: plate element
   single: rectangular plate
   single: section forces
   pair: finite element; plate
   pair: plate; moments
   pair: post-processing; section forces
   pair: rectangular; element

platrs
^^^^^^

.. include:: _snippets/matlab_only.rst

:Purpose:

    Compute section forces in a rectangular plate element.

    .. only:: html

        .. figure:: images/platrs.svg
            :align: center
            :width: 400px

    .. only:: latex

        .. figure:: images/platrs.svg
            :align: center
            :width: 70%

:Syntax:

    .. code-block:: matlab

        [es,et]=platrs(ex,ey,ep,D,ed)

:Description:

    :code:`platrs` computes the section forces :code:`es` and the curvatures :code:`et` in a rectangular plate element.
    The section forces and the curvatures are computed at the center of the element.

    The input variables :math:`\mathbf{ex}`, :math:`\mathbf{ey}`, :math:`\mathbf{ep}` and :math:`\mathbf{D}` are defined in :code:`platre`. Only the components :math:`D_{11}`, :math:`D_{12}`, :math:`D_{22}` and :math:`D_{33}` of :math:`\mathbf{D}` are used, so :math:`D_{13}` and :math:`D_{23}` must be zero (an isotropic or orthotropic material with its principal directions along :math:`x` and :math:`y`).
    The vector :math:`\mathbf{ed}` contains the nodal displacements :math:`\mathbf{a}^e` of the element and is obtained by the function :code:`extract_ed` as

    .. math::

        \mathbf{ed} = (\mathbf{a}^e)^T = [\,u_1\;\; u_2\;\; \ldots \;\; u_{12}\;]

    The output variables

    .. math::

        \mathrm{es} = \left[\,\mathbf{M}^T\; \mathbf{V}^T\,\right] = \left[\, M_{xx}\; M_{yy}\; M_{xy}\; V_{xz}\; V_{yz}\; \right]

    .. math::

        \mathrm{et} = -\boldsymbol{\kappa}^T = \left[\, -\kappa_{xx}\; -\kappa_{yy}\; -\kappa_{xy}\; \right]

    contain the section forces and curvatures in global directions. Note the sign of :code:`et`: it contains :math:`-\boldsymbol{\kappa}`, with :math:`\boldsymbol{\kappa}` as defined below, i.e. :code:`et` :math:`= -(\tilde{\mathbf{D}}^{-1}\mathbf{M})^T`.

:Theory:

    The curvatures and the section forces are computed according to

    .. math::

        \boldsymbol{\kappa} = \left[
        \begin{array}{c}
        \kappa_{xx} \\
        \kappa_{yy} \\
        \kappa_{xy}
        \end{array}
        \right] =
        \bar{\mathbf{B}}\,\mathbf{C}^{-1}\,\mathbf{a}^e

    .. math::

        \mathbf{M} =
        \left[
        \begin{array}{c}
        M_{xx} \\
        M_{yy} \\
        M_{xy}
        \end{array}
        \right] =
        \tilde{\mathbf{D}}\,\boldsymbol{\kappa}

    .. math::

        \mathbf{V} =
        \left[
        \begin{array}{c}
        V_{xz} \\
        V_{yz}
        \end{array}
        \right] =
        -\left[
        \begin{array}{c}
        \dfrac{\partial M_{xx}}{\partial x} \\[1ex]
        \dfrac{\partial M_{yy}}{\partial y}
        \end{array}
        \right]

    where the matrices :math:`\tilde{\mathbf{D}}`, :math:`\bar{\mathbf{B}}`, :math:`\mathbf{C}` and :math:`\mathbf{a}^e` are described in :code:`platre`. All quantities are evaluated at the centre of the element. Note that the shear forces contain only the derivatives of :math:`M_{xx}` and :math:`M_{yy}`: the twisting moment :math:`M_{xy}` does not contribute to :math:`\mathbf{V}`.
