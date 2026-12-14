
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
MARKER_WINDOW = 50
MARKER_DOOR = 100

PLATE_LENGTH = 5.0
PLATE_HEIGHT = 2.4
PLATE_THICKNESS = 0.1
WINDOW_WIDTH = 1.0
WINDOW_HEIGHT = 1.0
WINDOW_TOP = 0.2
WINDOW_RIGHT = 0.2
DOOR_WIDTH = 0.8
DOOR_HEIGHT = 2.0
DOOR_LEFT = 0.2

class PlateWithDoorAndWindow:
    def __init__(self):
        self.length = PLATE_LENGTH
        self.height = PLATE_HEIGHT
        self.thickness = PLATE_THICKNESS
        self.window_width = WINDOW_WIDTH
        self.window_height = WINDOW_HEIGHT
        self.window_top = WINDOW_TOP
        self.window_right = WINDOW_RIGHT
        self.door_width = DOOR_WIDTH
        self.door_height = DOOR_HEIGHT
        self.door_left = DOOR_LEFT
        self.E_concrete = 30e9
        self.v_concrete = 0.2
        self.top_load = 100000.0
        self.markers = {
            "left": MARKER_LEFT,
            "right": MARKER_RIGHT,
            "bottom": MARKER_BOTTOM,
            "top": MARKER_TOP,
            "window": MARKER_WINDOW,
            "door": MARKER_DOOR,
        }
        self.node_bottom_left = 0
        self.node_bottom_right = 1
        self.node_top_left = 3
        self.node_top_right = 2


    def create_geometry(self):
        """Create a rectangular steel plate with a door and a window."""

        g = cfg.Geometry()

        length = self.length
        height = self.height
        edge_element_size = 0.05

        # Outer plate corners.
        g.point([0.0, 0.0], el_size=edge_element_size)
        g.point([length, 0.0], el_size=edge_element_size)
        g.point([length, height], el_size=edge_element_size)
        g.point([0.0, height], el_size=edge_element_size)

        # Window corners.
        window_left = length - self.window_right - self.window_width
        window_bottom = height - self.window_top - self.window_height
        g.point([window_left, window_bottom], el_size=edge_element_size)
        g.point([window_left + self.window_width, window_bottom], el_size=edge_element_size)
        g.point([window_left + self.window_width, window_bottom + self.window_height], el_size=edge_element_size)
        g.point([window_left, window_bottom + self.window_height], el_size=edge_element_size)

        # Door corners.
        door_bottom = 0.0
        door_top = self.door_height
        door_right = self.door_left + self.door_width
        g.point([self.door_left, door_bottom], el_size=edge_element_size)
        g.point([door_right, door_bottom], el_size=edge_element_size)
        g.point([door_right, door_top], el_size=edge_element_size)
        g.point([self.door_left, door_top], el_size=edge_element_size)

        # Outer boundary, including the door as a notch in the plate edge.
        g.line([0, 8], marker=MARKER_BOTTOM)
        g.line([8, 11], marker=MARKER_DOOR)
        g.line([11, 10], marker=MARKER_DOOR)
        g.line([10, 9], marker=MARKER_DOOR)
        g.line([9, 1], marker=MARKER_BOTTOM)
        g.line([1, 2], marker=MARKER_RIGHT)
        g.line([2, 3], marker=MARKER_TOP)
        g.line([3, 0], marker=MARKER_LEFT)

        # Window remains an internal hole.
        g.line([4, 5], marker=MARKER_WINDOW)
        g.line([5, 6], marker=MARKER_WINDOW)
        g.line([6, 7], marker=MARKER_WINDOW)
        g.line([7, 4], marker=MARKER_WINDOW)

        g.surface([0, 1, 2, 3, 4, 5, 6, 7], holes=[[8, 9, 10, 11]])

        return g

    @property
    def geometry(self):
        return self.create_geometry()


class PlateResult:
    def __init__(self):
        self.a = None
        self.coords = None
        self.edof = None
        self.dofs = None
        self.bdofs = None
        self.el_markers = None
        self.b_elements = None
        self.vonMises = None
        self.max_vonMises = 0.0
        self.max_displacement = 0.0
        self.min_displacement = 0.0
        self.displacement_scale = 0.0
        
class PlateSolver:
    def __init__(self, plate, results):
        self.results = results
        self.plate = plate
        self.geometry = plate.geometry
        self.mesh = cfm.GmshMesh(
            self.geometry,
            el_type=3,
            el_size_factor=1.0,
            dofs_per_node=2,
            return_boundary_elements=True,
        )
        self.coords, self.edof, self.dofs, self.bdofs, self.el_markers, self.b_elements = self.mesh.create()

        print(f"Number of nodes: {self.coords.shape[0]}")
        print(f"Number of elements: {self.edof.shape[0]}")
        print(f"Boundary elements: {sorted(self.b_elements.keys())}")
        print(f"Element markers: {sorted(set(self.el_markers))}")


    def solve(self):

        n_dofs = np.size(self.dofs)
        f = np.zeros([n_dofs, 1])
        K = np.zeros([n_dofs, n_dofs])    

        ex, ey = cfc.coordxtr(self.edof, self.coords, self.dofs)
        
        E = self.plate.E_concrete
        v = self.plate.v_concrete
        t = self.plate.thickness

        ptype = 1
        ep = [ptype, t]
        D = cfc.hooke(ptype, E, v)

        bc = np.array([], int)
        bc_val = np.array([], float)    

        bc, bc_val = cfu.apply_bc_node(self.plate.node_bottom_left, self.dofs, bc, bc_val, value=0.0)
        bc, bc_val = cfu.apply_bc_node(self.plate.node_bottom_right, self.dofs, bc, bc_val, value=0.0, dimension=2)

        cfu.apply_traction_linear_element(self.b_elements, self.coords, self.dofs, f, self.plate.markers["top"], [self.plate.top_load, 0.0])

        for eltopo, elx, ely in zip(self.edof, ex, ey):
            Ke = cfc.planqe(elx, ely, ep, D)
            cfc.assem(eltopo, K, Ke)

        K = cfc.csr_matrix(K)  # Convert K to a sparse matrix for efficient solving
        #a, r = cfc.solveq(K, f, bc, bc_val)
        a, r = cfc.spsolveq(K, f, bc, bc_val)

        ed = cfc.extract_eldisp(self.edof, a)
        ux = a[self.dofs[:, 0] - 1, 0]
        uy = a[self.dofs[:, 1] - 1, 0]
        displacement = np.sqrt(ux**2 + uy**2)

        vonMises = []

        for i in range(self.edof.shape[0]):
            es, et = cfc.planqs(ex[i, :], ey[i, :], ep, D, ed[i, :])
            sigx, sigy, tauxy = es
            vonMises.append(sqrt(pow(sigx, 2) - sigx * sigy + pow(sigy, 2) + 3 * pow(tauxy, 2)))

        max_vonMises = float(np.max(vonMises) * 1e-6)
        max_displacement = float(np.max(displacement) * 1000)
        min_displacement = float(np.min(displacement) * 1000)
        displacement_scale = 0.05 * PLATE_LENGTH / np.max(displacement)

        self.results.a = a
        self.results.coords = self.coords
        self.results.edof = self.edof
        self.results.dofs = self.dofs
        self.results.bdofs = self.bdofs
        self.results.el_markers = self.el_markers
        self.results.b_elements = self.b_elements
        self.results.vonMises = vonMises
        self.results.max_vonMises = max_vonMises
        self.results.max_displacement = max_displacement
        self.results.min_displacement = min_displacement
        self.results.displacement_scale = displacement_scale

class PlateVisualizer:
    def __init__(self, plate, results):
        self.plate = plate
        self.results = results

    def visualize(self):
        try:
            import calfem.vis_mpl as cfv

            cfv.figure(fig_size=(9, 4))
            cfv.draw_geometry(self.plate.geometry, title="Concrete plate with door and window")

            cfv.figure(fig_size=(9, 4))
            cfv.draw_mesh(
                coords=self.results.coords,
                edof=self.results.edof,
                dofs_per_node=2,
                el_type=3,
                title="Generated quadrilateral mesh",
                filled=True,
            )

            cfv.figure(fig_size=(9, 4))
            cfv.draw_displacements(
                self.results.a,
                coords=self.results.coords,
                edof=self.results.edof,
                dofs_per_node=2,
                el_type=3,
                draw_undisplaced_mesh=True,
                title="Nodal displacements",
                magnfac=self.results.displacement_scale,
            )

            cfv.figure(fig_size=(9, 4))
            cfv.draw_element_values(
                self.results.vonMises,
                coords=self.results.coords,
                edof=self.results.edof,
                dofs_per_node=2,
                el_type=3,
                draw_elements=False,
                title="Von Mises stress",
            )
            cfv.colorbar()

            cfv.show_and_wait()
        except Exception as exc:
            print(f"Plotting skipped: {exc}")

def main():

    plate = PlateWithDoorAndWindow()
    plate_results = PlateResult()

    solver = PlateSolver(plate, plate_results)
    solver.solve()

    visualizer = PlateVisualizer(plate, plate_results)
    visualizer.visualize()



    return



if __name__ == "__main__":
    main()
