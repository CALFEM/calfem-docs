Beam element functions
======================

Beam elements are available for one, two, and three-dimensional linear static analysis.
Two-dimensional beam elements for nonlinear geometric and dynamic analysis are also available.

.. list-table:: 1D beam elements
    :widths: 20 120
    :header-rows: 0

    * - ``beam1e``
      - Compute element matrices
    * - ``beam1s``
      - Compute section forces
    * - ``beam1we``
      - Compute element matrices for beam element with elastic support
    * - ``beam1ws``
      - Compute section forces for beam element with elastic support

.. list-table:: 2D beam elements
    :widths: 20 120
    :header-rows: 0

    * - ``beam2e``
      - Compute element matrices
    * - ``beam2s``
      - Compute section forces
    * - ``beam2te``
      - Compute element matrices for Timoshenko beam element
    * - ``beam2ts``
      - Compute section forces for Timoshenko beam element
    * - ``beam2we``
      - Compute element matrices for beam element with elastic support
    * - ``beam2ws``
      - Compute section forces for beam element with elastic support
    * - ``beam2ge``
      - Compute element matrices for beam element with geometric nonlinearity considering approximate solution
    * - ``beam2gs``
      - Compute section forces for beam element with geometric nonlinearity considering approximate solution
    * - ``beam2gxe``
      - Compute element matrices for beam element with geometric nonlinearity considering exact solution
    * - ``beam2gxs``
      - Compute section forces beam element with geometric nonlinearity considering exact solution
    * - ``beam2de``
      - Compute element matrices for dynamic analysis
    * - ``beam2ds``
      - Compute section forces for dynamic analysis

.. list-table:: 3D beam elements
    :widths: 20 120
    :header-rows: 0

    * - ``beam3e``
      - Compute element matrices
    * - ``beam3s``
      - Compute section forces


.. 1D beam elements
.. ----------------

.. toctree::
   :hidden:

   beam1e
   beam1s
   beam1we
   beam1ws


.. 2D beam elements
.. ----------------

.. toctree::
   :hidden:

   beam2e
   beam2s
   beam2te
   beam2ts
   beam2we
   beam2ws
   beam2ge
   beam2gs
   beam2gxe
   beam2gxs
   beam2de
   beam2ds

.. 3D beam elements
.. ----------------

.. toctree::
   :hidden:

   beam3e
   beam3s

