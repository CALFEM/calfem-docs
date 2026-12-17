.. _dyna2:
.. index::
   single: dyna2
   single: dynamic analysis
   single: differential equations
   single: time integration
   pair: dynamics; uncoupled equations
   pair: modal analysis; time stepping

dyna2
^^^^^

.. include:: _snippets/matlab_only.rst

:Purpose:

    Compute the dynamic solution to a set of uncoupled second-order differential equations.

:Syntax:

    .. code-block:: matlab

       X = dyna2(w2, xi, f, g, dt)

:Description:

    ``dyna2`` computes the solution to the set

    .. math::

       \ddot{x}_i + 2 \xi_i \omega_i \dot{x}_i + \omega^{2}_i x_i = f_i g(t), \qquad i=1,\ldots,m

    of differential equations, where :math:`g(t)` is a piecewise linear time function.

    The vectors ``w2``, ``xi``, and ``f`` contain the squared circular frequencies :math:`\omega_i^2`, the damping ratios :math:`\xi_i`, and the applied forces :math:`f_i`, respectively.

    The vector ``g`` defines the load function in terms of straight line segments between equally spaced points in time. This function may have been formed by the command ``gfunc``.

    The dynamic solution is computed at equal time increments defined by ``dt``. Including the initial zero vector as the first column vector, the result is stored in the :math:`m \times n` matrix ``X``, where :math:`n-1` is the number of time steps.

.. note::

   The accuracy of the solution is *not* a function of the output time increment ``dt``, since the command produces the exact solution for straight line segments in the loading time function.

:Example:

    Two modes with the frequencies 1 and 2 Hz (:math:`\omega^2 = 4\pi^2` and :math:`16\pi^2`) and the damping ratio 0.05 are loaded by a triangular pulse formed by ``gfunc``. ``dyna2`` expects ``g`` as a column vector, so the row vector from ``gfunc`` is transposed.

    .. code-block:: matlab

        w2 = [4*pi^2; 16*pi^2];
        xi = [0.05; 0.05];
        f  = [1; 1];

        G = [0.0 0.0;
             0.5 1.0;
             1.0 0.0;
             2.0 0.0];
        dt = 0.25;
        [t, g] = gfunc(G, dt);

        X = dyna2(w2, xi, f, g', dt)

    .. code-block:: none
        :caption: Output

        X =
                 0    0.0044    0.0238    0.0347    0.0029   -0.0255   -0.0025    0.0218    0.0023
                 0    0.0030    0.0063    0.0034    0.0000   -0.0000    0.0000   -0.0000    0.0000

:See also:

    :ref:`gfunc`
