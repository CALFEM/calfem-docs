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
Dofs defined by the hole: [np.int64(9), np.int64(10), np.int64(11), np.int64(12), np.int64(13), np.int64(14), np.int64(15), np.int64(16), np.int64(121), np.int64(122), np.int64(123), np.int64(124), np.int64(125), np.int64(126), np.int64(127), np.int64(128), np.int64(129), np.int64(130), np.int64(131), np.int64(132), np.int64(133), np.int64(134), np.int64(135), np.int64(136), np.int64(137), np.int64(138), np.int64(139), np.int64(140), np.int64(141), np.int64(142), np.int64(143), np.int64(144), np.int64(145), np.int64(146), np.int64(147), np.int64(148), np.int64(149), np.int64(150), np.int64(151), np.int64(152)]

Function reference
------------------

The following pages summarize selected mesh-related CALFEM functions.

calfem.geometry
~~~~~~~~~~~~~~~

.. include:: mesh_api/calfem_geometry_function_geometry.rst

calfem.mesh
~~~~~~~~~~~

.. include:: mesh_api/calfem_mesh_function_create_mesh.rst
.. include:: mesh_api/calfem_mesh_function_trimesh2d.rst

calfem.utils
~~~~~~~~~~~~

.. include:: mesh_api/calfem_utils_function_apply_bc.rst
.. include:: mesh_api/calfem_utils_function_apply_bc_3d.rst
.. include:: mesh_api/calfem_utils_function_apply_bc_node.rst
.. include:: mesh_api/calfem_utils_function_apply_force_node.rst
.. include:: mesh_api/calfem_utils_function_apply_force.rst
.. include:: mesh_api/calfem_utils_function_apply_traction_linear_element.rst
.. include:: mesh_api/calfem_utils_function_apply_force_3d.rst
.. include:: mesh_api/calfem_utils_function_apply_force_total.rst
.. include:: mesh_api/calfem_utils_function_apply_force_total_3d.rst

calfem.vis_mpl
~~~~~~~~~~~~~~

.. include:: mesh_api/calfem_vis_mpl_function_draw_mesh.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_elements.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_node_circles.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_element_values.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_displacements.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_ordered_polys.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_nodal_values_contourf.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_nodal_values_contour.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_nodal_values_shaded.rst
.. include:: mesh_api/calfem_vis_mpl_function_draw_geometry.rst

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
