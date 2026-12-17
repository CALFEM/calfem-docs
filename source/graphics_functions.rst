Graphics functions
==================

The group of graphics functions comprises functions
for element-based graphics. Mesh plots, displacements, section forces, flows, iso lines and
principal stresses can be displayed for two-dimensional models.

.. only:: python

    To use these functions in Python, the visualization module must be imported:

    .. code-block:: python

        import calfem.vis_mpl as cfv

Two-dimensional graphics functions
----------------------------------

.. list-table::
    :widths: 20 120
    :header-rows: 0

    * - ``dispbeam2``
      - Draw the displacements for a two-dimensional beam element
    * - ``eldraw2``
      - Draw the undeformed mesh for a two-dimensional structure
    * - ``eldisp2``
      - Draw the deformed mesh for a two-dimensional structure
    * - ``elflux2``
      - Draw element flow arrows for two-dimensional elements
    * - ``eliso2``
      - Display element iso lines for two-dimensional elements
    * - ``elprinc2``
      - Draw element principal stresses as arrows for two-dimensional elements
    * - ``scalfact2``
      - Determine scale factor for drawing computational results
    * - ``scalgraph2``
      - Draw a graphic scale
    * - ``secforce2``
      - Draw the section force diagrams of a two-dimensional bar or beam element in its global position

.. toctree::
   :hidden:

   dispbeam2
   eldraw2
   eldisp2
   elflux2
   eliso2
   elprinc2
   scalfact2
   scalgraph2
   secforce2
