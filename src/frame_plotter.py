
import numpy as np
import matplotlib

matplotlib.use("QtAgg")

from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg

from PyQt6.QtWidgets import QWidget, QVBoxLayout


class FramePlotter(QWidget):

    def __init__(self, parent=None):

        super().__init__(parent)

        # Create the Matplotlib figure
        self.figure = Figure(figsize=(8, 6))

        self.canvas = FigureCanvasQTAgg(self.figure)

        self.axes = self.figure.add_subplot(111)

        # Add the graph to the widget
        layout = QVBoxLayout()
        layout.addWidget(self.canvas)

        self.setLayout(layout)

        # Initialize variables
        self.frame_data = None

        self.current_time = None

        self.deformation_scale = 1.0

        self.show_undeformed = True
        self.show_deformed = True

        self.show_node_labels = False
        self.show_member_labels = False

    # Set the frame data
    def set_data(self, frame_data):

        self.frame_data = frame_data

        self.update_plot()

    # Draw the undeformed structure
    def plot_undeformed(self):

        for _, member in self.frame_data.members.iterrows():

            start_id = member["start_node_id"]
            end_id = member["end_node_id"]

            start_node = self.frame_data.nodes[
                self.frame_data.nodes["id"] == start_id
            ].iloc[0]

            end_node = self.frame_data.nodes[
                self.frame_data.nodes["id"] == end_id
            ].iloc[0]

            x = [start_node["x"], end_node["x"]]
            y = [start_node["y"], end_node["y"]]

            self.axes.plot(
                x,
                y,
                color="black",
                linewidth=2
            )

            # Member label at the center of the member
            if self.show_member_labels:

                middle_x = (x[0] + x[1]) / 2
                middle_y = (y[0] + y[1]) / 2

                self.axes.text(
                    middle_x,
                    middle_y,
                    str(member["id"]),
                    ha="center",
                    va="center"
                )

        # Draw nodes and node labels
        for _, node in self.frame_data.nodes.iterrows():

            self.axes.scatter(
                node["x"],
                node["y"],
                color="black",
                s=20
            )

            if self.show_node_labels:

                self.axes.annotate(
                    str(node["id"]),
                    (node["x"], node["y"]),
                    xytext=(6, 0),
                    textcoords="offset points"
                )

    # Draw the deformed structure
    def plot_deformed(self):

        print("Current time:", self.current_time)
        print("Deformation scale:", self.deformation_scale)

        displacements = self.frame_data.get_displacements(self.current_time)
        print("Displacement data:")
        print(displacements)

        if self.current_time is None:
            return

        displacement_data = self.frame_data.get_displacements(
            self.current_time
        )

        for _, member in self.frame_data.members.iterrows():

            start_id = member["start_node_id"]
            end_id = member["end_node_id"]

            start_node = self.frame_data.nodes[
                self.frame_data.nodes["id"] == start_id
            ].iloc[0]

            end_node = self.frame_data.nodes[
                self.frame_data.nodes["id"] == end_id
            ].iloc[0]

            # Original coordinates
            x1 = start_node["x"]
            y1 = start_node["y"]

            x2 = end_node["x"]
            y2 = end_node["y"]

            # Member length and orientation
            dx = x2 - x1
            dy = y2 - y1

            length = np.sqrt(dx**2 + dy**2)

            c = dx / length
            s = dy / length

            # Find displacement at the start node
            d1 = displacement_data[
                displacement_data["nodeid"] == start_id
            ]

            # Find displacement at the end node
            d2 = displacement_data[
                displacement_data["nodeid"] == end_id
            ]

            if d1.empty or d2.empty:
                continue

            d1 = d1.iloc[0]
            d2 = d2.iloc[0]

            # Convert global displacement to local displacement
            u1 = c*d1["ux"] + s*d1["uy"]
            v1 = -s*d1["ux"] + c*d1["uy"]

            u2 = c*d2["ux"] + s*d2["uy"]
            v2 = -s*d2["ux"] + c*d2["uy"]

            # Nodal rotations
            theta1 = d1["theta"]
            theta2 = d2["theta"]

            scale = self.deformation_scale

            u1 *= scale
            v1 *= scale
            u2 *= scale
            v2 *= scale

            theta1 *= scale
            theta2 *= scale

            # Points along the member
            r = np.linspace(0, 1, 20)

            # Cubic Hermite shape functions
            h1 = 1 - 3*r**2 + 2*r**3

            h2 = length*(r - 2*r**2 + r**3)

            h3 = 3*r**2 - 2*r**3

            h4 = length*(-r**2 + r**3)

            # Calculate axial displacement
            axial = (1-r)*u1 + r*u2

            # Calculate transverse displacement
            transverse = (
                h1*v1 +
                h2*theta1 +
                h3*v2 +
                h4*theta2
            )

            # Calculate local deformed coordinates
            local_x = r*length + axial
            local_y = transverse

            # Convert back to global coordinates
            global_x = x1 + c*local_x - s*local_y
            global_y = y1 + s*local_x + c*local_y

            # Plot the deformed member
            self.axes.plot(
                global_x,
                global_y,
                color="red",
                linewidth=2
            )

    # Update the graph
    def update_plot(self):

        self.axes.clear()

        if self.frame_data is None:
            return

        if self.show_undeformed:

            self.plot_undeformed()

        if self.show_deformed:

            self.plot_deformed()

        self.axes.set_xlabel("X (m)")
        self.axes.set_ylabel("Y (m)")

        self.axes.set_title("Structural Frame")

        self.axes.set_aspect("equal", adjustable="datalim")

        self.axes.grid(True)

        self.canvas.draw()
