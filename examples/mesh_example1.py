"""Simple meshing example: a triangular steel gusset plate.

The geometry uses SI units and dimensions that are typical for a small
structural steel plate. The thickness is included as a parameter for later
finite element examples, although it is not used by the 2D mesh generator.

1. define points and curves,
2. assign boundary markers,
3. create a surface,
4. generate and draw the mesh.
"""

import calfem.geometry as cfg
import calfem.mesh as cfm


MARKER_BASE = 10
MARKER_RIGHT_EDGE = 20
MARKER_LEFT_EDGE = 30
MARKER_PLATE = 100


def create_geometry():
    """Create a triangular steel plate."""

    g = cfg.Geometry()

    base = 0.300
    height = 0.240
    element_size = 0.015

    g.point([0.0, 0.0], el_size=element_size)  # point 0
    g.point([base, 0.0], el_size=element_size)  # point 1
    g.point([0.5 * base, height], el_size=element_size)  # point 2

    g.line([0, 1], marker=MARKER_BASE)  # line 0
    g.line([1, 2], marker=MARKER_RIGHT_EDGE)  # line 1
    g.line([2, 0], marker=MARKER_LEFT_EDGE)  # line 2

    g.surface([0, 1, 2], marker=MARKER_PLATE)

    return g


def main():
    g = create_geometry()

    thickness = 0.010

    mesh = cfm.GmshMesh(g)

    mesh.el_type = 3           # Element type is quadrangle
    mesh.dofs_per_node = 1     # Degrees of freedom per node
    mesh.el_size_factor = 1.0  # Element size factor
    mesh.gmsh_options["Mesh.SubdivisionAlgorithm"] = 1  # Split remaining triangles into quads.

    coords, edof, dofs, bdofs, elementmarkers = mesh.create()

    print(f"Number of nodes: {coords.shape[0]}")
    print(f"Number of elements: {edof.shape[0]}")
    print(f"Boundary markers: {sorted(bdofs.keys())}")
    print(f"Element markers: {sorted(set(elementmarkers))}")
    print(f"Plate thickness: {thickness:.3f} m")

    try:
        import calfem.vis_mpl as cfv

        cfv.figure(fig_size=(9, 4))
        cfv.draw_geometry(g, title="Triangular steel gusset plate")

        cfv.figure(fig_size=(9, 4))
        cfv.draw_mesh(
            coords=coords,
            edof=edof,
            dofs_per_node=1,
            el_type=mesh.el_type,
            title="Generated quadrangle mesh",
            filled=True,
        )
        cfv.show_and_wait()
    except Exception as exc:
        print(f"Plotting skipped: {exc}")


if __name__ == "__main__":
    main()
