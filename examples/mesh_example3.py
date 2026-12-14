"""Simple meshing example: a plate with a circular bolt hole.

The geometry is intentionally small but realistic enough to introduce the
basic CALFEM meshing workflow:

1. define points and curves,
2. assign boundary markers,
3. create a surface with an internal hole,
4. generate and draw the mesh.
"""

import calfem.geometry as cfg
import calfem.mesh as cfm


def create_geometry():
    """Create a triangular plate"""

    g = cfg.Geometry()

    g.point([0.0, 0.0]) # point 0
    g.point([5.0, 0.0], marker=20) # point 1
    g.point([2.5, 4.0]) # point 2

    g.line([0, 1]) # line 0
    g.line([1, 2]) # line 1
    g.line([2, 0], marker=10) # line 2

    g.surface([0, 1, 2])  

    return g


def main():
    g = create_geometry()


    mesh = cfm.GmshMesh(g)

    mesh.el_type = 3           # Element type is quadrangle
    mesh.dofs_per_node = 1     # Degrees of freedom per node
    mesh.el_size_factor = 0.20 # Element size Factor    
    mesh.gmsh_options["Mesh.SubdivisionAlgorithm"] = 1  # Split remaining triangles into quads.

    coords, edof, dofs, bdofs, elementmarkers = mesh.create()

    print(f"Number of nodes: {coords.shape[0]}")
    print(f"Number of elements: {edof.shape[0]}")
    print(f"Boundary markers: {sorted(bdofs.keys())}")
    print(f"Element markers: {sorted(set(elementmarkers))}")

    try:
        import calfem.vis_mpl as cfv

        cfv.figure(fig_size=(9, 4))
        cfv.draw_geometry(g, title="Triangle plate")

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
