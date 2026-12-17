Mesh functions
==============

Included in the Python version of CALFEM is a mesh generation library based on GMSH. The library encapsulates the usage of GMSH transparently for the user. It will also parse the output from GMSH and create the necessary data structures required by CALFEM for solving finite element problems.

To use this functions in Python the mesh modules needs to be imported, which can be done with the following statements:

.. code-block:: python

    import calfem.geometry as cfg
    import calfem.mesh as cfm

To visualize geometry and meshes we also optionally need the visualization functions:

.. code-block:: python

    import calfem.vis_mpl as cfv

Mesh generation in CALFEM is divided in three steps:

1.  Defining the geometry of the model.
2.  Creating a finite element mesh with the desired elements and properties
3.  Extracting data structures that can be used by CALFEM.

The following sections describe these steps.

Defining geometry
-----------------

Geometry in CALFEM is defined using a ``Geometry``-object. This object will hold all points, lines and surfaces that is ised to describe the geometry. The ``Geometry``-object is also what is passed to the mesh generation routines as input. In the following example we will define a simple triangular geometry and create a mesh from it.

A **Geometry**-object, ``g``, is created with the following statement:

.. code-block:: python

    g = cfg.Geometry()

Using this object we will defin the geometry of our model. The first step is to define the basic points that will be used to define lines, splines or ellipses. In this example we define a simple triangle:

.. code-block:: python

    g.point([0.0, 0.0]) # point 0
    g.point([5.0, 0.0]) # point 1
    g.point([2.5, 4.0]) # point 2

The points are connected together with line elements using the ``.line()`` method of the **Geometry**-object. It also possible to create splines as well using the ``.spline()`` method. The following code defines the three lines that make up the triangle:

.. code-block:: python

    g.line([0, 1]) # line 0
    g.line([1, 2]) # line 1
    g.line([2, 0]) # line 2

Finally we create the surface by defining what lines make up the surface using the ``.surface()`` method of the **Geometry**-object:

.. code-block:: python

    g.surface([0, 1, 2])

To display our geometry, we use the ``calfem.vis_mpl`` module:

.. code-block:: python

    cfv.draw_geometry(g)
    cfv.show_and_wait()

Running this example will show the following geometry with the three points and the three lines that make up the surface of the triangle:

.. image:: images/mesh_triangle1.svg

Creating a mesh
---------------

To create a mesh we need to create a ``GmshMesh`` object and initialize this
with our geometry as shown in the following code:

.. code-block:: python

    mesh = cfm.GmshMesh(g)

Next, we need to set some desired properties on our mesh:

.. code-block:: python

    mesh.el_type = 2           # Element type is triangle
    mesh.dofs_per_node = 1     # Degrees of freedom per node
    mesh.el_size_factor = 0.15 # Element size Factor

The ``el_type`` property determines the element used for mesh generation.
Elements that can be generated are:

- 2 - 3 node triangle element
- 3 - 4 node quadrangle element
- 5 - 8 node hexahedron
- 16 - 8 node second order quadrangle

The ``dofs_per_node`` defines the number of degrees of freedom for each
node. ``el_size_factor`` determines the coarseness of the mesh.

To generate the mesh and at the same time get the needed data structures
for use with CALFEM we call the ``.create()`` method of the mesh object:

.. code-block:: python

    coords, edof, dofs, bdofs, elementmarkers = mesh.create()

The returned data structures are:

- ``coords`` - Element coordinates
- ``edof`` - Element topology
- ``dofs`` - Degrees of freedom per node
- ``bdofs`` - Boundary degrees of freedom. Dictionary containing the DOFs
  for each boundary marker. More on markers in the next section.
- ``elementmarkers`` - List of integer markers. Row i contains the marker
  of element i. Can be used to determine what region an element is in.

To display the generated mesh we can use the ``draw_mesh()`` function of
the calfem.vis module:

.. code-block:: python

    cfv.figure()

    # Draw the mesh.

    cfv.drawMesh(
        coords=coords,
        edof=edof,
        dofs_per_node=mesh.dofsPerNode,
        el_type=mesh.elType,
        filled=True,
        title="Example 01"
    )

Running the example will produce the following mesh with quad elements:

.. image:: images/mesh_triangle2.svg

Changing the *elType* property to 3 (``mesh.elType = 3``) will produce a
mesh with quadrangle elements instead:

.. image:: images/mesh_triangle3.svg

Specifying boundary markers
---------------------------

To assist in assigning boundary conditions, markers can be defined on
the geometry, which can be used to identify which DOFs are assigned to
nodes, lines and surfaces.

In this example we add a marker, 10, to line number 2. Markers are added
as a parameter to the .spline() method of the **Geometry** object as
shown in the following code:

.. code-block:: python

    g.line([0, 1]) # line 0
    g.line([1, 2]) # line 1
    g.line([2, 0], marker=10) # line 2 with marker 10

It is also possible to assign markers to points. The marker parameter is
added to the *.point()* method of the **Geometry** object.

.. code-block:: python

    g.point([0.0, 0.0])             # point 0
    g.point([5.0, 0.0], marker=20)  # point 1
    g.point([2.5, 4.0])             # point 2

In the same way markers can be added to surfaces as well.

Extracting DOFs defined by markers
----------------------------------

To extract the DOFs defined by the marker we use the ``bdofs`` dictionary
returned when the mesh was created by the ``.create()`` method. If we
print the bdofs dictionary we get the following output:

.. code-block:: text

    {20: [2], 0: [1, 2, ... , 67], 10: [1, 3, 68, ... , 98]}

If we examine the output we see that there is a key, 10, containing the
DOFs of the number 2 line. We also have the key 20 with a single DOF 2
in this case. If the ``dofs_per_node`` property in the mesh generator was
set to 2 the marker 20 would have contained 2 integers.

For a more complete example see the XXX example.

Example - Rectangular plate with a hole
---------------------------------------

To make a more realistic example of mesh generation we will create a rectangular plate with a hole in the middle. The geometry is defined as shown in the following figure:

.. image:: images/mesh_plate_hole_dimensions.svg

In this example we will also defined the element sizes on the lines of the geometry. The element size is defined as a parameter to the ``.line()`` method of the ``Geometry`` object. First we create our ``Geometry`` object, ``g``, and define some variables for the geometry. We also define constants for markers, so they are more easily understood in the code:

.. code-block:: python

    import calfem.geometry as cfg
    import calfem.mesh as cfm
    import calfem.vis_mpl as cfv

    MARKER_LEFT = 10
    MARKER_RIGHT = 20
    MARKER_BOTTOM = 30
    MARKER_TOP = 40
    MARKER_HOLE = 50
    MARKER_PLATE = 100

    g = cfg.Geometry()

    length = 0.300
    height = 0.120
    hole_center = (0.100, 0.060)
    hole_radius = 0.012
    edge_element_size = 0.015
    hole_element_size = 0.004

Next, we define our points for the outer rectangle. We also define the element size on the lines of the rectangle using the ``el_size`` argument.

.. code-block:: python

    g.point([0.0, 0.0], el_size=edge_element_size)
    g.point([length, 0.0], el_size=edge_element_size)
    g.point([length, height], el_size=edge_element_size)
    g.point([0.0, height], el_size=edge_element_size)

For the hole we need to define a point for the center of the hole and then define a circle using the ``.circle()`` method of the ``Geometry`` object. The element size on the circle is defined using the ``el_size`` argument.

.. code-block:: python

    cx, cy = hole_center
    r = hole_radius
    g.point([cx, cy], el_size=hole_element_size)
    g.point([cx + r, cy], el_size=hole_element_size)
    g.point([cx, cy + r], el_size=hole_element_size)
    g.point([cx - r, cy], el_size=hole_element_size)
    g.point([cx, cy - r], el_size=hole_element_size)

Now we have all information to define the lines of the geometry. We also assign markers to the lines.

.. code-block:: python

    # Outer boundary, ordered counter-clockwise.
    g.line([0, 1], marker=MARKER_BOTTOM)
    g.line([1, 2], marker=MARKER_RIGHT)
    g.line([2, 3], marker=MARKER_TOP)
    g.line([3, 0], marker=MARKER_LEFT)

The hole is defined by circle segments. The circle is defined by the center point and three points on the circle. The points are ordered counter-clockwise. We give the circle segments a marker, so we can easily identify the DOFs on the hole later.

.. code-block:: python

    g.circle([5, 4, 8], marker=MARKER_HOLE)
    g.circle([8, 4, 7], marker=MARKER_HOLE)
    g.circle([7, 4, 6], marker=MARKER_HOLE)
    g.circle([6, 4, 5], marker=MARKER_HOLE)

Finally we create the surface by defining what lines make up the surface using the ``.surface()`` method of the **Geometry**-object. The hole is defined as a hole in the surface by giving the line segments of the hole using the keyword, ``holes`` in the ``.surface()`` method. We also give the surface a marker, so we can easily identify the DOFs on the surface later.

.. code-block:: python

    g.surface([0, 1, 2, 3], holes=[5, 6, 7, 8], marker=MARKER_PLATE)

To display the geometry we use the ``draw_geometry()`` function of the ``calfem.vis_mpl`` module:

.. code-block:: python

    cfv.figure(fig_size=(9, 4))
    cfv.draw_geometry(g, title="Steel plate with circular bolt hole")
    cfv.show_and_wait()

Running the example will produce the following geometry with the four points and the four lines that make up the surface of the rectangle and the four points and four lines that make up the hole:

.. image:: images/mesh_guide1.svg

Next, we create our mesh object and set the desired properties for the mesh generation. In this example we will use 3 node triangle elements with 2 degrees of freedom per node.

.. code-block:: python

    mesh = cfm.GmshMesh(g, el_type=2, el_size_factor=1.0)
    coords, edof, dofs, bdofs, elementmarkers = mesh.create()

To get some information on the generated mesh we can print some information on the mesh properties

.. code-block:: python

    print(f"Number of nodes: {coords.shape[0]}")
    print(f"Number of elements: {edof.shape[0]}")
    print(f"Boundary markers: {sorted(bdofs.keys())}")
    print(f"Element markers: {sorted(set(elementmarkers))}")

This will produce the following output:

.. code-block:: text

    Number of nodes: 390
    Number of elements: 704
    Boundary markers: [10, 20, 30, 40, 50]
    Element markers: [100]

To display the geometry and the generated mesh we can use the ``draw_mesh()`` function of the ``calfem.vis_mpl`` module:

.. code-block:: python

    cfv.figure(fig_size=(9, 4))
    cfv.draw_mesh(
        coords=coords,
        edof=edof,
        dofs_per_node=2,
        el_type=2,
        title="Generated triangular mesh",
        filled=True,
    )
    cfv.show_and_wait()

This will produce the following mesh with triangular elements:

.. image:: images/mesh_guide2.svg

To apply boundary conditions and loads to a meshed model we need to know what DOFs are defined by the markers we defined on the geometry. The ``bdofs`` dictionary returned when the mesh was created by the ``.create()`` method contains this information. The dictionary key is the marker and the value is a list of DOFs defined by that marker. For example, to get the DOFs defined by the hole we can use the following code:

.. code-block:: python

    hole_dofs = bdofs[MARKER_HOLE]
    print(f"Dofs defined by the hole: {hole_dofs.astype(int).tolist()}")

This will produce the following output:

.. code-block:: text

    Element markers: [100]
    Dofs defined by the hole: [9, 10, 11, 12, 13, 14, 15, 16, 121, 122, 123, 124, 125, 126, 127, 128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152]

Function reference
------------------

The following pages summarize selected mesh-related CALFEM functions.

calfem.geometry
~~~~~~~~~~~~~~~

.. list-table::
    :widths: 20 120
    :header-rows: 0

    * - ``geometry``
      - Create an empty geometry object (points, curves and surfaces)

.. toctree::
   :hidden:

   mesh_api/calfem_geometry_function_geometry

calfem.mesh
~~~~~~~~~~~

.. list-table::
    :widths: 20 120
    :header-rows: 0

    * - ``create_mesh``
      - Create a mesh for a geometry using GMSH
    * - ``trimesh2d``
      - Triangulate a polygon, optionally with holes, using Triangle

.. toctree::
   :hidden:

   mesh_api/calfem_mesh_function_create_mesh
   mesh_api/calfem_mesh_function_trimesh2d

calfem.utils
~~~~~~~~~~~~

.. list-table::
    :widths: 20 120
    :header-rows: 0

    * - ``apply_bc``
      - Prescribe a value at the boundary DOFs with a given marker (2D)
    * - ``apply_bc_3d``
      - Prescribe a value at the boundary DOFs with a given marker (3D)
    * - ``apply_bc_node``
      - Prescribe a value at the DOFs of a node
    * - ``apply_force_node``
      - Apply a force at a node
    * - ``apply_force``
      - Add a force to each boundary DOF with a given marker (2D)
    * - ``apply_traction_linear_element``
      - Apply a traction on the part of the boundary with a given marker
    * - ``apply_force_3d``
      - Add a force to each boundary DOF with a given marker (3D)
    * - ``apply_force_total``
      - Distribute a total force over the boundary DOFs with a given marker (2D)
    * - ``apply_force_total_3d``
      - Distribute a total force over the boundary DOFs with a given marker (3D)

.. toctree::
   :hidden:

   mesh_api/calfem_utils_function_apply_bc
   mesh_api/calfem_utils_function_apply_bc_3d
   mesh_api/calfem_utils_function_apply_bc_node
   mesh_api/calfem_utils_function_apply_force_node
   mesh_api/calfem_utils_function_apply_force
   mesh_api/calfem_utils_function_apply_traction_linear_element
   mesh_api/calfem_utils_function_apply_force_3d
   mesh_api/calfem_utils_function_apply_force_total
   mesh_api/calfem_utils_function_apply_force_total_3d

calfem.vis_mpl
~~~~~~~~~~~~~~

.. list-table::
    :widths: 20 120
    :header-rows: 0

    * - ``draw_mesh``
      - Draw the mesh given by coords and edof
    * - ``draw_elements``
      - Draw elements given by their coordinates ex and ey
    * - ``draw_node_circles``
      - Draw markers at the element nodes given by ex and ey
    * - ``draw_element_values``
      - Draw scalar element values on the mesh
    * - ``draw_displacements``
      - Draw the displaced mesh
    * - ``draw_ordered_polys``
      - Draw ordered polygons on the current axes
    * - ``draw_nodal_values_contourf``
      - Draw a filled contour plot of nodal values
    * - ``draw_nodal_values_contour``
      - Draw a contour plot of nodal values
    * - ``draw_nodal_values_shaded``
      - Draw a shaded plot of nodal values
    * - ``draw_geometry``
      - Draw the points and curves of a geometry

.. toctree::
   :hidden:

   mesh_api/calfem_vis_mpl_function_draw_mesh
   mesh_api/calfem_vis_mpl_function_draw_elements
   mesh_api/calfem_vis_mpl_function_draw_node_circles
   mesh_api/calfem_vis_mpl_function_draw_element_values
   mesh_api/calfem_vis_mpl_function_draw_displacements
   mesh_api/calfem_vis_mpl_function_draw_ordered_polys
   mesh_api/calfem_vis_mpl_function_draw_nodal_values_contourf
   mesh_api/calfem_vis_mpl_function_draw_nodal_values_contour
   mesh_api/calfem_vis_mpl_function_draw_nodal_values_shaded
   mesh_api/calfem_vis_mpl_function_draw_geometry

.. Two dimensional graphics functions
.. ----------------------------------

.. .. include:: dispbeam2.rst
.. .. include:: eldraw2.rst
.. .. include:: eldisp2.rst
.. .. include:: elflux2.rst
.. .. include:: eliso2.rst
.. .. include:: elprinc2.rst
.. .. include:: scalfact2.rst
.. .. include:: scalgraph2.rst
.. .. include:: secforce2.rst
