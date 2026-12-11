Beam element functions
======================

Beam elements are available for one, two, and three dimensional linear static analysis.
Two dimensional beam elements for nonlinear geometric and dynamic analysis are also available.

.. list-table:: 1D beam elements
    :widths: 20 120 
    :header-rows: 0

    * - beam1e
      - Compute element matrices
    * - beam1s
      - Compute section forces
    * - beam1we
      - Compute element matrices for beam element with elastic support 
    * - beam1ws
      - Compute section forces for beam element with elastic support

.. list-table:: 2D beam elements
    :widths: 20 120 
    :header-rows: 0

    * - beam2e
      - Compute element matrices
    * - beam2s
      - Compute section forces 
    * - beam2te
      - Compute element matrices for Timoshenko beam element  
    * - beam2ts
      - Compute section forces for Timoshenko beam element
    * - beam2we
      - Compute element matrices for beam element with elastic support 
    * - beam2ws
      - Compute section forces for beam element with elastic support
    * - beam2ge
      - Compute element matrices for beam element with geometric nonlinearity considering approximate solution
    * - beam2gs
      - Compute section forces for beam element with geometric nonlinearity considering approximate solution
    * - beam2gxe
      - Compute element matrices for beam element with geometric nonlinearity considering exact solution
    * - beam2gxs
      - Compute section forces beam element with geometric nonlinearity considering exact solution
    * - beam2de
      - Compute element matrices for dynamic analysis 
    * - beam2ds
      - Compute section forces for dynamic analysis 

.. list-table:: 3D beam elements
    :widths: 20 120 
    :header-rows: 0

    * - beam3e
      - Compute element matrices
    * - beam3s 
      - Compute section forces


.. 1D beam elements
.. ----------------

.. include:: beam1e.rst
.. include:: beam1s.rst
.. include:: beam1we.rst
.. include:: beam1ws.rst


.. 2D beam elements
.. ----------------

.. include:: beam2e.rst
.. include:: beam2s.rst
.. include:: beam2te.rst
.. include:: beam2ts.rst
.. include:: beam2we.rst
.. include:: beam2ws.rst
.. include:: beam2ge.rst
.. include:: beam2gs.rst
.. include:: beam2gxe.rst
.. include:: beam2gxs.rst
.. include:: beam2de.rst
.. include:: beam2ds.rst

.. 3D beam elements
.. ----------------

.. include:: beam3e.rst
.. include:: beam3s.rst

