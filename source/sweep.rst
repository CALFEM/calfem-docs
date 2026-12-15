.. _sweep:
.. index::
   single: sweep
   single: frequency response
   single: complex frequency response
   single: dynamic analysis
   pair: dynamics; frequency domain
   pair: frequency; response function

sweep
^^^^^

.. include:: _snippets/matlab_only.rst

:Purpose:

    Compute complex frequency response functions.

:Syntax:

    .. code-block:: matlab

        Y = sweep(K, C, M, p, w)
        Y = sweep(K, C, M, p, w, b)

:Description:

    ``sweep`` computes the complex frequency response function for a system of the form:

    .. math::

        [\mathbf{K} + i\omega{\mathbf{C}} - \omega^2 \mathbf{M} ]\mathbf{y}(\omega) = \mathbf{p}

    Here, ``K``, ``C``, and ``M`` represent the *m*-by-*m* stiffness, damping, and mass matrices, respectively. The vector ``p`` defines the amplitude of the force. The frequency response function is computed for the values of :math:`\omega` given by the vector ``w``.

    The complex frequency response function is stored in the matrix ``Y`` with dimension *m*-by-*n*, where *n* is equal to the number of circular frequencies defined in ``w``.

    If the optional vector ``b`` with prescribed degrees of freedom is given, the corresponding rows and columns are eliminated before the system is solved, and the corresponding rows of ``Y`` are zero.

:Example:

    The steady-state response can be computed by:

    .. code-block:: matlab

        X = real(Y * exp(i * w * t));

    and the amplitude by:

    .. code-block:: matlab

        Z = abs(Y)
