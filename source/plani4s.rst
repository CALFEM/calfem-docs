.. _plani4s:
.. index::
   single: plani4s
   single: plane stress
   single: plane strain
   single: 4 node stress
   single: isoparametric stress
   pair: finite element; stress
   pair: plane; stress
   pair: post-processing; stress
   pair: 2D; stress
   pair: isoparametric; stress
   pair: quadrilateral; stress

plani4s
^^^^^^^

:Purpose:

    Compute stresses and strains in a 4 node isoparametric element in plane strain or plane stress.

    .. only:: html

        .. figure:: images/plani4s.svg
            :align: center
            :width: 400px

    .. only:: latex

        .. figure:: images/plani4s.svg
            :align: center
            :width: 70%

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            [es, et, eci] = plani4s(ex, ey, ep, D, ed)

    .. only:: python

        .. code-block:: python

            es, et = cfc.plani4s(ex, ey, ep, D, ed)

    .. only:: python

        The Python version returns :code:`es` and :code:`et` only, not the integration point coordinates :code:`eci`.

:Description:

    ``plani4s`` computes stresses ``es`` and the strains ``et`` in a 4 node isoparametric element in plane strain or plane stress.

    The input variables :math:`\mathbf{ex}`, :math:`\mathbf{ey}`, :math:`\mathbf{ep}` and the matrix :math:`\mathbf{D}` are defined in ``plani4e``.
    The vector :math:`\mathbf{ed}` contains the nodal displacements :math:`\mathbf{a}^e` of the element and is obtained by the function ``extract_ed`` as

    .. math::

        \mathbf{ed} = (\mathbf{a}^e)^T = [\,u_1\;\; u_2\;\; \dots \;\; u_8\,]

    The output variables

    .. math::

        \mathrm{es} = \boldsymbol{\sigma}^T =
        \begin{bmatrix}
        \sigma^1_{xx} & \sigma^1_{yy} & [\sigma^1_{zz}] & \sigma^1_{xy} & [\sigma^1_{xz}] & [\sigma^1_{yz}] \\
        \sigma^2_{xx} & \sigma^2_{yy} & [\sigma^2_{zz}] & \sigma^2_{xy} & [\sigma^2_{xz}] & [\sigma^2_{yz}] \\
        \vdots & \vdots & \vdots & \vdots & \vdots & \vdots \\
        \sigma^{n^2}_{xx} & \sigma^{n^2}_{yy} & [\sigma^{n^2}_{zz}] & \sigma^{n^2}_{xy} & [\sigma^{n^2}_{xz}] & [\sigma^{n^2}_{yz}]
        \end{bmatrix}

    .. math::

        \mathrm{et} = \boldsymbol{\varepsilon}^T =
        \begin{bmatrix}
        \varepsilon^1_{xx} & \varepsilon^1_{yy} & [\varepsilon^1_{zz}] & \gamma^1_{xy} & [\gamma^1_{xz}] & [\gamma^1_{yz}] \\
        \varepsilon^2_{xx} & \varepsilon^2_{yy} & [\varepsilon^2_{zz}] & \gamma^2_{xy} & [\gamma^2_{xz}] & [\gamma^2_{yz}] \\
        \vdots & \vdots & \vdots & \vdots & \vdots & \vdots \\
        \varepsilon^{n^2}_{xx} & \varepsilon^{n^2}_{yy} & [\varepsilon^{n^2}_{zz}] & \gamma^{n^2}_{xy} & [\gamma^{n^2}_{xz}] & [\gamma^{n^2}_{yz}]
        \end{bmatrix}

    .. math::

        \mathbf{eci} =
        \begin{bmatrix}
        x_1 & y_1 \\
        x_2 & y_2 \\
        \vdots & \vdots \\
        x_{n^2} & y_{n^2}
        \end{bmatrix}

    contain the stress and strain components, and the coordinates of the integration points.
    The index :math:`n` denotes the number of integration points used within the element, cf. ``plani4e``.
    The number of columns in ``es`` and ``et`` follows the size of ``D``.
    Note that for plane stress :math:`\varepsilon_{zz} \neq 0`, and for plane strain :math:`\sigma_{zz} \neq 0`.

:Theory:

    The strains and stresses are computed according to

    .. math::

        \boldsymbol{\varepsilon} = \mathbf{B}^e\,\mathbf{a}^e

    .. math::

        \boldsymbol{\sigma} = \mathbf{D}\;\boldsymbol{\varepsilon}

    where the matrices :math:`\mathbf{D}`, :math:`\mathbf{B}^e`, and :math:`\mathbf{a}^e` are described in ``plani4e``, and where the integration points are chosen as evaluation points.
