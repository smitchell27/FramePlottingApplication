from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QCheckBox,
    QComboBox,
    QLabel,
    QSlider,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QDialog,
    QPlainTextEdit,
    QToolBar
)

from PyQt6.QtCore import Qt

from src.frame_data import FrameData
from src.frame_plotter import FramePlotter


class MainWindow(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Frame Plotting Application")

        self.resize(1000, 700)

        # Create the data and plotting objects
        self.frame_data = FrameData()

        self.plotter = FramePlotter()

        # Create the main layout
        self.create_widgets()

        # Create the menus
        self.create_menus()

        # Connect buttons and controls
        self.connect_signals()

    # Create GUI widgets
    def create_widgets(self):

        central_widget = QWidget()

        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()

        central_widget.setLayout(main_layout)

        # Top controls
        top_layout = QHBoxLayout()

        self.undeformed_checkbox = QCheckBox(
            "Show undeformed"
        )

        self.deformed_checkbox = QCheckBox(
            "Show deformed"
        )

        self.node_checkbox = QCheckBox(
            "Label nodes"
        )

        self.member_checkbox = QCheckBox(
            "Label elements"
        )

        self.undeformed_checkbox.setChecked(True)

        self.deformed_checkbox.setChecked(True)

        top_layout.addWidget(self.undeformed_checkbox)
        top_layout.addWidget(self.deformed_checkbox)
        top_layout.addWidget(self.node_checkbox)
        top_layout.addWidget(self.member_checkbox)

        top_layout.addWidget(QLabel("Select time step:"))

        self.time_dropdown = QComboBox()

        top_layout.addWidget(self.time_dropdown)

        main_layout.addLayout(top_layout)

        # Graphics widget
        main_layout.addWidget(self.plotter)

        # Bottom controls
        bottom_layout = QHBoxLayout()

        bottom_layout.addWidget(
            QLabel("Deformation scale:")
        )

        self.scale_slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.scale_slider.setRange(0, 1000)

        self.scale_slider.setValue(10)

        bottom_layout.addWidget(self.scale_slider)

        self.scale_label = QLabel("1.0")

        bottom_layout.addWidget(self.scale_label)

        # Export buttons
        self.pdf_button = QPushButton("Export as PDF")

        self.png_button = QPushButton("Export as PNG")

        bottom_layout.addWidget(self.pdf_button)

        bottom_layout.addWidget(self.png_button)

        main_layout.addLayout(bottom_layout)

    # Create application menus
    def create_menus(self):

        # File menu
        file_menu = self.menuBar().addMenu("File")

        open_action = file_menu.addAction("Open Excel File")

        open_action.triggered.connect(
            self.open_excel_file
        )

        file_menu.addSeparator()

        pdf_action = file_menu.addAction("Export as PDF")

        pdf_action.triggered.connect(
            lambda: self.export_plot("pdf")
        )

        png_action = file_menu.addAction("Export as PNG")

        png_action.triggered.connect(
            lambda: self.export_plot("png")
        )

        file_menu.addSeparator()

        exit_action = file_menu.addAction("Exit")

        exit_action.triggered.connect(self.close)

        # View menu
        view_menu = self.menuBar().addMenu("View")

        nodes_action = view_menu.addAction("List Nodes")

        nodes_action.triggered.connect(self.list_nodes)

        members_action = view_menu.addAction("List Members")

        members_action.triggered.connect(self.list_members)

        view_menu.addSeparator()

        toolbar_action = view_menu.addAction("Show Toolbar")

        toolbar_action.triggered.connect(
            self.toggle_toolbar
        )

        fullscreen_action = view_menu.addAction(
            "Enter Full Screen"
        )

        fullscreen_action.triggered.connect(
            self.showFullScreen
        )

        # Help menu
        help_menu = self.menuBar().addMenu("Help")

        about_action = help_menu.addAction("About Application")

        about_action.triggered.connect(self.show_about)

        # Create toolbar
        self.toolbar = QToolBar("Main Toolbar")

        self.addToolBar(self.toolbar)

        self.toolbar.addAction(open_action)

        self.toolbar.addAction(pdf_action)

        self.toolbar.addAction(png_action)

    # Connect GUI signals
    def connect_signals(self):

        self.undeformed_checkbox.stateChanged.connect(
            self.update_display
        )

        self.deformed_checkbox.stateChanged.connect(
            self.update_display
        )

        self.node_checkbox.stateChanged.connect(
            self.update_display
        )

        self.member_checkbox.stateChanged.connect(
            self.update_display
        )

        self.time_dropdown.currentIndexChanged.connect(
            self.update_time
        )

        self.scale_slider.valueChanged.connect(
            self.update_scale
        )

        self.pdf_button.clicked.connect(
            lambda: self.export_plot("pdf")
        )

        self.png_button.clicked.connect(
            lambda: self.export_plot("png")
        )

    # Open an Excel workbook
    def open_excel_file(self):
        print("\n--- OPEN EXCEL FILE STARTED ---")

        filename, _ = QFileDialog.getOpenFileName(
            self,
            "Open Excel File",
            "",
            "Excel Files (*.xlsx *.xls)"
        )

        if not filename:
            print("No file selected.")
            return

        print("Selected file:", filename)

        try:
            print("Step 1: Loading Excel data...")
            self.frame_data.load_excel(filename)
            print("Step 1 successful!")

            print("Step 2: Passing data to plotter...")
            self.plotter.set_data(self.frame_data)
            print("Step 2 successful!")

            print("Step 3: Getting time steps...")
            time_steps = self.frame_data.get_time_steps()
            print("Time steps:", time_steps)

            print("Step 4: Updating dropdown...")

            self.time_dropdown.blockSignals(True)

            self.time_dropdown.clear()

            self.time_dropdown.addItems(
                [str(t) for t in time_steps]
            )

            self.time_dropdown.blockSignals(False)

            print("Step 4 successful!")

            if len(time_steps) > 0:
                self.update_time()

            print("--- EXCEL LOADING COMPLETE ---")

        except Exception as e:
            import traceback

            print("\n!!! EXCEL LOADING FAILED !!!")
            traceback.print_exc()

            QMessageBox.critical(
                self,
                "Excel Loading Error",
                str(e)
            )

    # Update selected time step
    # Update selected time step
    def update_time(self):

        time = self.time_dropdown.currentText()

        if time != "":
            try:
                self.plotter.current_time = float(time)

                print("Selected time:", self.plotter.current_time)

                self.plotter.update_plot()

            except Exception as e:
                import traceback
                traceback.print_exc()

                QMessageBox.critical(
                    self,
                    "Plot Update Error",
                    str(e)
                )

    # Update deformation scale
    def update_scale(self, value):

        scale = value / 10

        self.scale_label.setText(
            str(round(scale, 1))
        )

        self.plotter.deformation_scale = scale

        self.plotter.update_plot()

    # Update display checkboxes
    def update_display(self):

        self.plotter.show_undeformed = (
            self.undeformed_checkbox.isChecked()
        )

        self.plotter.show_deformed = (
            self.deformed_checkbox.isChecked()
        )

        self.plotter.show_node_labels = (
            self.node_checkbox.isChecked()
        )

        self.plotter.show_member_labels = (
            self.member_checkbox.isChecked()
        )

        self.plotter.update_plot()

    # Export graph as PNG or PDF
    def export_plot(self, file_type):

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Plot",
            f"frame_plot.{file_type}",
            f"{file_type.upper()} Files (*.{file_type})"
        )

        if filename == "":
            return

        if not filename.lower().endswith("." + file_type):

            filename += "." + file_type

        try:

            self.plotter.figure.savefig(
                filename,
                format=file_type,
                dpi=300,
                bbox_inches="tight"
            )

            QMessageBox.information(
                self,
                "Export Complete",
                "Plot saved successfully."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "Export Error",
                str(error)
            )

    # Display node information
    def list_nodes(self):

        if self.frame_data.nodes is None:

            QMessageBox.warning(
                self,
                "No Data",
                "Please load an Excel file first."
            )

            return

        text = self.frame_data.nodes.to_string(
            index=False
        )

        self.show_text_window("Node List", text)

    # Display member information
    def list_members(self):

        if self.frame_data.members is None:

            QMessageBox.warning(
                self,
                "No Data",
                "Please load an Excel file first."
            )

            return

        text = self.frame_data.members.to_string(
            index=False
        )

        self.show_text_window("Member List", text)

    # Create a simple window for displaying text
    def show_text_window(self, title, text):

        dialog = QDialog(self)

        dialog.setWindowTitle(title)

        dialog.resize(400, 400)

        layout = QVBoxLayout()

        text_box = QPlainTextEdit()

        text_box.setReadOnly(True)

        text_box.setPlainText(text)

        layout.addWidget(text_box)

        dialog.setLayout(layout)

        dialog.exec()

    # Show or hide toolbar
    def toggle_toolbar(self):

        self.toolbar.setVisible(
            not self.toolbar.isVisible()
        )

    # About application
    def show_about(self):

        QMessageBox.about(
            self,
            "About",
            "Frame Plotting Application\n"
            "CESG 505 Final Project\n"
            "Created using Python, PyQt6, and Matplotlib."
        )
