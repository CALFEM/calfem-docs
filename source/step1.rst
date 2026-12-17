.. _step1:
.. index::
   single: step1
   single: time integration
   single: first order differential equations
   single: dynamic analysis
   single: time stepping
   pair: dynamics; time integration
   pair: differential equations; first order
   pair: numerical; integration
   pair: time; stepping

step1
^^^^^

:Purpose:

    Compute the dynamic solution to a set of first order differential equations.

:Syntax:

    .. only:: matlab

        .. code-block:: matlab

            [a, da] = step1(K, C, f, a0, bc, ip)
            [a, da] = step1(K, C, f, a0, bc, ip, times)
            [a, da, ahist, dahist] = step1(K, C, f, a0, bc, ip, times, dofs)

    .. only:: python

        .. code-block:: python

            modelhist, dofhist = cfc.step1(K, C, f, a0, bc, ip, times, dofs)

    .. only:: python

        In Python, :code:`times` and :code:`dofs` are required; pass empty lists to store all time steps and no DOF histories. The results are returned in two dictionaries: :code:`modelhist['a']` and :code:`modelhist['da']` correspond to :code:`a` and :code:`da`, and :code:`dofhist['a']` and :code:`dofhist['da']` to :code:`ahist` and :code:`dahist`.

:Description:

    ``step1`` computes at equal time steps the solution to a set of first order differential equations of the form:

    .. math::

        \mathbf{C} \dot{\mathbf{a}} + \mathbf{K}\mathbf{a} = \mathbf{f}(x, t), \\
        \mathbf{a}(0) = \mathbf{a}_0

    The command solves transient field problems. In the case of heat conduction, ``K`` and ``C`` represent the :math:`n \times n` conductivity and capacity matrices, respectively. ``a`` is the temperature and ``da`` (i.e., :math:`\dot{\mathbf{a}}`) is the time derivative of the temperature.

    The matrix ``f`` contains the time-dependent load vectors. If no external loads are active, use ``[]`` for ``f``. The matrix ``f`` is organized as follows:

    .. math::

        f = \begin{bmatrix}
        \text{time history of the load at } dof_1 \\
        \text{time history of the load at } dof_2 \\
        \vdots \\
        \text{time history of the load at } dof_n
        \end{bmatrix}

    The dimension of ``f`` is:

        (number of degrees-of-freedom) × (number of timesteps + 1)

    The initial conditions are given by the vector ``a0`` containing initial values of ``a``.

    The matrix ``bc`` contains the time-dependent prescribed values of the field variable ``a``. If no field variables are prescribed, use ``[]`` for ``bc``. The matrix ``bc`` is organized as follows:

    .. math::

        bc = \begin{bmatrix}
        dof_1 & \text{time history of the field variable} \\
        dof_2 & \text{time history of the field variable} \\
        \vdots & \vdots \\
        dof_{m_2} & \text{time history of the field variable}
        \end{bmatrix}

    The dimension of ``bc`` is:

        (number of DOFs with prescribed field values) × (number of timesteps + 2)

    The time integration procedure is governed by the parameters given in the vector ``ip`` defined as:

    .. math::

        ip = [dt, T, \alpha]

    where ``dt`` specifies the length of the time increment, ``T`` is the total time, and ``alpha`` is the time integration constant. Frequently used values of ``alpha`` are:

    .. list-table::
        :header-rows: 1

        * - alpha
          - Method
        * - 0
          - Forward difference; forward Euler
        * - 0.5
          - Trapezoidal rule; Crank–Nicolson
        * - 1
          - Backward difference; backward Euler

    The computed values of ``a`` and ``da`` are stored in ``a`` and ``da``, respectively. The first column contains the initial values, and the following columns contain the values for each time step. The dimension is:

        (number of degrees-of-freedom) × (number of time steps + 1)

    If the values are to be stored only for specific times, the parameter ``times`` specifies at which times the solution will be stored. The values are stored in ``a`` and ``da``, one column for each requested time according to ``times``. The dimension is then:

        (number of degrees-of-freedom) × (number of requested times)

    If the history is to be stored in ``ahist`` and ``dahist`` for some degrees of freedom, the parameter ``dofs`` specifies for which degrees of freedom the history is to be stored. The computed time histories are stored in ``ahist`` and ``dahist``, respectively, with one row for each requested degree of freedom. The dimension is:

        (number of specified degrees of freedom) × (number of timesteps + 1)

    The time history functions can be generated using the command ``gfunc``. If all the values of the time histories of ``f`` or ``bc`` are kept constant, these values need to be stated only once. In this case, the number of columns in ``f`` is one and in ``bc`` two.

    .. only:: matlab

        In most cases, only a few degrees-of-freedom are affected by the exterior load, and hence the matrix contains only a few non-zero entries. In such cases, it is possible to save space by defining ``f`` as ``sparse`` (a MATLAB built-in function).

    .. note::
        Reference: Bathe, K.J.: *Finite Element Procedures in Engineering Analysis*, Prentice-Hall, Englewood Cliffs, New Jersey, pp. 511-514, 1982.

:Example:

    A system with two degrees of freedom, for example two temperatures, starts from zero. From the first time step a constant load of 1 acts at degree of freedom 2 (the load is zero at :math:`t = 0`). The trapezoidal rule (Crank–Nicolson, :math:`\alpha = 0.5`) is used with :math:`dt = 0.5` up to :math:`T = 2`. Each column of :code:`a` holds the solution at one time.

    .. only:: python

        .. code-block:: python

            import numpy as np
            import calfem.core as cfc

            K = np.array([
                [ 2.0, -1.0],
                [-1.0,  1.0]
            ])
            C = np.array([
                [1.0, 0.0],
                [0.0, 1.0]
            ])
            a0 = np.array([[0.0], [0.0]])

            dt, T = 0.5, 2.0
            nsteps = int(T / dt)
            f = np.zeros((2, nsteps + 1))
            f[1, 1:] = 1.0

            ip = np.array([dt, T, 0.5])
            modelhist, dofhist = cfc.step1(K, C, f, a0, [], ip, [], [])
            print(modelhist['a'])

        .. code-block:: none
            :caption: Output

            [[0.         0.03448276 0.1391201  0.27590307 0.39936178]
             [0.         0.20689655 0.5588585  0.81831973 1.02604481]]

    .. only:: matlab

        .. code-block:: matlab

            K = [ 2 -1;
                 -1  1];
            C = [1 0;
                 0 1];
            a0 = [0; 0];

            dt = 0.5; T = 2.0;
            nsteps = T/dt;
            f = zeros(2, nsteps+1);
            f(2,2:end) = 1;

            ip = [dt T 0.5];
            [a, da] = step1(K, C, f, a0, [], ip);
            a

        .. code-block:: none
            :caption: Output

            a =
                     0    0.0345    0.1391    0.2759    0.3994
                     0    0.2069    0.5589    0.8183    1.0260
