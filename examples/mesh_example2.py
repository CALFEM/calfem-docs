"""Simple meshing example: a steel plate with a circular bolt hole.

The geometry uses SI units and dimensions that are typical for a small
structural steel plate. The thickness is included as a parameter for later
finite element examples, although it is not used by the 2D mesh generator.

1. define points and curves,
2. assign boundary markers,
3. create a surface with an internal hole,
4. generate and draw the mesh.
"""

import calfem.geometry as cfg
import calfem.mesh as cfm


MARKER_LEFT = 10
MARKER_RIGHT = 20
MARKER_BOTTOM = 30
MARKER_TOP = 40
MARKER_HOLE = 50
MARKER_PLATE = 100


def create_geometry():
    """Create a rectangular steel plate with a circular bolt hole."""

    g = cfg.Geometry()

    length = 0.300
    height = 0.120
    hole_center = (0.100, 0.060)
    hole_radius = 0.012
    edge_element_size = 0.015
    hole_element_size = 0.004

    # Outer plate corners.
    g.point([0.0, 0.0], el_size=edge_element_size)
    g.point([length, 0.0], el_size=edge_element_size)
    g.point([length, height], el_size=edge_element_size)
    g.point([0.0, height], el_size=edge_element_size)

    # Hole points. The center point is only used to define circular arcs.
    cx, cy = hole_center
    r = hole_radius
    g.point([cx, cy], el_size=hole_element_size)
    g.point([cx + r, cy], el_size=hole_element_size)
    g.point([cx, cy + r], el_size=hole_element_size)
    g.point([cx - r, cy], el_size=hole_element_size)
    g.point([cx, cy - r], el_size=hole_element_size)

    # Outer boundary, ordered counter-clockwise.
    g.line([0, 1], marker=MARKER_BOTTOM)
    g.line([1, 2], marker=MARKER_RIGHT)
    g.line([2, 3], marker=MARKER_TOP)
    g.line([3, 0], marker=MARKER_LEFT)

    # Hole boundary, ordered clockwise.
    g.circle([5, 4, 8], marker=MARKER_HOLE)
    g.circle([8, 4, 7], marker=MARKER_HOLE)
    g.circle([7, 4, 6], marker=MARKER_HOLE)
    g.circle([6, 4, 5], marker=MARKER_HOLE)

    g.surface([0, 1, 2, 3], holes=[[4, 5, 6, 7]], marker=MARKER_PLATE)

    return g


def main():
    g = create_geometry()

    thickness = 0.010

    mesh = cfm.GmshMesh(g, el_type=2, el_size_factor=1.0)
    coords, edof, dofs, bdofs, elementmarkers = mesh.create()

    print(f"Number of nodes: {coords.shape[0]}")
    print(f"Number of elements: {edof.shape[0]}")
    print(f"Boundary markers: {sorted(bdofs.keys())}")
    print(f"Element markers: {sorted(set(elementmarkers))}")
    print(f"Plate thickness: {thickness:.3f} m")

    try:
        import calfem.vis_mpl as cfv

        cfv.figure(fig_size=(9, 4))
        cfv.draw_geometry(g, title="Steel plate with circular bolt hole")

        cfv.figure(fig_size=(9, 4))
        cfv.draw_mesh(
            coords=coords,
            edof=edof,
            dofs_per_node=1,
            el_type=2,
            title="Generated triangular mesh",
            filled=True,
        )
        cfv.show_and_wait()
    except Exception as exc:
        print(f"Plotting skipped: {exc}")


if __name__ == "__main__":
    main()
