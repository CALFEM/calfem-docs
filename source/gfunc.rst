.. _gfunc:
.. index::
   single: gfunc
   single: time function
   single: linear interpolation
   single: dynamic analysis
   pair: load; time history
   pair: dynamics; time function

gfunc
^^^^^

:Purpose:

    Form vector with function values at equally spaced points by linear interpolation.

    .. only:: html

        .. figure:: images/f32.svg
            :align: center
            :width: 400px

    .. only:: latex

        .. figure:: images/f32.svg
            :align: center
            :width: 70%

        Piecewise linear time dependent function

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            [t, g] = gfunc(G, dt)

    .. only:: python

        .. code-block:: python

            t, g = cfc.gfunc(G, dt)

:Description:

    ``gfunc`` uses linear interpolation to compute values at equally spaced points for a discrete function :math:`g` given by

    .. math::

        G = \left[
        \begin{array}{cc}
        t_1 & g(t_1)\\
        t_2 & g(t_2)\\
        \vdots \\
        t_N & g(t_N)
        \end{array}
        \right],

    as shown in the figure above.

    Function values are computed in the range :math:`t_1 \leq t \leq t_N`, at equal increments, ``dt`` being defined by the variable ``dt``. The number of linear segments (steps) is :math:`(t_N-t_1)/dt`. The corresponding vector ``t`` is also computed. The result can be plotted by using the command ``plot(t, g)``.

:Example:

    A trapezoidal load pulse is defined by four points and interpolated at the time increment 0.25.

    .. only:: python

        .. code-block:: python

            import numpy as np
            import calfem.core as cfc

            G = np.array([
                [0.0, 0.0],
                [0.5, 1.0],
                [1.0, 1.0],
                [1.5, 0.0]
            ])

            t, g = cfc.gfunc(G, 0.25)
            print(t)
            print(g)

        .. code-block:: none
            :caption: Output

            [0.   0.25 0.5  0.75 1.   1.25 1.5 ]
            [0.  0.5 1.  1.  1.  0.5 0. ]

    .. only:: matlab

        .. code-block:: matlab

            G = [0.0 0.0;
                 0.5 1.0;
                 1.0 1.0;
                 1.5 0.0];

            [t, g] = gfunc(G, 0.25)

        .. code-block:: none
            :caption: Output

            t =
                     0    0.2500    0.5000    0.7500    1.0000    1.2500    1.5000
            g =
                     0    0.5000    1.0000    1.0000    1.0000    0.5000         0
