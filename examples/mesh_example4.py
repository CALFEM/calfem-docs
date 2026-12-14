"""Simple meshing example: a steel plate with a circular bolt hole.

The geometry uses SI units and dimensions that are typical for a small
structural steel plate. The thickness is included as a parameter for later
finite element examples, although it is not used by the 2D mesh generator.

1. define points and curves,
2. assign boundary markers,
3. create a surface with an internal hole,
4. generate and draw the mesh.
"""

from cycler import V
import numpy as np

import calfem.core as cfc
import calfem.geometry as cfg
import calfem.mesh as cfm
import calfem.utils as cfu

from math import sqrt


MARKER_LEFT = 10
MARKER_RIGHT = 20
MARKER_BOTTOM = 30
MARKER_TOP = 40
MARKER_HOLE = 50
MARKER_PLATE = 100

PLATE_LENGTH = 0.300
PLATE_HEIGHT = 0.120
HOLE_CENTER = (0.100, 0.060)
HOLE_RADIUS = 0.012


def create_geometry():
    """Create a rectangular steel plate with a circular bolt hole."""

    g = cfg.Geometry()

    length = PLATE_LENGTH
    height = PLATE_HEIGHT
    hole_center = HOLE_CENTER
    hole_radius = HOLE_RADIUS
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

    mesh = cfm.GmshMesh(
        g,
        el_type=2,
        el_size_factor=1.0,
        dofs_per_node=2,
        return_boundary_elements=True,
    )
    coords, edof, dofs, bdofs, el_markers, b_elements = mesh.create()

    print(f"Number of nodes: {coords.shape[0]}")
    print(f"Number of elements: {edof.shape[0]}")
    print(f"Boundary elements: {sorted(b_elements.keys())}")
    print(f"Element markers: {sorted(set(el_markers))}")

    hole_dofs = bdofs[MARKER_HOLE]
    print(f"Dofs defined by the hole: {hole_dofs}")

    # Create stiffness matrix and force vector for a 2D plane stress problem.

    n_dofs = np.size(dofs)
    f = np.zeros([n_dofs, 1])
    K = np.zeros([n_dofs, n_dofs])    

    # Create element coordinate arrays for the triangular elements.

    ex, ey = cfc.coordxtr(edof, coords, dofs)
    
    # Problem variables for a 2D plane stress problem.
    E = 210e9
    v = 0.3
    t = 0.010
    right_edge_load = 100000.0

    ptype = 1
    ep = [ptype, t]
    D = cfc.hooke(ptype, E, v)


    # Fix left edge in x-direction and bottom edge in y-direction.

    bc = np.array([], int)
    bc_val = np.array([], float)    

    bc, bc_val = cfu.apply_bc(bdofs, bc, bc_val, MARKER_LEFT, value=0.0, dimension=1)
    bc, bc_val = cfu.apply_bc(bdofs, bc, bc_val, MARKER_BOTTOM, value=0.0, dimension=2)

    cfu.apply_traction_linear_element(b_elements, coords, dofs, f, MARKER_RIGHT, [right_edge_load, 0.0])

    for eltopo, elx, ely in zip(edof, ex, ey):
        Ke = cfc.plante(elx, ely, ep, D)
        cfc.assem(eltopo, K, Ke)

    a, r = cfc.solveq(K, f, bc, bc_val)

    ed = cfc.extract_eldisp(edof, a)
    ux = a[dofs[:, 0] - 1, 0]
    uy = a[dofs[:, 1] - 1, 0]
    displacement = np.sqrt(ux**2 + uy**2)
    vonMises = []

    for i in range(edof.shape[0]):
        es, et = cfc.plants(ex[i, :], ey[i, :], ep, D, ed[i, :])
        sigx, sigy, tauxy = es[0, :]
        vonMises.append(sqrt(pow(sigx, 2) - sigx * sigy + pow(sigy, 2) + 3 * pow(tauxy, 2)))

    max_vonMises = float(np.max(vonMises) * 1e-6)
    max_displacement = float(np.max(displacement) * 1000)
    min_displacement = float(np.min(displacement) * 1000)
    displacement_scale = 0.05 * PLATE_LENGTH / np.max(displacement)

    total_load = right_edge_load * PLATE_HEIGHT
    nominal_area = t * PLATE_HEIGHT
    nominal_stress = total_load / nominal_area
    axial_displacement = total_load * PLATE_LENGTH / (E * nominal_area)

    print(f"Maximum von Mises stress: {max_vonMises} MPa")
    print(f"Plate thickness: {t:.3f} m")
    print(f"Number of nodes: {coords.shape[0]}")
    print(f"Maximum displacement: {max_displacement:.6e} mm")
    print(f"Minimum displacement: {min_displacement:.6e} mm")
    print(f"Displacement plot scale factor: {displacement_scale:.1f}")
    print("\nSanity check using a uniform bar approximation:")
    print(f"Total right-edge load: {total_load:.3f} N")
    print(f"Nominal stress F/(t*h): {nominal_stress * 1e-6:.6f} MPa")
    print(f"Axial displacement F*L/(E*t*h): {axial_displacement * 1000:.6e} mm")

    try:
        import calfem.vis_mpl as cfv

        cfv.figure(fig_size=(9, 4))
        cfv.draw_geometry(g, title="Steel plate with circular bolt hole")

        cfv.figure(fig_size=(9, 4))
        cfv.draw_mesh(
            coords=coords,
            edof=edof,
            dofs_per_node=2,
            el_type=2,
            title="Generated triangular mesh",
            filled=True,
        )

        cfv.figure(fig_size=(9, 4))
        cfv.draw_displacements(
            a,
            coords=coords,
            edof=edof,
            dofs_per_node=2,
            el_type=2,
            draw_undisplaced_mesh=True,
            title="Nodal displacements",
            magnfac=displacement_scale,
        )

        cfv.figure(fig_size=(9, 4))
        cfv.draw_element_values(
            vonMises,
            coords=coords,
            edof=edof,
            dofs_per_node=2,
            el_type=2,
            draw_elements=False,
            title="Von Mises stress",
        )
        cfv.colorbar()

        cfv.show_and_wait()
    except Exception as exc:
        print(f"Plotting skipped: {exc}")


if __name__ == "__main__":
    main()
