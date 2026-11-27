# frontend/gui.py

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QLineEdit, QPushButton, QVBoxLayout,
    QHBoxLayout, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView, QDialog,
    QFormLayout, QComboBox, QTextEdit, QFileDialog, QStackedWidget, QGroupBox,
    QRadioButton, QButtonGroup, QScrollArea, QMenu, QFrame
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QAction
import sys
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from backend import models
from functions import reports, utils
from collections import Counter


APP_STYLESHEET = """
QMainWindow, QWidget { background: #f6f8fb; color: #162033; font-family: "Segoe UI"; font-size: 10pt; }
QLabel { background: transparent; }
QFrame#sidebar { background: #102a43; border: none; }
QFrame#topbar { background: #ffffff; border-bottom: 1px solid #dce3ed; }
QFrame#loginCard, QFrame#metricCard { background: #ffffff; border: 1px solid #dce3ed; border-radius: 14px; }
QLineEdit, QTextEdit, QComboBox { background: #ffffff; border: 1px solid #bcc9d8; border-radius: 7px; padding: 8px 10px; selection-background-color: #0f766e; }
QLineEdit:focus, QTextEdit:focus, QComboBox:focus { border: 2px solid #0f766e; }
QPushButton { background: #e8eef5; color: #162033; border: 0; border-radius: 7px; font-weight: 600; padding: 8px 14px; min-height: 18px; }
QPushButton:hover { background: #dbe7f1; }
QPushButton:focus { outline: none; border: 2px solid #0f766e; }
QPushButton#primaryButton { background: #0f766e; color: #ffffff; }
QPushButton#primaryButton:hover { background: #0b625c; }
QPushButton#navButton { background: transparent; color: #d8e5f1; border-radius: 7px; padding: 10px 14px; text-align: left; }
QPushButton#navButton:hover { background: #1b4569; color: #ffffff; }
QPushButton#dangerButton { background: #b42318; color: #ffffff; }
QPushButton#dangerButton:hover { background: #8f1c13; }
QTableWidget { background: #ffffff; alternate-background-color: #f8fafc; border: 1px solid #dce3ed; border-radius: 8px; gridline-color: #e5eaf0; selection-background-color: #d7f2ee; selection-color: #162033; }
QTableWidget::item { padding: 7px; border-bottom: 1px solid #edf1f5; }
QHeaderView::section { background: #eef3f8; color: #34465a; border: none; border-bottom: 1px solid #dce3ed; padding: 9px; font-weight: 700; }
QDialog { background: #f6f8fb; }
QMessageBox QPushButton { min-width: 84px; }
"""


class CSISApp(QMainWindow):
    def __init__(self):
        super().__init__()

        # ======================================================
        # INITIAL SETUP
        # ======================================================
        self.setWindowTitle("Computer Setup Inventory System (CSIS)")
        self.resize(1200, 750)
        self.setStyleSheet(APP_STYLESHEET)

        # Data storage
        self.users, self.inventory, self.maintenance, self.assignments, self.logs = models.fetch_all_data()
        self.current_user = None
        self.current_name = "Unknown"
        self.current_user_id = None
        self.current_role = None

        # Initialize table attributes to None
        self.inventory_table = None
        self.maintenance_table = None
        self.logs_table = None
        self.manager_table = None

        # Auto-refresh timers
        self.inventory_timer = QTimer(self)
        self.maintenance_timer = QTimer(self)
        self.logs_timer = QTimer(self)

        # Central stacked widget to switch views
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Pages
        self.login_widget = QWidget()
        self.admin_widget = QWidget()
        self.manager_widget = QWidget()

        self.stack.addWidget(self.login_widget)
        self.stack.addWidget(self.admin_widget)
        self.stack.addWidget(self.manager_widget)

        # Build UI
        self.create_login_interface()

        # Show login
        self.stack.setCurrentWidget(self.login_widget)

    def create_login_interface(self):
        """Login window for Admin or Manager"""
        self._cancel_all_refresh_jobs()

        # Clear existing login widget completely
        if self.login_widget.layout():
            while self.login_widget.layout().count():
                item = self.login_widget.layout().takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            self.login_widget.layout().deleteLater()

        self.login_widget.setObjectName("loginShell")
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(24, 24, 24, 24)

        title = QLabel("Computer Setup Inventory System")
        title.setStyleSheet("font-size: 22pt; font-weight: 700; color: #102a43;")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        login_label = QLabel("Sign in to manage your equipment")
        login_label.setStyleSheet("font-size: 11pt; color: #52657a; margin-bottom: 10px;")
        layout.addWidget(login_label, alignment=Qt.AlignmentFlag.AlignCenter)

        form_widget = QWidget()
        form_layout = QVBoxLayout()

        username_label = QLabel("Username")
        username_label.setStyleSheet("font-weight: 600;")
        self.username_entry = QLineEdit()
        self.username_entry.setFixedWidth(300)
        self.username_entry.setPlaceholderText("Enter your username")

        password_label = QLabel("Password")
        password_label.setStyleSheet("font-weight: 600;")
        self.password_entry = QLineEdit()
        self.password_entry.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_entry.setFixedWidth(300)
        self.password_entry.setPlaceholderText("Enter your password")
        self.password_entry.returnPressed.connect(self.attempt_login)

        form_layout.addWidget(username_label)
        form_layout.addWidget(self.username_entry)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_entry)

        form_widget.setLayout(form_layout)
        layout.addWidget(form_widget, alignment=Qt.AlignmentFlag.AlignCenter)

        login_btn = QPushButton("Sign in")
        login_btn.setObjectName("primaryButton")
        login_btn.clicked.connect(self.attempt_login)
        login_btn.setFixedWidth(150)
        layout.addWidget(login_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        container = QFrame()
        container.setObjectName("loginCard")
        container.setLayout(layout)

        self.login_widget.setLayout(QVBoxLayout())
        self.login_widget.layout().addWidget(container)

    def attempt_login(self):
        username = self.username_entry.text().strip()
        password = self.password_entry.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Incomplete", "Please enter both username and password.")
            return

        try:
            user = models.authenticate_user(username, password)
        except Exception as exc:
            QMessageBox.critical(self, "Login Error", f"Could not authenticate with the database:\n{exc}")
            return

        if user:
            self.current_user_id = user["user_id"]
            self.current_name = user["name"]
            self.current_role = user["role"]

            models.log_activity(self.current_user_id, "Login", f"{self.current_name} logged in.")

            if self.current_role.lower() == "admin":
                self.create_admin_dashboard()
            else:
                self.create_manager_dashboard()
        else:
            QMessageBox.critical(self, "Login Failed", "Invalid username or password.")

    def create_admin_dashboard(self):
        self._cancel_all_refresh_jobs()

        self.stack.removeWidget(self.admin_widget)
        self.admin_widget.deleteLater()
        self.admin_widget = QWidget()
        layout = QHBoxLayout(self.admin_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(16, 22, 16, 18)
        brand = QLabel("CSIS")
        brand.setStyleSheet("color: white; font-size: 20pt; font-weight: 700;")
        sidebar_layout.addWidget(brand)
        system_label = QLabel("Computer Setup\nInventory System")
        system_label.setStyleSheet("color: #a8c0d8; font-size: 9pt; margin-bottom: 22px;")
        sidebar_layout.addWidget(system_label)

        navigation = [
            ("Overview", self.create_home_tab),
            ("Inventory", self.create_inventory_tab),
            ("Maintenance", self.create_maintenance_tab),
            ("Reports", self.create_reports_tab),
            ("Analytics", self.create_charts_tab),
            ("Activity", self.create_logs_tab),
        ]
        for label, handler in navigation:
            button = QPushButton(label)
            button.setObjectName("navButton")
            button.clicked.connect(handler)
            sidebar_layout.addWidget(button)
        sidebar_layout.addStretch()
        signed_in = QLabel(f"Signed in as\n{self.current_name}")
        signed_in.setStyleSheet("color: #a8c0d8; font-size: 9pt; padding: 8px 4px;")
        sidebar_layout.addWidget(signed_in)
        logout_btn = QPushButton("Sign out")
        logout_btn.setObjectName("dangerButton")
        logout_btn.clicked.connect(self.logout_user)
        sidebar_layout.addWidget(logout_btn)
        layout.addWidget(sidebar)

        workspace = QWidget()
        workspace_layout = QVBoxLayout(workspace)
        workspace_layout.setContentsMargins(28, 22, 28, 28)
        workspace_layout.setSpacing(18)
        topbar = QFrame()
        topbar.setObjectName("topbar")
        topbar_layout = QHBoxLayout(topbar)
        topbar_layout.setContentsMargins(0, 0, 0, 12)
        heading = QLabel("Workspace")
        heading.setStyleSheet("font-size: 16pt; font-weight: 700; color: #102a43;")
        topbar_layout.addWidget(heading)
        topbar_layout.addStretch()
        role_label = QLabel("Administrator")
        role_label.setStyleSheet("color: #52657a; font-weight: 600;")
        topbar_layout.addWidget(role_label)
        workspace_layout.addWidget(topbar)
        self.content_frame = QStackedWidget()
        workspace_layout.addWidget(self.content_frame)
        layout.addWidget(workspace)
        self.stack.addWidget(self.admin_widget)
        self.stack.setCurrentWidget(self.admin_widget)

        self.create_home_tab()

    def create_manager_dashboard(self):
        self._cancel_all_refresh_jobs()

        self.stack.removeWidget(self.manager_widget)
        self.manager_widget.deleteLater()
        self.manager_widget = QWidget()
        layout = QVBoxLayout()

        # Header
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #1e3a5f;")
        header_frame.setFixedHeight(60)
        header_layout = QHBoxLayout()

        title_label = QLabel("Inventory Manager Panel")
        title_label.setStyleSheet("color: white; font-size: 18pt; font-weight: bold;")
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        welcome_label = QLabel(f"Welcome, {self.current_name}")
        welcome_label.setStyleSheet("color: white; font-size: 12pt;")
        header_layout.addWidget(welcome_label)

        logout_btn = QPushButton("Logout")
        logout_btn.setStyleSheet("background-color: #dc2626; color: white; font-weight: bold; padding: 5px 15px;")
        logout_btn.clicked.connect(self.logout_user)
        header_layout.addWidget(logout_btn)

        header_frame.setLayout(header_layout)
        layout.addWidget(header_frame)

        # Content
        self.manager_content_frame = QWidget()
        layout.addWidget(self.manager_content_frame)

        self.manager_widget.setLayout(layout)
        self.stack.addWidget(self.manager_widget)
        self.stack.setCurrentWidget(self.manager_widget)

        self.create_manager_inventory_view()

    def create_manager_inventory_view(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)

        # Statistics Bar
        conn = models.mydatabase()
        total = available = assigned = maintenance = 0
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as total FROM inventory WHERE status != 'Damaged Device'")
            total = cursor.fetchone()['total']
            cursor.execute("SELECT COUNT(*) as available FROM inventory WHERE status = 'Available'")
            available = cursor.fetchone()['available']
            cursor.execute("SELECT COUNT(*) as assigned FROM inventory WHERE status = 'Assigned'")
            assigned = cursor.fetchone()['assigned']
            cursor.execute("SELECT COUNT(*) as maintenance FROM inventory WHERE status = 'Under Maintenance'")
            maintenance = cursor.fetchone()['maintenance']
            cursor.close()
            conn.close()

        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: white; border: 1px solid #ccc;")
        stats_layout = QVBoxLayout()

        self.manager_stats_label = QLabel(f"Available: {available} | Assigned: {assigned} | Maintenance: {maintenance}")
        self.manager_stats_label.setStyleSheet("font-size: 14pt; font-weight: bold; color: #1e3a5f; padding: 15px;")
        stats_layout.addWidget(self.manager_stats_label, alignment=Qt.AlignmentFlag.AlignCenter)

        stats_frame.setLayout(stats_layout)
        layout.addWidget(stats_frame)

        # Action Buttons
        button_frame = QFrame()
        button_frame.setStyleSheet("background-color: white; border: 1px solid #ccc;")
        button_layout = QHBoxLayout()

        search_label = QLabel("Quick Search:")
        search_label.setStyleSheet("font-weight: bold;")
        button_layout.addWidget(search_label)

        self.manager_search_entry = QLineEdit()
        self.manager_search_entry.setFixedWidth(300)
        self.manager_search_entry.textChanged.connect(self.perform_manager_search)
        button_layout.addWidget(self.manager_search_entry)

        button_layout.addStretch()

        add_btn = QPushButton("Add Device")
        add_btn.setStyleSheet("background-color: #16a34a; color: white; font-weight: bold; padding: 5px 15px;")
        add_btn.clicked.connect(self.add_device_popup_manager)
        button_layout.addWidget(add_btn)

        assign_btn = QPushButton("Quick Assign")
        assign_btn.setStyleSheet("background-color: #2563eb; color: white; font-weight: bold; padding: 5px 15px;")
        assign_btn.clicked.connect(self.quick_assign_device)
        button_layout.addWidget(assign_btn)

        status_btn = QPushButton("Status Update")
        status_btn.setStyleSheet("background-color: #ea580c; color: white; font-weight: bold; padding: 5px 15px;")
        status_btn.clicked.connect(self.status_update_dialog)
        button_layout.addWidget(status_btn)

        usage_btn = QPushButton("Record Usage")
        usage_btn.setStyleSheet("background-color: #9333ea; color: white; font-weight: bold; padding: 5px 15px;")
        usage_btn.clicked.connect(self.record_usage_dialog)
        button_layout.addWidget(usage_btn)

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setStyleSheet("background-color: #0891b2; color: white; font-weight: bold; padding: 5px 15px;")
        refresh_btn.clicked.connect(self.refresh_manager_inventory)
        button_layout.addWidget(refresh_btn)

        button_frame.setLayout(button_layout)
        layout.addWidget(button_frame)

        # Inventory Table
        table_frame = QFrame()
        table_frame.setStyleSheet("background-color: white; border: 1px solid #ccc;")
        table_layout = QVBoxLayout()

        self.manager_table = QTableWidget()
        self.manager_table.setColumnCount(6)
        self.manager_table.setHorizontalHeaderLabels(["Device ID", "Type", "Brand", "Model", "Status", "Assigned To"])
        self.manager_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.manager_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.manager_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.manager_table.doubleClicked.connect(self.view_device_details_manager)

        self.manager_table.verticalHeader().setDefaultSectionSize(35)  # Set default row height
        self.manager_table.verticalHeader().setVisible(False)  # Hide row numbers
        self.manager_table.setAlternatingRowColors(True)  # Better readability
        self.manager_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #d0d0d0;
                background-color: white;
            }
            QTableWidget::item {
                padding: 5px;
                border-bottom: 1px solid #e0e0e0;
            }
            QTableWidget::item:selected {
                background-color: #0078d4;
                color: white;
            }
        """)

        table_layout.addWidget(self.manager_table)
        table_frame.setLayout(table_layout)
        layout.addWidget(table_frame)

        self.manager_content_frame.setLayout(layout)

        self.refresh_manager_inventory()

    def add_device_popup_manager(self):
        dlg = AddDeviceDialog(self, title="Add New Device")
        if dlg.exec() == QDialog.DialogCode.Accepted:
            vals = dlg.get_values()
            try:
                conn = models.mydatabase()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO inventory
                        (type, brand, model, serial_number, processor, ram, storage, status, cost,
                         assigned_to, location, purchase_date, warranty_expiry, notes)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        vals['type'], vals['brand'], vals['model'], vals['serial_number'],
                        vals['processor'], vals['ram'], vals['storage'], vals['status'],
                        vals['cost'], None, vals['location'], vals['purchase_date'],
                        vals['warranty_expiry'], vals['notes']
                    ))
                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Add Device", f"Added new device")
                QMessageBox.information(self, "Success", "Device added successfully!")
                self.refresh_manager_inventory()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add device:\n{e}")

    def refresh_manager_inventory(self):
        try:
            # Import pymysql at the top if not already
            import pymysql.cursors

            conn = models.mydatabase()
            if conn:
                # Use regular cursor for tuple results
                cursor = conn.cursor(pymysql.cursors.Cursor)
                cursor.execute("""
                    SELECT device_id, type, brand, model, status, 
                           COALESCE(assigned_to, '') as assigned_to
                    FROM inventory
                    WHERE status != 'Damaged Device'
                    ORDER BY device_id ASC
                """)
                data = cursor.fetchall()

                # Update stats
                cursor.execute("SELECT COUNT(*) FROM inventory WHERE status = 'Available'")
                available = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM inventory WHERE status = 'Assigned'")
                assigned = cursor.fetchone()[0]
                cursor.execute("SELECT COUNT(*) FROM inventory WHERE status = 'Under Maintenance'")
                maintenance = cursor.fetchone()[0]

                cursor.close()
                conn.close()

                # Clear and populate table
                self.manager_table.setRowCount(0)

                print(f"Manager table: Fetched {len(data)} records")  # Debug

                for row_data in data:
                    r = self.manager_table.rowCount()
                    self.manager_table.insertRow(r)

                    if isinstance(row_data, (list, tuple)):
                        for c, val in enumerate(row_data):
                            item = QTableWidgetItem(str(val) if val else "")
                            self.manager_table.setItem(r, c, item)
                    else:
                        print(f"Unexpected manager data type: {type(row_data)}")

                # Update stats label
                self.manager_stats_label.setText(
                    f"Available: {available} | Assigned: {assigned} | Maintenance: {maintenance}")

                QMessageBox.information(self, "Refreshed", "Inventory data has been refreshed successfully!")

        except Exception as e:
            print(f"Error refreshing manager inventory: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error", f"Failed to refresh inventory:\n{e}")

    def perform_manager_search(self):
        query = self.manager_search_entry.text().strip().lower()
        for r in range(self.manager_table.rowCount()):
            match = False
            for c in range(self.manager_table.columnCount()):
                item = self.manager_table.item(r, c)
                if item and query in item.text().lower():
                    match = True
                    break
            self.manager_table.setRowHidden(r, not match)

    def status_update_dialog(self):
        selected = self.manager_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a device.")
            return

        row = self.manager_table.currentRow()
        device_id = self.manager_table.item(row, 0).text()
        current_status = self.manager_table.item(row, 4).text()

        dlg = StatusDialog(self, device_id=device_id, current_status=current_status)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            new_status = dlg.get_status()
            try:
                conn = models.mydatabase()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE inventory SET status = %s WHERE device_id = %s", (new_status, device_id))
                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Status Update",
                                    f"Changed device {device_id} status to {new_status}")
                QMessageBox.information(self, "Success", f"Device {device_id} status updated to {new_status}!")
                self.refresh_manager_inventory()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update status:\n{e}")

    def quick_assign_device(self):
        selected = self.manager_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a device to assign.")
            return

        row = self.manager_table.currentRow()
        device_id = self.manager_table.item(row, 0).text()

        dlg = AssignDialog(self, device_id=device_id)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            assigned_to, location = dlg.get_values()

            if not assigned_to:
                QMessageBox.warning(self, "Missing Info", "Please enter a name.")
                return

            try:
                conn = models.mydatabase()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE inventory 
                        SET status = 'Assigned', assigned_to = %s, location = %s
                        WHERE device_id = %s
                    """, (assigned_to, location, device_id))
                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Quick Assign",
                                    f"Assigned device {device_id} to {assigned_to}")
                QMessageBox.information(self, "Success", f"Device {device_id} assigned to {assigned_to}!")
                self.refresh_manager_inventory()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to assign device:\n{e}")

    def record_usage_dialog(self):
        selected = self.manager_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a device.")
            return

        row = self.manager_table.currentRow()
        device_id = self.manager_table.item(row, 0).text()

        dlg = UsageDialog(self, device_id=device_id)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            hours, purpose = dlg.get_values()
            try:
                usage_hours = float(hours)
                if usage_hours <= 0:
                    raise ValueError
                models.log_device_usage(device_id, self.current_user_id, usage_hours, purpose)
                models.log_activity(self.current_user_id, "Record Usage",
                                    f"Recorded {hours} hours for device {device_id}")
                QMessageBox.information(self, "Success", f"Usage recorded: {hours} hours!")
                self.refresh_manager_inventory()
            except ValueError:
                QMessageBox.critical(self, "Invalid Input", "Please enter a valid number for hours.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to record usage:\n{e}")

    def view_device_details_manager(self):
        selected = self.manager_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a device to view.")
            return

        row = self.manager_table.currentRow()
        device_id = self.manager_table.item(row, 0).text()

        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM inventory WHERE device_id = %s", (device_id,))
            device = cursor.fetchone()
            cursor.close()
            conn.close()

            if not device:
                QMessageBox.critical(self, "Error", "Device not found.")
                return

            dlg = DeviceDetailDialog(self, device)
            dlg.exec()

    # ========== ADMIN PANEL METHODS ==========
    def _cancel_all_refresh_jobs(self):
        """Cancel all auto-refresh timers"""
        try:
            if hasattr(self, 'inventory_timer') and self.inventory_timer.isActive():
                self.inventory_timer.stop()
                print("✓ Stopped inventory timer")
        except:
            pass

        try:
            if hasattr(self, 'maintenance_timer') and self.maintenance_timer.isActive():
                self.maintenance_timer.stop()
                print("✓ Stopped maintenance timer")
        except:
            pass

        try:
            if hasattr(self, 'logs_timer') and self.logs_timer.isActive():
                self.logs_timer.stop()
                print("✓ Stopped logs timer")
        except:
            pass

        # Disconnect timer signals to prevent crashes
        try:
            if hasattr(self, 'logs_timer'):
                self.logs_timer.timeout.disconnect()
        except:
            pass

    def create_home_tab(self):
        """Home tab with system overview"""
        page = QWidget()
        layout = QVBoxLayout()

        # Refresh data
        self.users, self.inventory, self.maintenance, self.assignments, self.logs = models.fetch_all_data()

        total_devices = len(self.inventory)
        total_users = len(self.users)
        total_maintenance = sum(1 for d in self.inventory if str(d.get("status", "")).lower() == "under maintenance")
        archived = sum(1 for d in self.inventory if str(d.get("status", "")).lower() == "damaged device")

        # Cards frame
        cards_frame = QWidget()
        cards_layout = QHBoxLayout()

        def make_card(title, value):
            card = QFrame()
            card.setObjectName("metricCard")
            card_layout = QVBoxLayout()
            title_label = QLabel(title)
            title_label.setStyleSheet("font-weight: 600; font-size: 10pt; color: #52657a;")
            value_label = QLabel(str(value))
            value_label.setStyleSheet("font-size: 22pt; font-weight: 700; color: #102a43;")
            card_layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(value_label, alignment=Qt.AlignmentFlag.AlignCenter)
            card.setLayout(card_layout)
            return card

        cards_layout.addWidget(make_card("Total Devices", total_devices))
        cards_layout.addWidget(make_card("Registered Users", total_users))
        cards_layout.addWidget(make_card("Under Maintenance", total_maintenance))
        cards_layout.addWidget(make_card("Archived (Damaged)", archived))

        cards_frame.setLayout(cards_layout)
        layout.addWidget(cards_frame)

        # Overview text
        title = QLabel("Inventory overview")
        title.setStyleSheet("font-size: 18pt; font-weight: 700; color: #102a43;")
        layout.addWidget(title)

        overview = QTextEdit()
        overview.setReadOnly(True)
        overview_text = (
            f"Total Devices: {total_devices}\n"
            f"Registered Users: {total_users}\n"
            f"Devices Under Maintenance: {total_maintenance}\n"
            f"Archived Devices: {archived}\n"
        )
        overview.setText(overview_text + "\nUse Inventory to add, update, and archive devices.")
        layout.addWidget(overview)

        page.setLayout(layout)

        # Clear content frame and add new page
        while self.content_frame.count():
            widget = self.content_frame.widget(0)
            self.content_frame.removeWidget(widget)
            widget.deleteLater()

        self.content_frame.addWidget(page)
        self.content_frame.setCurrentWidget(page)

    def create_inventory_tab(self):
        """Inventory management tab"""
        page = QWidget()
        layout = QVBoxLayout()

        header = QLabel("Inventory Management")
        header.setStyleSheet("font-size: 16pt; font-weight: bold;")
        layout.addWidget(header)

        # Search controls
        search_frame = QWidget()
        search_layout = QHBoxLayout()

        search_label = QLabel("Search:")
        search_label.setStyleSheet("font-weight: bold;")
        search_layout.addWidget(search_label)

        self.search_entry = QLineEdit()
        self.search_entry.setFixedWidth(400)
        search_layout.addWidget(self.search_entry)

        search_btn = QPushButton("🔍 Search")
        search_btn.setStyleSheet("background-color: #2b6cb0; color: white; font-weight: bold;")
        search_btn.clicked.connect(self.perform_inventory_search)
        search_layout.addWidget(search_btn)

        reset_btn = QPushButton("🔄 Reset")
        reset_btn.setStyleSheet("background-color: #718096; color: white; font-weight: bold;")
        reset_btn.clicked.connect(self.reset_inventory_search)
        search_layout.addWidget(reset_btn)

        add_btn = QPushButton("+ Add Device")
        add_btn.setStyleSheet("background-color: #2563eb; color: white; font-weight: bold;")
        add_btn.clicked.connect(self.add_device_popup)
        search_layout.addWidget(add_btn)

        search_layout.addStretch()
        search_frame.setLayout(search_layout)
        layout.addWidget(search_frame)

        # Inventory table
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(14)
        headers = [
            "Device ID", "Type", "Brand", "Model", "Processor", "RAM", "Storage",
            "Status", "Cost", "Assigned To", "Location", "Purchase Date",
            "Warranty Expiry", "Notes"
        ]
        self.inventory_table.setHorizontalHeaderLabels(headers)
        self.inventory_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.inventory_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.inventory_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.inventory_table.doubleClicked.connect(self.edit_selected)
        self.inventory_table.verticalHeader().setDefaultSectionSize(35)
        self.inventory_table.verticalHeader().setVisible(False)
        self.inventory_table.setAlternatingRowColors(True)

        # Context menu
        self.inventory_table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.inventory_table.customContextMenuRequested.connect(self.show_inventory_context_menu)

        layout.addWidget(self.inventory_table)

        # Bottom buttons
        btn_frame = QWidget()
        btn_layout = QHBoxLayout()

        add_btn2 = QPushButton("Add Device")
        add_btn2.setStyleSheet("background-color: #3182ce; color: white; font-weight: bold;")
        add_btn2.clicked.connect(self.add_device_popup)
        btn_layout.addWidget(add_btn2)

        export_btn = QPushButton("Export Inventory")
        export_btn.setStyleSheet("background-color: #4a5568; color: white; font-weight: bold;")
        export_btn.clicked.connect(lambda: utils.export_inventory(self.inventory, parent=self))
        btn_layout.addWidget(export_btn)

        refresh_btn = QPushButton("🔁 Refresh Now")
        refresh_btn.setStyleSheet("background-color: #2b6cb0; color: white; font-weight: bold;")
        refresh_btn.clicked.connect(self.refresh_inventory)
        btn_layout.addWidget(refresh_btn)

        btn_layout.addStretch()
        btn_frame.setLayout(btn_layout)
        layout.addWidget(btn_frame)

        page.setLayout(layout)

        # Clear content frame and add new page
        while self.content_frame.count():
            widget = self.content_frame.widget(0)
            self.content_frame.removeWidget(widget)
            widget.deleteLater()

        self.content_frame.addWidget(page)
        self.content_frame.setCurrentWidget(page)

        self.refresh_inventory()

    def show_inventory_context_menu(self, position):
        """Show right-click context menu for inventory table"""
        menu = QMenu()
        view_action = QAction("View Device", self)
        view_action.triggered.connect(self.view_selected)
        edit_action = QAction("Edit Device", self)
        edit_action.triggered.connect(self.edit_selected)
        archive_action = QAction("Archive Device", self)
        archive_action.triggered.connect(self.archive_selected)

        menu.addAction(view_action)
        menu.addAction(edit_action)
        menu.addAction(archive_action)

        menu.exec(self.inventory_table.viewport().mapToGlobal(position))

    def perform_inventory_search(self):
        """Search inventory table"""
        query = self.search_entry.text().strip().lower()
        for r in range(self.inventory_table.rowCount()):
            match = False
            for c in range(self.inventory_table.columnCount()):
                item = self.inventory_table.item(r, c)
                if item and query in item.text().lower():
                    match = True
                    break
            self.inventory_table.setRowHidden(r, not match)

    def reset_inventory_search(self):
        """Reset search and refresh inventory"""
        self.search_entry.clear()
        self.refresh_inventory()

    def refresh_inventory(self):
        """Refresh inventory table data"""
        try:
            if not self.inventory_table:
                return

            data = models.fetch_inventory()
            self.inventory_table.setRowCount(0)

            for row_data in data:
                r = self.inventory_table.rowCount()
                self.inventory_table.insertRow(r)

                # Extract values in correct order if row_data is a tuple
                if isinstance(row_data, (list, tuple)):
                    for c, val in enumerate(row_data):
                        self.inventory_table.setItem(r, c, QTableWidgetItem(str(val) if val else ""))
                else:
                    # If it's a dict, extract values manually
                    print(f"Unexpected data type: {type(row_data)}")

        except Exception as e:
            print("Error refreshing inventory:", e)
            import traceback
            traceback.print_exc()

    def view_selected(self):
        """View device details in read-only dialog"""
        if not self.inventory_table:
            QMessageBox.warning(self, "Error", "Inventory table not available.")
            return

        selected = self.inventory_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a device to view.")
            return

        row = self.inventory_table.currentRow()
        device_id = self.inventory_table.item(row, 0).text()

        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM inventory WHERE device_id = %s", (device_id,))
            device = cursor.fetchone()
            cursor.close()
            conn.close()

            if device:
                dlg = ViewDeviceDialog(self, device)
                dlg.exec()
            else:
                QMessageBox.critical(self, "Error", "Device not found.")

    def edit_selected(self):
        """Edit selected device"""
        if not self.inventory_table:
            QMessageBox.warning(self, "Error", "Inventory table not available.")
            return

        selected = self.inventory_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a device to edit.")
            return

        row = self.inventory_table.currentRow()
        device_id = self.inventory_table.item(row, 0).text()

        conn = models.mydatabase()
        device = None
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM inventory WHERE device_id = %s", (device_id,))
            device = cursor.fetchone()
            cursor.close()
            conn.close()

        if not device:
            QMessageBox.critical(self, "Error", "Device not found.")
            return

        dlg = EditDeviceDialog(self, device_id=device_id, device=device)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            vals = dlg.get_values()
            try:
                conn = models.mydatabase()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE inventory
                        SET type=%s, brand=%s, model=%s, serial_number=%s, processor=%s, ram=%s, storage=%s,
                            status=%s, cost=%s, assigned_to=%s, location=%s,
                            purchase_date=%s, warranty_expiry=%s, notes=%s
                        WHERE device_id=%s
                    """, (
                        vals['type'], vals['brand'], vals['model'], vals['serial_number'],
                        vals['processor'], vals['ram'], vals['storage'], vals['status'],
                        vals['cost'], vals['assigned_to'], vals['location'], vals['purchase_date'],
                        vals['warranty_expiry'], vals['notes'], device_id
                    ))
                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Edit Device", f"Edited device ID {device_id}")
                QMessageBox.information(self, "Success", f"Device {device_id} updated successfully!")
                self.refresh_inventory()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to save changes:\n{e}")

    def archive_selected(self):
        """Archive (mark as damaged) selected device"""
        if not self.inventory_table:
            QMessageBox.warning(self, "Error", "Inventory table not available.")
            return

        selected = self.inventory_table.selectedItems()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a device to archive.")
            return

        row = self.inventory_table.currentRow()
        device_id = self.inventory_table.item(row, 0).text()

        reply = QMessageBox.question(self, "Confirm Archive",
                                     f"Are you sure you want to mark device ID {device_id} as Damaged?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            conn = models.mydatabase()
            if conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE inventory SET status = 'Damaged Device' WHERE device_id = %s", (device_id,))
                conn.commit()
                cursor.close()
                conn.close()

            models.log_activity(self.current_user_id, "Archive Device", f"Archived (Damaged) device ID {device_id}")
            QMessageBox.information(self, "Archived", f"Device ID {device_id} successfully marked as Damaged.")
            self.refresh_inventory()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to archive device:\n{e}")

    def add_device_popup(self):
        """Add new device dialog"""
        dlg = AddDeviceDialog(self, title="Add New Device")
        if dlg.exec() == QDialog.DialogCode.Accepted:
            vals = dlg.get_values()
            try:
                conn = models.mydatabase()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO inventory
                        (type, brand, model, serial_number, processor, ram, storage, status, cost,
                         assigned_to, location, purchase_date, warranty_expiry, notes)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        vals['type'], vals['brand'], vals['model'], vals['serial_number'],
                        vals['processor'], vals['ram'], vals['storage'], vals['status'],
                        vals['cost'], None, vals['location'], vals['purchase_date'],
                        vals['warranty_expiry'], vals['notes']
                    ))
                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Add Device",
                                    f"Added {vals['type']} - {vals['brand']} {vals['model']}")
                QMessageBox.information(self, "Success", "New device added successfully!")
                self.refresh_inventory()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add device:\n{e}")

    def create_maintenance_tab(self):
        """Maintenance records tab"""
        page = QWidget()
        layout = QVBoxLayout()

        # Header with refresh button
        header_frame = QWidget()
        header_layout = QHBoxLayout()

        header_label = QLabel("🧰 Maintenance Records")
        header_label.setStyleSheet("font-size: 14pt; font-weight: bold;")
        header_layout.addWidget(header_label)

        header_layout.addStretch()

        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setStyleSheet("background-color: #0891b2; color: white; font-weight: bold; padding: 5px 15px;")
        refresh_btn.clicked.connect(self.refresh_maintenance_now)
        header_layout.addWidget(refresh_btn)

        header_frame.setLayout(header_layout)
        layout.addWidget(header_frame)

        # Maintenance table
        self.maintenance_table = QTableWidget()
        self.maintenance_table.setColumnCount(11)
        headers = ("ID", "Type", "Brand", "Model", "Processor", "RAM", "Storage",
                   "Location", "Notes", "Status", "Assigned To")
        self.maintenance_table.setHorizontalHeaderLabels(headers)
        self.maintenance_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.maintenance_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.maintenance_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.maintenance_table.verticalHeader().setDefaultSectionSize(35)
        self.maintenance_table.verticalHeader().setVisible(False)
        self.maintenance_table.setAlternatingRowColors(True)

        layout.addWidget(self.maintenance_table)

        page.setLayout(layout)

        # Clear content frame and add new page
        while self.content_frame.count():
            widget = self.content_frame.widget(0)
            self.content_frame.removeWidget(widget)
            widget.deleteLater()

        self.content_frame.addWidget(page)
        self.content_frame.setCurrentWidget(page)

        self.load_maintenance_data()

    def refresh_maintenance_now(self):
        """Manual refresh for maintenance data"""
        try:
            self.load_maintenance_data()
            QMessageBox.information(self, "Refreshed", "Maintenance data refreshed successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to refresh:\n{e}")

    def load_maintenance_data(self):
        """Load maintenance records"""
        try:
            if not self.maintenance_table:
                return

            # Use the models.fetch_maintenance() function instead
            data = models.fetch_maintenance()

            self.maintenance_table.setRowCount(0)

            for row_data in data:
                r = self.maintenance_table.rowCount()
                self.maintenance_table.insertRow(r)

                # Handle tuple/list data
                if isinstance(row_data, (list, tuple)):
                    for c, val in enumerate(row_data):
                        self.maintenance_table.setItem(r, c, QTableWidgetItem(str(val) if val else ""))
                else:
                    print(f"Unexpected maintenance data type: {type(row_data)}")

            if not data:
                QMessageBox.information(self, "No Data", "No devices are currently under maintenance.")

            print(f"Loaded {len(data)} maintenance records into table")

        except Exception as e:
            print("Error loading maintenance data:", e)
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Database Error", f"Failed to load maintenance records:\n{e}")

    def create_reports_tab(self):
        """Reports generation tab"""
        page = QWidget()
        layout = QHBoxLayout()

        # Button panel
        btn_panel = QWidget()
        btn_layout = QVBoxLayout()

        inv_btn = QPushButton("Inventory Report")
        inv_btn.setStyleSheet("background-color: #3182ce; color: white; font-weight: bold;")
        inv_btn.clicked.connect(lambda: self.show_report(
            lambda: reports.generate_inventory_report(self.inventory, self.current_name)))
        btn_layout.addWidget(inv_btn)

        maint_btn = QPushButton("Maintenance Report")
        maint_btn.setStyleSheet("background-color: #2f855a; color: white; font-weight: bold;")
        maint_btn.clicked.connect(lambda: self.show_report(
            lambda: reports.generate_maintenance_report(self.maintenance, self.current_name)))
        btn_layout.addWidget(maint_btn)

        cost_btn = QPushButton("Cost Report")
        cost_btn.setStyleSheet("background-color: #d69e2e; color: white; font-weight: bold;")
        cost_btn.clicked.connect(lambda: self.show_report(
            lambda: reports.generate_cost_report(self.inventory, self.maintenance, self.current_name)))
        btn_layout.addWidget(cost_btn)

        decision_btn = QPushButton("Decision Report")
        decision_btn.setStyleSheet("background-color: #805ad5; color: white; font-weight: bold;")
        decision_btn.clicked.connect(lambda: self.show_report(
            lambda: reports.generate_decision_report(self.inventory, self.maintenance, self.current_name)))
        btn_layout.addWidget(decision_btn)

        summary_btn = QPushButton("Summary Report")
        summary_btn.setStyleSheet("background-color: #4a5568; color: white; font-weight: bold;")
        summary_btn.clicked.connect(lambda: self.show_report(
            lambda: reports.generate_summary_report(self.inventory, self.maintenance, self.assignments,
                                                    self.current_name)))
        btn_layout.addWidget(summary_btn)

        usage_btn = QPushButton("Usage Frequency Report")
        usage_btn.setStyleSheet("background-color: #6366f1; color: white; font-weight: bold;")
        usage_btn.clicked.connect(lambda: self.show_report(
            lambda: reports.generate_usage_report(self.inventory, self.maintenance, self.assignments,
                                                  self.current_name)))
        btn_layout.addWidget(usage_btn)

        save_btn = QPushButton("💾 Save Report")
        save_btn.setStyleSheet("background-color: #2b6cb0; color: white; font-weight: bold;")
        save_btn.clicked.connect(self.save_report)
        btn_layout.addWidget(save_btn)

        btn_layout.addStretch()
        btn_panel.setLayout(btn_layout)
        layout.addWidget(btn_panel)

        # Report text area
        self.report_text = QTextEdit()
        self.report_text.setReadOnly(True)
        self.report_text.setStyleSheet("font-family: 'Consolas', monospace;")
        layout.addWidget(self.report_text)

        page.setLayout(layout)

        # Clear content frame and add new page
        while self.content_frame.count():
            widget = self.content_frame.widget(0)
            self.content_frame.removeWidget(widget)
            widget.deleteLater()

        self.content_frame.addWidget(page)
        self.content_frame.setCurrentWidget(page)

    def show_report(self, report_func):
        """Generate and display report"""
        self.report_text.clear()
        try:
            # Refresh data
            self.users, self.inventory, self.maintenance, self.assignments, self.logs = models.fetch_all_data()
            report = report_func()
            self.report_text.setPlainText(report)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate report:\n{e}")

    def save_report(self):
        """Save report to file"""
        content = self.report_text.toPlainText()
        if not content.strip():
            QMessageBox.warning(self, "Empty", "Nothing to save.")
            return
        utils.save_report_to_file(content, parent=self)

    def create_logs_tab(self):
        """Activity logs tab"""
        # Stop any existing timer first
        if hasattr(self, 'logs_timer') and self.logs_timer.isActive():
            self.logs_timer.stop()
            try:
                self.logs_timer.timeout.disconnect()
            except:
                pass

        page = QWidget()
        layout = QVBoxLayout()

        header = QLabel("📜 Activity Logs")
        header.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(header)

        self.logs_table = QTableWidget()
        self.logs_table.setColumnCount(5)
        self.logs_table.setHorizontalHeaderLabels(["ID", "User ID", "Action", "Details", "Timestamp"])
        self.logs_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.logs_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.logs_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self.logs_table.verticalHeader().setDefaultSectionSize(35)
        self.logs_table.verticalHeader().setVisible(False)
        self.logs_table.setAlternatingRowColors(True)

        layout.addWidget(self.logs_table)

        page.setLayout(layout)

        # Clear content frame and add new page
        while self.content_frame.count():
            widget = self.content_frame.widget(0)
            self.content_frame.removeWidget(widget)
            widget.deleteLater()

        self.content_frame.addWidget(page)
        self.content_frame.setCurrentWidget(page)

        # Load data once
        self.load_logs_data()

        # Start auto-refresh with new connection
        self.logs_timer.timeout.connect(self.load_logs_data)
        self.logs_timer.start(5000)
        print("✓ Logs timer started")

    def load_logs_data(self):
        """Load activity logs"""
        try:
            if not self.logs_table:
                return

            logs = models.fetch_logs()
            self.logs_table.setRowCount(0)

            for log_data in logs:
                r = self.logs_table.rowCount()
                self.logs_table.insertRow(r)

                # Handle tuple/list data
                if isinstance(log_data, (list, tuple)):
                    for c, val in enumerate(log_data):
                        self.logs_table.setItem(r, c, QTableWidgetItem(str(val) if val else ""))
                else:
                    print(f"Unexpected log data type: {type(log_data)}")

        except Exception as e:
            print("Error in load_logs:", e)
            import traceback
            traceback.print_exc()

    def create_charts_tab(self):
        """Charts and visual analysis tab"""
        page = QWidget()
        layout = QVBoxLayout()

        header = QLabel("📈 Visual Data Analysis")
        header.setStyleSheet("font-size: 16pt; font-weight: bold;")
        layout.addWidget(header)

        # Button controls
        btn_frame = QWidget()
        btn_layout = QHBoxLayout()

        status_btn = QPushButton("Device Status Chart")
        status_btn.setStyleSheet("background-color: #3182ce; color: white; font-weight: bold;")
        status_btn.clicked.connect(self.show_status_chart)
        btn_layout.addWidget(status_btn)

        type_btn = QPushButton("Device Types Chart")
        type_btn.setStyleSheet("background-color: #2f855a; color: white; font-weight: bold;")
        type_btn.clicked.connect(self.show_type_chart)
        btn_layout.addWidget(type_btn)

        location_btn = QPushButton("Devices by Location")
        location_btn.setStyleSheet("background-color: #d69e2e; color: white; font-weight: bold;")
        location_btn.clicked.connect(self.show_location_chart)
        btn_layout.addWidget(location_btn)

        cost_btn = QPushButton("Cost Distribution")
        cost_btn.setStyleSheet("background-color: #805ad5; color: white; font-weight: bold;")
        cost_btn.clicked.connect(self.show_cost_chart)
        btn_layout.addWidget(cost_btn)

        btn_frame.setLayout(btn_layout)
        layout.addWidget(btn_frame)

        page.setLayout(layout)

        # Clear content frame and add new page
        while self.content_frame.count():
            widget = self.content_frame.widget(0)
            self.content_frame.removeWidget(widget)
            widget.deleteLater()

        self.content_frame.addWidget(page)
        self.content_frame.setCurrentWidget(page)

    def show_status_chart(self):
        """Show device status distribution chart"""
        models.log_activity(self.current_user_id, "View Chart", "Opened Device Status Chart")
        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT status FROM inventory")
            statuses = [row["status"] for row in cursor.fetchall()]
            cursor.close()
            conn.close()

            if not statuses:
                QMessageBox.information(self, "No Data", "No device status data available.")
                return

            counts = Counter(statuses)
            plt.figure(figsize=(8, 6))
            plt.bar(counts.keys(), counts.values(), color='#3182ce')
            plt.title("Device Status Distribution", fontsize=14, fontweight='bold')
            plt.xlabel("Status")
            plt.ylabel("Count")
            plt.xticks(rotation=15)
            plt.tight_layout()
            plt.show()

    def show_type_chart(self):
        """Show device type distribution chart"""
        models.log_activity(self.current_user_id, "View Chart", "Opened Device Type Chart")
        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT type FROM inventory")
            types = [row["type"] for row in cursor.fetchall()]
            cursor.close()
            conn.close()

            if not types:
                QMessageBox.information(self, "No Data", "No device type data available.")
                return

            counts = Counter(types)
            plt.figure(figsize=(8, 6))
            plt.bar(counts.keys(), counts.values(), color='#2f855a')
            plt.title("Device Type Distribution", fontsize=14, fontweight='bold')
            plt.xlabel("Type")
            plt.ylabel("Count")
            plt.tight_layout()
            plt.show()

    def show_location_chart(self):
        """Show devices by location chart"""
        models.log_activity(self.current_user_id, "View Chart", "Opened Devices by Location Chart")
        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT location FROM inventory WHERE location IS NOT NULL AND location != ''")
            locations = [row["location"] for row in cursor.fetchall()]
            cursor.close()
            conn.close()

            if not locations:
                QMessageBox.information(self, "No Data", "No location data available.")
                return

            counts = Counter(locations)
            plt.figure(figsize=(10, 6))
            plt.barh(list(counts.keys()), list(counts.values()), color='#d69e2e')
            plt.title("Devices by Location", fontsize=14, fontweight='bold')
            plt.xlabel("Count")
            plt.ylabel("Location")
            plt.tight_layout()
            plt.show()

    def show_cost_chart(self):
        """Show cost distribution chart"""
        models.log_activity(self.current_user_id, "View Chart", "Opened Cost Distribution Chart")
        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor()
            cursor.execute("SELECT brand, cost FROM inventory WHERE cost IS NOT NULL AND cost != ''")
            data = cursor.fetchall()
            cursor.close()
            conn.close()

            if not data:
                QMessageBox.information(self, "No Data", "No cost data available.")
                return

            brands = [row["brand"] for row in data]
            costs = []
            for row in data:
                try:
                    cost_val = float(row["cost"]) if row["cost"] else 0
                    costs.append(cost_val)
                except (ValueError, TypeError):
                    costs.append(0)

            plt.figure(figsize=(10, 6))
            plt.bar(brands, costs, color='#805ad5')
            plt.title("Cost Distribution per Brand", fontsize=14, fontweight='bold')
            plt.xlabel("Brand")
            plt.ylabel("Cost")
            plt.xticks(rotation=45, ha="right")
            plt.tight_layout()
            plt.show()

    def logout_user(self):
        """Logout current user"""
        reply = QMessageBox.question(self, "Logout", "Are you sure you want to logout?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            models.log_activity(self.current_user_id, "Logout", f"User {self.current_name} logged out.")
            self.current_user = None
            self.current_name = "Unknown"
            self.current_user_id = None
            self.current_role = None
            self._cancel_all_refresh_jobs()
            self.create_login_interface()
            self.stack.setCurrentWidget(self.login_widget)


# ========== DIALOG CLASSES ==========

class AddDeviceDialog(QDialog):
    """Dialog for adding new device with scrollable form"""

    def __init__(self, parent=None, title="Add New Device"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(600, 700)

        main_layout = QVBoxLayout()

        # Header
        header = QFrame()
        header.setStyleSheet("background-color: #1e3a5f;")
        header.setFixedHeight(50)
        header_layout = QVBoxLayout()
        title_label = QLabel("Add Device")
        title_label.setStyleSheet("color: white; font-size: 16pt; font-weight: bold;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title_label)
        header.setLayout(header_layout)
        main_layout.addWidget(header)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        form_layout = QFormLayout()

        # Type
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Desktop", "Laptop"])
        form_layout.addRow("Type:", self.type_combo)

        # Entry fields
        self.brand_input = QLineEdit()
        form_layout.addRow("Brand:", self.brand_input)

        self.model_input = QLineEdit()
        form_layout.addRow("Model:", self.model_input)

        self.serial_input = QLineEdit()
        form_layout.addRow("Serial Number:", self.serial_input)

        self.processor_input = QLineEdit()
        form_layout.addRow("Processor:", self.processor_input)

        self.ram_input = QLineEdit()
        form_layout.addRow("RAM:", self.ram_input)

        self.storage_input = QLineEdit()
        form_layout.addRow("Storage:", self.storage_input)

        self.location_input = QLineEdit()
        form_layout.addRow("Location:", self.location_input)

        self.purchase_input = QLineEdit()
        self.purchase_input.setPlaceholderText("YYYY-MM-DD")
        form_layout.addRow("Purchase Date:", self.purchase_input)

        self.warranty_input = QLineEdit()
        self.warranty_input.setPlaceholderText("YYYY-MM-DD")
        form_layout.addRow("Warranty Expiry:", self.warranty_input)

        self.cost_input = QLineEdit()
        form_layout.addRow("Cost:", self.cost_input)

        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        form_layout.addRow("Notes:", self.notes_input)

        # Status
        status_group = QGroupBox("Status")
        status_layout = QVBoxLayout()
        self.status_group = QButtonGroup()
        self.status_available = QRadioButton("Available")
        self.status_assigned = QRadioButton("Assigned")
        self.status_maintenance = QRadioButton("Under Maintenance")
        self.status_available.setChecked(True)

        self.status_group.addButton(self.status_available)
        self.status_group.addButton(self.status_assigned)
        self.status_group.addButton(self.status_maintenance)

        status_layout.addWidget(self.status_available)
        status_layout.addWidget(self.status_assigned)
        status_layout.addWidget(self.status_maintenance)
        status_group.setLayout(status_layout)

        form_layout.addRow(status_group)

        scroll_content.setLayout(form_layout)
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        # Buttons
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("background-color: #16a34a; color: white; font-weight: bold; padding: 8px 30px;")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("background-color: #dc2626; color: white; font-weight: bold; padding: 8px 30px;")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)

        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)

    def get_values(self):
        """Get form values"""
        status = 'Available'
        if self.status_assigned.isChecked():
            status = 'Assigned'
        elif self.status_maintenance.isChecked():
            status = 'Under Maintenance'

        return {
            'type': self.type_combo.currentText(),
            'brand': self.brand_input.text().strip() or None,
            'model': self.model_input.text().strip() or None,
            'serial_number': self.serial_input.text().strip() or None,
            'processor': self.processor_input.text().strip() or None,
            'ram': self.ram_input.text().strip() or None,
            'storage': self.storage_input.text().strip() or None,
            'status': status,
            'location': self.location_input.text().strip() or None,
            'purchase_date': self.purchase_input.text().strip() or None,
            'warranty_expiry': self.warranty_input.text().strip() or None,
            'cost': self.cost_input.text().strip() or None,
            'notes': self.notes_input.toPlainText().strip() or None
        }


class EditDeviceDialog(QDialog):
    """Dialog for editing device with scrollable form"""

    def __init__(self, parent=None, device_id=None, device=None):
        super().__init__(parent)
        self.setWindowTitle(f"Edit Device {device_id}")
        self.setMinimumSize(600, 750)

        main_layout = QVBoxLayout()

        # Header
        header = QFrame()
        header.setStyleSheet("background-color: #1e3a5f;")
        header.setFixedHeight(50)
        header_layout = QVBoxLayout()
        title_label = QLabel(f"Edit Device ID: {device_id}")
        title_label.setStyleSheet("color: white; font-size: 16pt; font-weight: bold;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title_label)
        header.setLayout(header_layout)
        main_layout.addWidget(header)

        # Scrollable content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        form_layout = QFormLayout()

        # Type
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Desktop", "Laptop"])
        if device:
            self.type_combo.setCurrentText(device.get('type', 'Desktop'))
        form_layout.addRow("Type:", self.type_combo)

        # Entry fields
        self.brand_input = QLineEdit()
        if device:
            self.brand_input.setText(str(device.get('brand', '')))
        form_layout.addRow("Brand:", self.brand_input)

        self.model_input = QLineEdit()
        if device:
            self.model_input.setText(str(device.get('model', '')))
        form_layout.addRow("Model:", self.model_input)

        self.serial_input = QLineEdit()
        if device:
            self.serial_input.setText(str(device.get('serial_number', '')))
        form_layout.addRow("Serial Number:", self.serial_input)

        self.processor_input = QLineEdit()
        if device:
            self.processor_input.setText(str(device.get('processor', '')))
        form_layout.addRow("Processor:", self.processor_input)

        self.ram_input = QLineEdit()
        if device:
            self.ram_input.setText(str(device.get('ram', '')))
        form_layout.addRow("RAM:", self.ram_input)

        self.storage_input = QLineEdit()
        if device:
            self.storage_input.setText(str(device.get('storage', '')))
        form_layout.addRow("Storage:", self.storage_input)

        self.location_input = QLineEdit()
        if device:
            self.location_input.setText(str(device.get('location', '')))
        form_layout.addRow("Location:", self.location_input)

        self.purchase_input = QLineEdit()
        self.purchase_input.setPlaceholderText("YYYY-MM-DD")
        if device:
            self.purchase_input.setText(str(device.get('purchase_date', '')))
        form_layout.addRow("Purchase Date:", self.purchase_input)

        self.warranty_input = QLineEdit()
        self.warranty_input.setPlaceholderText("YYYY-MM-DD")
        if device:
            self.warranty_input.setText(str(device.get('warranty_expiry', '')))
        form_layout.addRow("Warranty Expiry:", self.warranty_input)

        self.cost_input = QLineEdit()
        if device:
            self.cost_input.setText(str(device.get('cost', '')))
        form_layout.addRow("Cost:", self.cost_input)

        self.assigned_input = QLineEdit()
        if device:
            self.assigned_input.setText(str(device.get('assigned_to', '')))
        form_layout.addRow("Assigned To:", self.assigned_input)

        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        if device:
            self.notes_input.setPlainText(str(device.get('notes', '')))
        form_layout.addRow("Notes:", self.notes_input)

        # Status
        status_group = QGroupBox("Status")
        status_layout = QVBoxLayout()
        self.status_group = QButtonGroup()
        self.status_available = QRadioButton("Available")
        self.status_assigned = QRadioButton("Assigned")
        self.status_maintenance = QRadioButton("Under Maintenance")

        if device:
            status = device.get('status', '').lower()
            if 'assigned' in status:
                self.status_assigned.setChecked(True)
            elif 'maintenance' in status:
                self.status_maintenance.setChecked(True)
            else:
                self.status_available.setChecked(True)
        else:
            self.status_available.setChecked(True)

        self.status_group.addButton(self.status_available)
        self.status_group.addButton(self.status_assigned)
        self.status_group.addButton(self.status_maintenance)

        status_layout.addWidget(self.status_available)
        status_layout.addWidget(self.status_assigned)
        status_layout.addWidget(self.status_maintenance)
        status_group.setLayout(status_layout)

        form_layout.addRow(status_group)

        scroll_content.setLayout(form_layout)
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        # Buttons
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("background-color: #16a34a; color: white; font-weight: bold; padding: 8px 30px;")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("background-color: #dc2626; color: white; font-weight: bold; padding: 8px 30px;")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)

        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)

    def get_values(self):
        """Get form values"""
        status = 'Available'
        if self.status_assigned.isChecked():
            status = 'Assigned'
        elif self.status_maintenance.isChecked():
            status = 'Under Maintenance'

        return {
            'type': self.type_combo.currentText(),
            'brand': self.brand_input.text().strip() or None,
            'model': self.model_input.text().strip() or None,
            'serial_number': self.serial_input.text().strip() or None,
            'processor': self.processor_input.text().strip() or None,
            'ram': self.ram_input.text().strip() or None,
            'storage': self.storage_input.text().strip() or None,
            'status': status,
            'location': self.location_input.text().strip() or None,
            'purchase_date': self.purchase_input.text().strip() or None,
            'warranty_expiry': self.warranty_input.text().strip() or None,
            'cost': self.cost_input.text().strip() or None,
            'notes': self.notes_input.toPlainText().strip() or None,
            'assigned_to': self.assigned_input.text().strip() or None
        }


class ViewDeviceDialog(QDialog):
    """Read-only dialog for viewing device details"""

    def __init__(self, parent, device):
        super().__init__(parent)
        self.setWindowTitle(f"Device Details — {device.get('brand')} {device.get('model')}")
        self.setMinimumSize(500, 550)

        layout = QVBoxLayout()

        # Create form with read-only fields
        form_layout = QFormLayout()

        fields = [
            ("ID:", device.get('device_id')),
            ("Type:", device.get('type')),
            ("Brand:", device.get('brand')),
            ("Model:", device.get('model')),
            ("Processor:", device.get('processor')),
            ("RAM:", device.get('ram')),
            ("Storage:", device.get('storage')),
            ("Status:", device.get('status')),
            ("Cost:", device.get('cost')),
            ("Assigned To:", device.get('assigned_to')),
            ("Location:", device.get('location')),
            ("Purchase Date:", device.get('purchase_date')),
            ("Warranty Expiry:", device.get('warranty_expiry')),
            ("Notes:", device.get('notes'))
        ]

        for label, value in fields:
            label_widget = QLabel(label)
            label_widget.setStyleSheet("font-weight: bold;")
            value_widget = QLineEdit()
            value_widget.setText(str(value) if value else "")
            value_widget.setReadOnly(True)
            form_layout.addRow(label_widget, value_widget)

        layout.addLayout(form_layout)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("background-color: #1e3a5f; color: white; font-weight: bold;")
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(layout)


class StatusDialog(QDialog):
    """Dialog for updating device status"""

    def __init__(self, parent=None, device_id=None, current_status=None):
        super().__init__(parent)
        self.setWindowTitle(f"Status Update - Device {device_id}")
        self.setMinimumSize(400, 300)

        layout = QVBoxLayout()

        title = QLabel(f"Update Status for Device {device_id}")
        title.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        current = QLabel(f"Current Status: {current_status}")
        current.setStyleSheet("color: gray;")
        layout.addWidget(current, alignment=Qt.AlignmentFlag.AlignCenter)

        label = QLabel("New Status:")
        label.setStyleSheet("font-weight: bold; margin-top: 20px;")
        layout.addWidget(label)

        self.status_combo = QComboBox()
        self.status_combo.addItems(["Available", "Assigned", "Under Maintenance"])
        if current_status:
            self.status_combo.setCurrentText(current_status)
        layout.addWidget(self.status_combo)

        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("💾 Save Status")
        save_btn.setStyleSheet("background-color: #2563eb; color: white; font-weight: bold; padding: 8px 20px;")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def get_status(self):
        """Get selected status"""
        return self.status_combo.currentText()


class AssignDialog(QDialog):
    """Dialog for quick device assignment"""

    def __init__(self, parent=None, device_id=None):
        super().__init__(parent)
        self.setWindowTitle(f"Quick Assign - Device {device_id}")
        self.setMinimumSize(400, 300)

        layout = QVBoxLayout()

        title = QLabel(f"Assign Device {device_id}")
        title.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        form = QFormLayout()

        self.name_input = QLineEdit()
        form.addRow("Assign To (Name):", self.name_input)

        self.location_input = QLineEdit()
        form.addRow("Location:", self.location_input)

        layout.addLayout(form)
        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        assign_btn = QPushButton("✓ Assign Device")
        assign_btn.setStyleSheet("background-color: #16a34a; color: white; font-weight: bold; padding: 8px 20px;")
        assign_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(assign_btn)
        btn_layout.addWidget(cancel_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def get_values(self):
        """Get assignment values"""
        return self.name_input.text().strip(), self.location_input.text().strip()


class UsageDialog(QDialog):
    """Dialog for recording device usage"""

    def __init__(self, parent=None, device_id=None):
        super().__init__(parent)
        self.setWindowTitle(f"Record Usage - Device {device_id}")
        self.setMinimumSize(400, 350)

        layout = QVBoxLayout()

        title = QLabel(f"Record Usage for Device {device_id}")
        title.setStyleSheet("font-size: 14pt; font-weight: bold;")
        layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        form = QFormLayout()

        self.hours_input = QLineEdit()
        form.addRow("Usage Hours:", self.hours_input)

        self.purpose_input = QTextEdit()
        self.purpose_input.setMaximumHeight(100)
        form.addRow("Purpose/Notes:", self.purpose_input)

        layout.addLayout(form)
        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        save_btn = QPushButton("📝 Save Usage")
        save_btn.setStyleSheet("background-color: #9333ea; color: white; font-weight: bold; padding: 8px 20px;")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)

        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def get_values(self):
        """Get usage values"""
        return self.hours_input.text().strip(), self.purpose_input.toPlainText().strip()


class DeviceDetailDialog(QDialog):
    """Detailed view of device information"""

    def __init__(self, parent, device):
        super().__init__(parent)
        self.setWindowTitle(f"Device #{device.get('device_id')} - {device.get('brand')} {device.get('model')}")
        self.setMinimumSize(600, 700)

        main_layout = QVBoxLayout()

        # Header
        header = QFrame()
        header.setStyleSheet("background-color: #1e3a5f;")
        header.setFixedHeight(60)
        header_layout = QVBoxLayout()
        title = QLabel(f"Device #{device.get('device_id')} - {device.get('brand')} {device.get('model')}")
        title.setStyleSheet("color: white; font-size: 14pt; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title)
        header.setLayout(header_layout)
        main_layout.addWidget(header)

        # Content
        content = QFrame()
        content.setStyleSheet("background-color: white; padding: 20px;")
        content_layout = QFormLayout()

        fields = [
            ("Device ID:", device.get('device_id')),
            ("Type:", device.get('type')),
            ("Brand:", device.get('brand')),
            ("Model:", device.get('model')),
            ("Serial Number:", device.get('serial_number', 'N/A')),
            ("Processor:", device.get('processor', 'N/A')),
            ("RAM:", device.get('ram', 'N/A')),
            ("Storage:", device.get('storage', 'N/A')),
            ("Status:", device.get('status')),
            ("Location:", device.get('location', 'N/A')),
            ("Purchase Date:", device.get('purchase_date', 'N/A')),
            ("Warranty Expiry:", device.get('warranty_expiry', 'N/A')),
            ("Cost:", f"₱{device.get('cost', 0)}" if device.get('cost') else 'N/A'),
            ("Assigned To:", device.get('assigned_to', 'Unassigned')),
            ("Usage Count:", device.get('usage_count', 0)),
            ("Total Usage Hours:", device.get('total_usage_hours', 0)),
            ("Notes:", device.get('notes', 'N/A'))
        ]

        for label, value in fields:
            label_widget = QLabel(label)
            label_widget.setStyleSheet("font-weight: bold;")
            value_widget = QLabel(str(value))
            content_layout.addRow(label_widget, value_widget)

        content.setLayout(content_layout)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        main_layout.addWidget(scroll)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("background-color: #1e3a5f; color: white; font-weight: bold; padding: 8px;")
        close_btn.clicked.connect(self.accept)
        main_layout.addWidget(close_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(main_layout)
