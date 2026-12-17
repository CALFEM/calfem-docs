*****************
Element functions
*****************

The group of element functions contains functions for computation of element
matrices and element forces for different element types. The element functions
have been divided into the following groups:

* :doc:`Spring element <spring_functions>`
* :doc:`Bar elements <bar_functions>`
* :doc:`Heat flow elements <heat_functions>`
* :doc:`Solid elements <solid_functions>`
* :doc:`Beam elements <beam_functions>`
* :doc:`Plate element <plate_functions>`

For each element type, there is a function for computation of the element stiffness matrix :math:`\mathbf{K}^e`, stored in :code:`Ke`. For most of the elements, an element load vector :math:`\mathbf{f}^e`, stored in :code:`fe`  can also be computed. These functions are identified by their last letter :code:`-e`.

Using the function :code:`assem`, the element stiffness matrices and element load vectors are assembled into a global stiffness matrix :math:`\mathbf{K}`, stored in :code:`K` and a load vector :math:`\mathbf{f}`, stored in :code:`f`. Unknown nodal values of temperatures or displacements :math:`\mathbf{a}` are computed by solving the system of equations :math:`\mathbf{K}\mathbf{a}= \mathbf{f}` using the function :code:`solveq`. A vector of nodal values of temperatures or displacements for a specific element is formed by the function :code:`extract_ed`.

When the element nodal values have been computed, the section forces (or analogous quantities) can be calculated using functions specific to the element type concerned. These functions are identified by their last letter :code:`-s`.

For some elements, a function for computing the internal force vector is also available. These functions are identified by their last letter :code:`-f`.

.. toctree::
   :hidden:

   spring_functions
   bar_functions
   heat_functions
   solid_functions
   beam_functions
   plate_functions
