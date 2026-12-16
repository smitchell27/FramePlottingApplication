
import pandas as pd


class FrameData:

    def __init__(self):

        self.nodes = None
        self.members = None
        self.displacements = None

    # Load the Excel workbook
    def load_excel(self, filename):

        self.nodes = pd.read_excel(
            filename,
            sheet_name="Nodes"
        )

        self.members = pd.read_excel(
            filename,
            sheet_name="Members"
        )

        self.displacements = pd.read_excel(
            filename,
            sheet_name="Displacements"
        )

        # Standardize column names
        self.nodes.columns = [
            str(col).strip().lower() for col in self.nodes.columns
        ]

        self.members.columns = [
            str(col).strip().lower() for col in self.members.columns
        ]

        self.displacements.columns = [
            str(col).strip().lower() for col in self.displacements.columns
        ]

        # Rename node columns
        self.nodes = self.nodes.rename(columns={
            "x (in meter)": "x",
            "y (in meter)": "y",
            "x (m)": "x",
            "y (m)": "y"
        })

        # Rename member columns
        self.members = self.members.rename(columns={
            "startnodeid": "start_node_id",
            "endnodeid": "end_node_id"
        })

        # Rename displacement columns
        self.displacements = self.displacements.rename(columns={
            "time (in seconds)": "time",
            "time (s)": "time",
            "ux (in meter)": "ux",
            "uy (in meters)": "uy",
            "uy (in meter)": "uy",
            "theta (rotation in radians)": "theta"
        })

    # Get the available time steps
    def get_time_steps(self):

        times = self.displacements["time"].unique()

        return sorted(times)

    # Get displacement information for a selected time
    def get_displacements(self, time):

        data = self.displacements[
            self.displacements["time"] == time
        ]

        return data
