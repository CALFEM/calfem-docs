****************
System functions
****************

The group of system functions comprises functions for the setting up, solving,
and elimination of systems of equations. The functions are separated
in two groups:

* Static system functions
* Dynamic system functions

Static system functions concern the linear system of equations

.. math::

    \mathbf{K} \mathbf{a} = \mathbf{f}

where :math:`\mathbf{K}` is the global stiffness matrix and :math:`\mathbf{f}` is the global load
vector. Often used static system functions are ``assem`` and ``solveq``.
The function ``assem`` assembles the global stiffness matrix and ``solveq``
computes the global displacement vector :math:`\mathbf{a}` considering the
boundary conditions. It should be noted that :math:`\mathbf{K}`, :math:`\mathbf{f}`, and :math:`\mathbf{a}`
also represent analogous quantities in systems other than structural mechanical systems.
For example, in a heat flow problem :math:`\mathbf{K}` represents the conductivity matrix,
:math:`\mathbf{f}` the heat flow, and :math:`\mathbf{a}` the temperature.

Dynamic system functions are related to different aspects of linear
dynamic systems of coupled ordinary differential equations according to

.. math::

    \mathbf{C} \dot{\mathbf{a}} + \mathbf{K} \mathbf{a} = \mathbf{f}

for first-order systems and

.. math::

    \mathbf{M} \ddot{\mathbf{a}} + \mathbf{C} \dot{\mathbf{a}} + \mathbf{K} \mathbf{a} = \mathbf{f}

for second-order systems. First-order systems occur typically in transient
heat conduction and second-order systems occur in structural dynamics.

Static system functions
=======================

The group of static system functions comprises functions for setting up and solving
the global system of equations. It also contains a function for eigenvalue
analysis, a function for static condensation, a function for extraction of element
displacements from the global displacement vector and a function for extraction of element
coordinates.

.. list-table::
    :widths: 20 120
    :header-rows: 0

    * - ``assem``
      - Assemble element matrices
    * - ``coordxtr``
      - Extract element coordinates from a global coordinate matrix
    * - ``eigen``
      - Solve the generalized eigenvalue problem
    * - ``extract_ed``
      - Extract element nodal quantities from a global solution vector
    * - ``red``
      - Reduce the size of a square matrix by omitting rows and columns
    * - ``solveq``
      - Solve equation system
    * - ``statcon``
      - Reduce system of equations by static condensation

.. toctree::
   :hidden:

   assem
   coordxtr
   eigen
   extract_ed
   red
   solveq
   statcon

Dynamic system functions
========================

The group of system functions comprises functions for solving linear dynamic systems
by time stepping or modal analysis, functions for frequency domain analysis, etc.

.. list-table::
    :widths: 20 120
    :header-rows: 0

    * - ``dyna2``
      - Compute the dynamic solution to a set of uncoupled second-order differential equations
    * - ``dyna2f``
      - Compute the dynamic solution to a set of uncoupled second-order differential equations
    * - ``fft``
      - Transform functions in time domain to frequency domain
    * - ``freqresp``
      - Compute frequency response of a known discrete time response
    * - ``gfunc``
      - Form vector with function values at equally spaced points by linear interpolation
    * - ``ifft``
      - Transform function in frequency domain to time domain
    * - ``ritz``
      - Compute approximative eigenvalues and eigenvectors by the Lanczos method
    * - ``spectra``
      - Compute seismic response spectra for elastic design
    * - ``step1``
      - Compute the dynamic solution to a set of first order differential equations
    * - ``step2``
      - Compute the dynamic solution to a set of second order differential equations
    * - ``sweep``
      - Compute complex frequency response functions

.. toctree::
   :hidden:

   dyna2
   dyna2f
   fft
   freqresp
   gfunc
   ifft
   ritz
   spectra
   step1
   step2
   sweep
