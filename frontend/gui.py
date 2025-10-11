# frontend/gui.py

import tkinter as tk
from tkinter import ttk, messagebox
from backend import models
from functions import reports, utils
import matplotlib.pyplot as plt
from collections import Counter


class CSISApp:
    def __init__(self, root):
        # ======================================================
        # INITIAL SETUP
        # ======================================================
        self.root = root
        self.root.title("Computer Setup Inventory System (CSIS)")
        self.root.geometry("1200x750")
        self.root.configure(bg="#1e3a5f")

        # Data storage
        self.users, self.inventory, self.maintenance, self.assignments, self.logs = models.fetch_all_data()
        self.current_user = None
        self.current_name = "Unknown"
        self.current_user_id = None
        self.current_role = None

        # Initialize tree attributes to None
        self.inventory_tree = None
        self.maintenance_tree = None
        self.logs_tree = None
        self.manager_inventory_tree = None

        # Auto-refresh job IDs
        self.inventory_refresh_job = None
        self.maintenance_refresh_job = None
        self.logs_refresh_job = None

        # Start the login screen
        self.create_login_interface()

    def create_login_interface(self):
        """Login window for Admin or Manager"""
        self._cancel_all_refresh_jobs()

        for widget in self.root.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.root, bg="#1e3a5f")
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="Computer Setup Inventory System", font=("Arial", 18, "bold"),
                 bg="#1e3a5f", fg="white").pack(pady=40)
        tk.Label(frame, text="Login", font=("Arial", 16, "bold"), bg="#1e3a5f", fg="white").pack(pady=10)

        tk.Label(frame, text="Username:", bg="#1e3a5f", fg="white", font=("Arial", 12, "bold")).pack(pady=(20, 5))
        username_entry = tk.Entry(frame, font=("Arial", 12), width=30)
        username_entry.pack(pady=5)

        tk.Label(frame, text="Password:", bg="#1e3a5f", fg="white", font=("Arial", 12, "bold")).pack(pady=(20, 5))
        password_entry = tk.Entry(frame, font=("Arial", 12), show="*", width=30)
        password_entry.pack(pady=5)

        def attempt_login():
            username = username_entry.get().strip()
            password = password_entry.get().strip()

            if not username or not password:
                messagebox.showwarning("Incomplete", "Please enter both username and password.")
                return

            conn = models.mydatabase()
            if conn:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
                user = cursor.fetchone()
                cursor.close()
                conn.close()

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
                    messagebox.showerror("Login Failed", "Invalid username or password.")

        tk.Button(frame, text="Login", font=("Arial", 12, "bold"), bg="#2b6cb0", fg="white",
                  command=attempt_login).pack(pady=20)

    def create_admin_dashboard(self):
        self._cancel_all_refresh_jobs()

        for widget in self.root.winfo_children():
            widget.destroy()

        # Header
        header_frame = tk.Frame(self.root, bg="#1e3a5f")
        header_frame.pack(fill="x")

        tk.Label(
            header_frame,
            text=f"Welcome, {self.current_name} (Admin)",
            font=("Arial", 16, "bold"),
            bg="#1e3a5f",
            fg="white"
        ).pack(side="left", padx=15, pady=10)

        tk.Button(
            header_frame, text="Logout", bg="#e53e3e", fg="white",
            font=("Arial", 11, "bold"), command=self.logout_user
        ).pack(side="right", padx=15, pady=10)

        # Nav
        nav_frame = tk.Frame(self.root, bg="#2b6cb0")
        nav_frame.pack(fill="x")

        # content area
        self.content_frame = tk.Frame(self.root, bg="#f8fafc")
        self.content_frame.pack(fill="both", expand=True)

        def show_tab(tab_func):
            self._cancel_all_refresh_jobs()
            for w in self.content_frame.winfo_children():
                w.destroy()
            tab_func()

        tk.Button(nav_frame, text="Home", bg="#2b6cb0", fg="white",
                  font=("Arial", 11, "bold"), command=lambda: show_tab(self.create_home_tab)).pack(side="left", padx=5,
                                                                                                   pady=5)
        tk.Button(nav_frame, text="Inventory", bg="#2b6cb0", fg="white",
                  font=("Arial", 11, "bold"), command=lambda: show_tab(self.create_inventory_tab)).pack(side="left",
                                                                                                        padx=5, pady=5)
        tk.Button(nav_frame, text="Maintenance", bg="#2b6cb0", fg="white",
                  font=("Arial", 11, "bold"), command=lambda: show_tab(self.create_maintenance_tab)).pack(side="left",
                                                                                                          padx=5,
                                                                                                          pady=5)
        tk.Button(nav_frame, text="Reports", bg="#2b6cb0", fg="white",
                  font=("Arial", 11, "bold"), command=lambda: show_tab(self.create_reports_tab)).pack(side="left",
                                                                                                      padx=5, pady=5)
        tk.Button(nav_frame, text="Charts", bg="#2f855a", fg="white",
                  font=("Arial", 11, "bold"), command=lambda: show_tab(self.create_charts_tab)).pack(side="left",
                                                                                                     padx=5, pady=5)
        tk.Button(nav_frame, text="Logs", bg="#4a5568", fg="white",
                  font=("Arial", 11, "bold"), command=lambda: show_tab(self.create_logs_tab)).pack(side="left", padx=5,
                                                                                                   pady=5)

        self.create_home_tab()

    def create_manager_dashboard(self):
        self._cancel_all_refresh_jobs()

        for widget in self.root.winfo_children():
            widget.destroy()

        # Header
        header_frame = tk.Frame(self.root, bg="#1e3a5f", height=60)
        header_frame.pack(fill="x")
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="Inventory Manager Panel",
            font=("Arial", 18, "bold"),
            bg="#1e3a5f",
            fg="white"
        ).pack(side="left", padx=20, pady=15)

        right_header = tk.Frame(header_frame, bg="#1e3a5f")
        right_header.pack(side="right", padx=20)

        tk.Label(
            right_header,
            text=f"Welcome, {self.current_name}",
            font=("Arial", 12),
            bg="#1e3a5f",
            fg="white"
        ).pack(side="left", padx=10)

        tk.Button(
            right_header,
            text="Logout",
            bg="#dc2626",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.logout_user,
            padx=15,
            pady=5
        ).pack(side="left")

        # Main content
        self.content_frame = tk.Frame(self.root, bg="#f0f4f8")
        self.content_frame.pack(fill="both", expand=True)

        self.create_manager_inventory_view()

    def create_manager_inventory_view(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        main_frame = tk.Frame(self.content_frame, bg="#f0f4f8")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # ========== STATISTICS BAR ==========
        stats_frame = tk.Frame(main_frame, bg="white", relief="solid", bd=1)
        stats_frame.pack(fill="x", pady=(0, 15))

        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor(dictionary=True)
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
        else:
            total = available = assigned = maintenance = 0

        tk.Label(
            stats_frame,
            text=f"Available: {available} | Assigned: {assigned} | Maintenance: {maintenance}",
            font=("Arial", 14, "bold"),
            bg="white",
            fg="#1e3a5f",
            pady=15
        ).pack()

        # ========== ACTION BUTTONS ROW ==========
        button_frame = tk.Frame(main_frame, bg="white", relief="solid", bd=1)
        button_frame.pack(fill="x", pady=(0, 10))

        button_inner = tk.Frame(button_frame, bg="white")
        button_inner.pack(fill="x", padx=15, pady=10)

        # Left side - Search
        left_side = tk.Frame(button_inner, bg="white")
        left_side.pack(side="left", fill="x", expand=True)

        tk.Label(left_side, text="Quick Search:", bg="white", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        search_entry = tk.Entry(left_side, width=30, font=("Arial", 10))
        search_entry.pack(side="left", padx=5)

        right_side = tk.Frame(button_inner, bg="white")
        right_side.pack(side="right")

        tk.Button(
            right_side,
            text="Add Device",
            bg="#16a34a",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.add_device_popup_manager,
            padx=15,
            pady=5
        ).pack(side="left", padx=3)

        tk.Button(
            right_side,
            text="Quick Assign",
            bg="#2563eb",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.quick_assign_device,
            padx=15,
            pady=5
        ).pack(side="left", padx=3)

        tk.Button(
            right_side,
            text="Status Update",
            bg="#ea580c",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.status_update_dialog,
            padx=15,
            pady=5
        ).pack(side="left", padx=3)

        tk.Button(
            right_side,
            text="Record Usage",
            bg="#9333ea",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.record_usage_dialog,
            padx=15,
            pady=5
        ).pack(side="left", padx=3)

        # NEW: Refresh Button
        tk.Button(
            right_side,
            text="🔄 Refresh",
            bg="#0891b2",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.refresh_manager_inventory,
            padx=15,
            pady=5
        ).pack(side="left", padx=3)

        # ========== INVENTORY TABLE ==========
        table_frame = tk.Frame(main_frame, bg="white", relief="solid", bd=1)
        table_frame.pack(fill="both", expand=True)

        tree_container = tk.Frame(table_frame, bg="white")
        tree_container.pack(fill="both", expand=True, padx=2, pady=2)

        columns = ("Device ID", "Type", "Brand", "Model", "Status", "Assigned To")
        self.manager_inventory_tree = ttk.Treeview(
            tree_container,
            columns=columns,
            show="headings",
            height=20
        )

        self.manager_inventory_tree.heading("Device ID", text="Device ID")
        self.manager_inventory_tree.heading("Type", text="Type")
        self.manager_inventory_tree.heading("Brand", text="Brand")
        self.manager_inventory_tree.heading("Model", text="Model")
        self.manager_inventory_tree.heading("Status", text="Status")
        self.manager_inventory_tree.heading("Assigned To", text="Assigned To")

        self.manager_inventory_tree.column("Device ID", width=80, anchor="center")
        self.manager_inventory_tree.column("Type", width=100, anchor="w")
        self.manager_inventory_tree.column("Brand", width=120, anchor="w")
        self.manager_inventory_tree.column("Model", width=200, anchor="w")
        self.manager_inventory_tree.column("Status", width=120, anchor="center")
        self.manager_inventory_tree.column("Assigned To", width=150, anchor="w")

        scrollbar = ttk.Scrollbar(tree_container, orient="vertical", command=self.manager_inventory_tree.yview)
        self.manager_inventory_tree.configure(yscrollcommand=scrollbar.set)

        self.manager_inventory_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.refresh_manager_inventory()

        self.manager_inventory_tree.bind("<Double-1>", lambda e: self.view_device_details_manager())

        # Search function
        def perform_search():
            query = search_entry.get().strip().lower()
            for item in self.manager_inventory_tree.get_children():
                values = self.manager_inventory_tree.item(item, "values")
                if query == "" or any(query in str(v).lower() for v in values):
                    self.manager_inventory_tree.reattach(item, "", "end")
                else:
                    self.manager_inventory_tree.detach(item)

        search_entry.bind("<KeyRelease>", lambda e: perform_search())

    def add_device_popup_manager(self):
        popup = tk.Toplevel(self.root)
        popup.title("Add New Device")
        popup.geometry("500x700")
        popup.configure(bg="white")

        # Header
        header = tk.Frame(popup, bg="#1e3a5f", height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="Add Device", font=("Arial", 16, "bold"), bg="#1e3a5f", fg="white").pack(pady=10)

        # Scrollable content frame
        canvas = tk.Canvas(popup, bg="white")
        scrollbar = ttk.Scrollbar(popup, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        row = 0

        # Type
        tk.Label(scrollable_frame, text="Type:", font=("Arial", 11, "bold"), bg="white", anchor="w").grid(
            row=row, column=0, sticky="w", padx=20, pady=(15, 5))
        type_var = tk.StringVar(value="Desktop")
        type_frame = tk.Frame(scrollable_frame, bg="white")
        type_frame.grid(row=row + 1, column=0, columnspan=2, sticky="w", padx=40, pady=(0, 10))
        tk.Radiobutton(type_frame, text="Desktop", variable=type_var, value="Desktop", bg="white").pack(side="left",
                                                                                                        padx=5)
        tk.Radiobutton(type_frame, text="Laptop", variable=type_var, value="Laptop", bg="white").pack(side="left",
                                                                                                      padx=5)
        row += 2

        field_names = [
            "Brand", "Model", "Serial Number", "Processor", "RAM", "Storage",
            "Location", "Purchase Date (YYYY-MM-DD)", "Warranty Expiry (YYYY-MM-DD)", "Cost", "Notes"
        ]

        entries = {}
        for field in field_names:
            tk.Label(scrollable_frame, text=f"{field}:", font=("Arial", 11, "bold"), bg="white", anchor="w").grid(
                row=row, column=0, sticky="w", padx=20, pady=(10, 2))
            entry = tk.Entry(scrollable_frame, width=45, font=("Arial", 10))
            entry.grid(row=row + 1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 5))
            entries[field] = entry
            row += 2

        # Status
        tk.Label(scrollable_frame, text="Status:", font=("Arial", 11, "bold"), bg="white", anchor="w").grid(
            row=row, column=0, sticky="w", padx=20, pady=(10, 5))
        status_var = tk.StringVar(value="Available")
        status_frame = tk.Frame(scrollable_frame, bg="white")
        status_frame.grid(row=row + 1, column=0, columnspan=2, sticky="w", padx=40, pady=(0, 10))
        tk.Radiobutton(status_frame, text="Available", variable=status_var, value="Available", bg="white").pack(
            anchor="w")
        tk.Radiobutton(status_frame, text="Assigned", variable=status_var, value="Assigned", bg="white").pack(
            anchor="w")
        tk.Radiobutton(status_frame, text="Under Maintenance", variable=status_var, value="Under Maintenance",
                       bg="white").pack(anchor="w")
        row += 2

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Buttons
        button_frame = tk.Frame(popup, bg="white")
        button_frame.pack(fill="x", pady=15)

        def save_device():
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
                        type_var.get(),
                        entries["Brand"].get() or None,
                        entries["Model"].get() or None,
                        entries["Serial Number"].get() or None,
                        entries["Processor"].get() or None,
                        entries["RAM"].get() or None,
                        entries["Storage"].get() or None,
                        status_var.get(),
                        entries["Cost"].get() or None,
                        None,  # assigned_to
                        entries["Location"].get() or None,
                        entries["Purchase Date (YYYY-MM-DD)"].get() or None,
                        entries["Warranty Expiry (YYYY-MM-DD)"].get() or None,
                        entries["Notes"].get() or None
                    ))
                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Add Device", f"Added new device")
                messagebox.showinfo("Success", "Device added successfully!")
                popup.destroy()
                self.refresh_manager_inventory()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add device:\n{e}")

        tk.Button(button_frame, text="Save", bg="#16a34a", fg="white", font=("Arial", 11, "bold"),
                  command=save_device, padx=30, pady=8).pack(side="left", padx=(150, 10))
        tk.Button(button_frame, text="Cancel", bg="#dc2626", fg="white", font=("Arial", 11, "bold"),
                  command=popup.destroy, padx=30, pady=8).pack(side="left")

    def refresh_manager_inventory(self):
        try:
            if not hasattr(self, "manager_inventory_tree") or not self.manager_inventory_tree.winfo_exists():
                return

            conn = models.mydatabase()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT device_id, type, brand, model, status, 
                           COALESCE(assigned_to, '') as assigned_to
                    FROM inventory
                    WHERE status != 'Damaged Device'
                    ORDER BY device_id ASC
                """)
                data = cursor.fetchall()
                cursor.close()
                conn.close()

                self.manager_inventory_tree.delete(*self.manager_inventory_tree.get_children())

                for row in data:
                    self.manager_inventory_tree.insert("", "end", values=row)

                messagebox.showinfo("Refreshed", "Inventory data has been refreshed successfully!")

        except Exception as e:
            print("Error refreshing manager inventory:", e)
            messagebox.showerror("Error", f"Failed to refresh inventory:\n{e}")

    def status_update_dialog(self):
        selected = self.manager_inventory_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device.")
            return

        values = self.manager_inventory_tree.item(selected[0], "values")
        device_id = values[0]
        current_status = values[4]

        status_win = tk.Toplevel(self.root)
        status_win.title(f"Status Update - Device {device_id}")
        status_win.geometry("400x300")
        status_win.configure(bg="white")

        tk.Label(status_win, text=f"Update Status for Device {device_id}",
                 font=("Arial", 14, "bold"), bg="white").pack(pady=20)
        tk.Label(status_win, text=f"Current Status: {current_status}",
                 font=("Arial", 10), bg="white", fg="gray").pack()

        tk.Label(status_win, text="New Status:", font=("Arial", 11, "bold"), bg="white").pack(pady=(20, 10))

        status_var = tk.StringVar(value=current_status)
        statuses = ["Available", "Assigned", "Under Maintenance"]

        for status in statuses:
            tk.Radiobutton(status_win, text=status, variable=status_var, value=status,
                           bg="white", font=("Arial", 10)).pack(anchor="w", padx=50)

        def save_status():
            new_status = status_var.get()
            print(f"Attempting to update device {device_id} to status: '{new_status}'")

            try:
                conn = models.mydatabase()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE inventory SET status = %s WHERE device_id = %s",
                                   (new_status, device_id))

                    affected_rows = cursor.rowcount
                    print(f"Rows affected: {affected_rows}")

                    cursor.execute("SELECT status FROM inventory WHERE device_id = %s", (device_id,))
                    result = cursor.fetchone()
                    print(f"Verified status in DB: '{result[0]}'")

                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Status Update",
                                    f"Changed device {device_id} status to {new_status}")
                messagebox.showinfo("Success", f"Device {device_id} status updated to {new_status}!")
                status_win.destroy()
                self.refresh_manager_inventory()
            except Exception as e:
                print(f"Error updating status: {e}")
                messagebox.showerror("Error", f"Failed to update status:\n{e}")

        tk.Button(status_win, text="💾 Save Status", bg="#2563eb", fg="white",
                  font=("Arial", 11, "bold"), command=save_status, padx=20, pady=8).pack(pady=20)

    def quick_assign_device(self):
        selected = self.manager_inventory_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device to assign.")
            return

        values = self.manager_inventory_tree.item(selected[0], "values")
        device_id = values[0]

        assign_win = tk.Toplevel(self.root)
        assign_win.title(f"Quick Assign - Device {device_id}")
        assign_win.geometry("400x300")
        assign_win.configure(bg="white")

        tk.Label(assign_win, text=f"Assign Device {device_id}", font=("Arial", 14, "bold"), bg="white").pack(pady=20)

        tk.Label(assign_win, text="Assign To (Name):", font=("Arial", 11), bg="white").pack(anchor="w", padx=30,
                                                                                            pady=(10, 5))
        name_entry = tk.Entry(assign_win, width=35, font=("Arial", 11))
        name_entry.pack(padx=30)

        tk.Label(assign_win, text="Location:", font=("Arial", 11), bg="white").pack(anchor="w", padx=30, pady=(10, 5))
        location_entry = tk.Entry(assign_win, width=35, font=("Arial", 11))
        location_entry.pack(padx=30)

        def save_assignment():
            assigned_to = name_entry.get().strip()
            location = location_entry.get().strip()

            if not assigned_to:
                messagebox.showwarning("Missing Info", "Please enter a name.")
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
                messagebox.showinfo("Success", f"Device {device_id} assigned to {assigned_to}!")
                assign_win.destroy()
                self.refresh_manager_inventory()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to assign device:\n{e}")

        tk.Button(assign_win, text="✓ Assign Device", bg="#16a34a", fg="white", font=("Arial", 11, "bold"),
                  command=save_assignment, padx=20, pady=8).pack(pady=20)

    def record_usage_dialog(self):
        selected = self.manager_inventory_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device.")
            return

        values = self.manager_inventory_tree.item(selected[0], "values")
        device_id = values[0]

        usage_win = tk.Toplevel(self.root)
        usage_win.title(f"Record Usage - Device {device_id}")
        usage_win.geometry("400x350")
        usage_win.configure(bg="white")

        tk.Label(usage_win, text=f"Record Usage for Device {device_id}",
                 font=("Arial", 14, "bold"), bg="white").pack(pady=20)

        tk.Label(usage_win, text="Usage Hours:", font=("Arial", 11), bg="white").pack(anchor="w", padx=30, pady=(10, 5))
        hours_entry = tk.Entry(usage_win, width=20, font=("Arial", 11))
        hours_entry.pack(padx=30)

        tk.Label(usage_win, text="Purpose/Notes:", font=("Arial", 11), bg="white").pack(anchor="w", padx=30,
                                                                                        pady=(10, 5))
        purpose_text = tk.Text(usage_win, width=35, height=5, font=("Arial", 10))
        purpose_text.pack(padx=30)

        def save_usage():
            try:
                hours = float(hours_entry.get())
                purpose = purpose_text.get("1.0", tk.END).strip()

                models.log_device_usage(device_id, self.current_user_id, hours, purpose)
                models.log_activity(self.current_user_id, "Record Usage",
                                    f"Recorded {hours} hours for device {device_id}")

                messagebox.showinfo("Success", f"Usage recorded: {hours} hours!")
                usage_win.destroy()
                self.refresh_manager_inventory()
            except ValueError:
                messagebox.showerror("Invalid Input", "Please enter a valid number for hours.")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to record usage:\n{e}")

        tk.Button(usage_win, text="📝 Save Usage", bg="#9333ea", fg="white", font=("Arial", 11, "bold"),
                  command=save_usage, padx=20, pady=8).pack(pady=20)

    def view_device_details_manager(self):
        if not hasattr(self, "manager_inventory_tree"):
            return

        selected = self.manager_inventory_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device to view.")
            return

        values = self.manager_inventory_tree.item(selected[0], "values")
        device_id = values[0]

        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM inventory WHERE device_id = %s", (device_id,))
            device = cursor.fetchone()
            cursor.close()
            conn.close()

            if not device:
                messagebox.showerror("Error", "Device not found.")
                return

            detail_win = tk.Toplevel(self.root)
            detail_win.title(f"Device Details - ID {device_id}")
            detail_win.geometry("600x700")
            detail_win.configure(bg="#f0f4f8")

            header = tk.Frame(detail_win, bg="#1e3a5f", height=60)
            header.pack(fill="x")
            tk.Label(
                header,
                text=f"Device #{device_id} - {device['brand']} {device['model']}",
                font=("Arial", 14, "bold"),
                bg="#1e3a5f",
                fg="white"
            ).pack(pady=15)

            content = tk.Frame(detail_win, bg="white", padx=20, pady=20)
            content.pack(fill="both", expand=True, padx=20, pady=20)

            fields = [
                ("Device ID", device['device_id']),
                ("Type", device['type']),
                ("Brand", device['brand']),
                ("Model", device['model']),
                ("Serial Number", device.get('serial_number', 'N/A')),
                ("Processor", device.get('processor', 'N/A')),
                ("RAM", device.get('ram', 'N/A')),
                ("Storage", device.get('storage', 'N/A')),
                ("Status", device['status']),
                ("Location", device.get('location', 'N/A')),
                ("Purchase Date", device.get('purchase_date', 'N/A')),
                ("Warranty Expiry", device.get('warranty_expiry', 'N/A')),
                ("Cost", f"₱{device.get('cost', 0)}" if device.get('cost') else 'N/A'),
                ("Assigned To", device.get('assigned_to', 'Unassigned')),
                ("Usage Count", device.get('usage_count', 0)),
                ("Total Usage Hours", device.get('total_usage_hours', 0)),
                ("Notes", device.get('notes', 'N/A'))
            ]

            for i, (label, value) in enumerate(fields):
                tk.Label(
                    content,
                    text=f"{label}:",
                    font=("Arial", 10, "bold"),
                    bg="white",
                    anchor="w"
                ).grid(row=i, column=0, sticky="w", pady=5, padx=(0, 10))

                tk.Label(
                    content,
                    text=str(value),
                    font=("Arial", 10),
                    bg="white",
                    anchor="w"
                ).grid(row=i, column=1, sticky="w", pady=5)

            tk.Button(
                detail_win,
                text="Close",
                command=detail_win.destroy,
                bg="#1e3a5f",
                fg="white",
                font=("Arial", 11, "bold"),
                padx=30,
                pady=8
            ).pack(pady=20)

    # ========== ADMIN PANEL METHODS ==========
    def _cancel_all_refresh_jobs(self):
        if self.inventory_refresh_job:
            self.root.after_cancel(self.inventory_refresh_job)
            self.inventory_refresh_job = None
        if self.maintenance_refresh_job:
            self.root.after_cancel(self.maintenance_refresh_job)
            self.maintenance_refresh_job = None
        if self.logs_refresh_job:
            self.root.after_cancel(self.logs_refresh_job)
            self.logs_refresh_job = None

    def create_home_tab(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.content_frame, bg="#f8fafc")
        frame.pack(fill="both", expand=True, padx=20, pady=20)

        total_devices = len(self.inventory)
        total_users = len(self.users)
        total_maintenance = sum(1 for d in self.inventory if str(d.get("status", "")).lower() == "under maintenance")
        archived = sum(1 for d in self.inventory if str(d.get("status", "")).lower() == "damaged device")

        cards_frame = tk.Frame(frame, bg="#f8fafc")
        cards_frame.pack(anchor="nw", pady=(0, 20))

        def make_card(parent, title, value):
            c = tk.Frame(parent, bd=1, relief="raised", padx=12, pady=8, bg="white")
            tk.Label(c, text=title, font=("Arial", 10, "bold"), bg="white").pack()
            tk.Label(c, text=str(value), font=("Arial", 14, "bold"), bg="white").pack()
            return c

        make_card(cards_frame, "Total Devices", total_devices).pack(side="left", padx=8)
        make_card(cards_frame, "Registered Users", total_users).pack(side="left", padx=8)
        make_card(cards_frame, "Under Maintenance", total_maintenance).pack(side="left", padx=8)
        make_card(cards_frame, "Archived (Damaged)", archived).pack(side="left", padx=8)

        overview = (
            f"Total Devices: {total_devices}\n"
            f"Registered Users: {total_users}\n"
            f"Devices Under Maintenance: {total_maintenance}\n"
            f"Archived Devices: {archived}\n"
        )
        tk.Label(frame, text="System Overview", font=("Arial", 14, "bold"), bg="#f8fafc").pack(anchor="w")
        tk.Label(frame, text=overview, font=("Arial", 11), bg="#f8fafc", justify="left").pack(anchor="w", pady=10)

    def create_inventory_tab(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.content_frame, bg="#f8fafc")
        frame.pack(fill="both", expand=True, padx=15, pady=15)

        tk.Label(frame, text="Inventory Management", font=("Arial", 16, "bold"), bg="#f8fafc").pack(pady=10)

        search_frame = tk.Frame(frame, bg="#f8fafc")
        search_frame.pack(fill="x", pady=5)

        tk.Label(search_frame, text="Search:", bg="#f8fafc", font=("Arial", 11, "bold")).pack(side="left", padx=5)
        search_entry = tk.Entry(search_frame, width=40)
        search_entry.pack(side="left", padx=5)

        def perform_search():
            query = search_entry.get().strip().lower()
            for item in self.inventory_tree.get_children():
                values = self.inventory_tree.item(item, "values")
                if any(query in str(v).lower() for v in values):
                    self.inventory_tree.reattach(item, "", "end")
                else:
                    self.inventory_tree.detach(item)

        def reset_search():
            search_entry.delete(0, tk.END)
            self.refresh_inventory()

        tk.Button(search_frame, text="🔍 Search", bg="#2b6cb0", fg="white",
                  command=perform_search).pack(side="left", padx=5)
        tk.Button(search_frame, text="🔄 Reset", bg="#718096", fg="white",
                  command=reset_search).pack(side="left", padx=5)
        tk.Button(search_frame, text="+ Add Device", bg="#2563eb", fg="white",
                  command=self.add_device_popup).pack(side="left", padx=5)

        table_frame = tk.Frame(frame, bg="#f8fafc")
        table_frame.pack(fill="both", expand=True, pady=10)

        columns = [
            "Device ID", "Type", "Brand", "Model", "Processor", "RAM", "Storage",
            "Status", "Cost", "Assigned To", "Location", "Purchase Date",
            "Warranty Expiry", "Notes"
        ]
        self.inventory_tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=18)
        for col in columns:
            self.inventory_tree.heading(col, text=col)
            self.inventory_tree.column(col, width=130, anchor="center")
        self.inventory_tree.pack(fill="both", expand=True)

        self.refresh_inventory()

        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="View Device", command=self.view_selected)
        menu.add_command(label="Edit Device", command=self.edit_selected)
        menu.add_command(label="Archive Device", command=self.archive_selected)

        def show_context_menu(event):
            try:
                row = self.inventory_tree.identify_row(event.y)
                if row:
                    self.inventory_tree.selection_set(row)
                    menu.tk_popup(event.x_root, event.y_root)
            finally:
                menu.grab_release()

        self.inventory_tree.bind("<Button-3>", show_context_menu)
        self.inventory_tree.bind("<Double-1>", lambda e: self.edit_selected())

        btn_frame = tk.Frame(frame, bg="#f8fafc")
        btn_frame.pack(pady=8)
        tk.Button(btn_frame, text="Add Device", bg="#3182ce", fg="white", font=("Arial", 11, "bold"),
                  command=self.add_device_popup).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Export Inventory", bg="#4a5568", fg="white", font=("Arial", 11, "bold"),
                  command=lambda: utils.export_inventory(self.inventory)).pack(side="left", padx=5)
        tk.Button(btn_frame, text="🔁 Refresh Now", bg="#2b6cb0", fg="white", font=("Arial", 11, "bold"),
                  command=self.refresh_inventory).pack(side="left", padx=5)

    def view_selected(self):
        if not self.inventory_tree:
            messagebox.showwarning("Error", "Inventory tree not available.")
            return

        selected = self.inventory_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device to view.")
            return

        values = self.inventory_tree.item(selected[0], "values")

        view_window = tk.Toplevel(self.root)
        view_window.title(f"Device Details — {values[1]} {values[2]} {values[3]}")
        view_window.geometry("500x550")
        view_window.configure(bg="white")

        fields = [
            "ID", "Type", "Brand", "Model", "Processor", "RAM", "Storage",
            "Status", "Cost", "Assigned To", "Location", "Purchase Date",
            "Warranty Expiry", "Notes"
        ]

        for i, field in enumerate(fields):
            tk.Label(view_window, text=f"{field}:", font=("Arial", 10, "bold"),
                     bg="white", anchor="w").grid(row=i, column=0, sticky="w", padx=10, pady=5)
            value_text = values[i] if i < len(values) else ""
            entry = tk.Entry(view_window, width=40, font=("Arial", 10))
            entry.grid(row=i, column=1, padx=10, pady=5)
            entry.insert(0, value_text)
            entry.config(state="readonly")

        tk.Button(view_window, text="Close", command=view_window.destroy,
                  bg="#1e3a5f", fg="white", width=10).grid(columnspan=2, pady=15)

    def edit_selected(self):
        if not self.inventory_tree:
            messagebox.showwarning("Error", "Inventory tree not available.")
            return

        selected = self.inventory_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device to edit.")
            return

        values = self.inventory_tree.item(selected[0], "values")
        device_id = values[0]

        edit_win = tk.Toplevel(self.root)
        edit_win.title(f"Edit Device {device_id}")
        edit_win.geometry("600x750")
        edit_win.configure(bg="white")

        # Header
        header = tk.Frame(edit_win, bg="#1e3a5f", height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text=f"Edit Device ID: {device_id}", font=("Arial", 16, "bold"),
                 bg="#1e3a5f", fg="white").pack(pady=10)

        # Scrollable content
        canvas = tk.Canvas(edit_win, bg="white")
        scrollbar = ttk.Scrollbar(edit_win, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Type
        tk.Label(scrollable_frame, text="Type:", font=("Arial", 11, "bold"), bg="white").pack(anchor="w", padx=30,
                                                                                              pady=(15, 5))
        type_var = tk.StringVar(value=values[1] if len(values) > 1 else "Desktop")
        type_frame = tk.Frame(scrollable_frame, bg="white")
        type_frame.pack(anchor="w", padx=50, pady=(0, 10))
        tk.Radiobutton(type_frame, text="Desktop", variable=type_var, value="Desktop", bg="white").pack(side="left",
                                                                                                        padx=5)
        tk.Radiobutton(type_frame, text="Laptop", variable=type_var, value="Laptop", bg="white").pack(side="left",
                                                                                                      padx=5)

        # Entry fields
        field_names = [
            ("Brand:", values[2] if len(values) > 2 else ""),
            ("Model:", values[3] if len(values) > 3 else ""),
            ("Serial Number:", ""),
            ("Processor:", values[4] if len(values) > 4 else ""),
            ("RAM:", values[5] if len(values) > 5 else ""),
            ("Storage:", values[6] if len(values) > 6 else ""),
            ("Location:", values[10] if len(values) > 10 else ""),
            ("Purchase Date (YYYY-MM-DD):", values[11] if len(values) > 11 else ""),
            ("Warranty Expiry (YYYY-MM-DD):", values[12] if len(values) > 12 else ""),
            ("Cost:", values[8] if len(values) > 8 else ""),
            ("Assigned To:", values[9] if len(values) > 9 else ""),
            ("Notes:", values[13] if len(values) > 13 else "")
        ]

        entries = {}
        for label_text, initial_value in field_names:
            tk.Label(scrollable_frame, text=label_text, font=("Arial", 11, "bold"),
                     bg="white").pack(anchor="w", padx=30, pady=(10, 2))
            ent = tk.Entry(scrollable_frame, width=70, font=("Arial", 10))
            ent.insert(0, str(initial_value) if initial_value else "")
            ent.pack(padx=30, pady=(0, 5))
            entries[label_text] = ent

        # Status
        tk.Label(scrollable_frame, text="Status:", font=("Arial", 11, "bold"), bg="white").pack(anchor="w", padx=30,
                                                                                                pady=(10, 5))
        status_var = tk.StringVar(value=values[7] if len(values) > 7 else "Available")
        status_frame = tk.Frame(scrollable_frame, bg="white")
        status_frame.pack(anchor="w", padx=50, pady=(0, 20))
        tk.Radiobutton(status_frame, text="Available", variable=status_var, value="Available", bg="white").pack(
            anchor="w")
        tk.Radiobutton(status_frame, text="Assigned", variable=status_var, value="Assigned", bg="white").pack(
            anchor="w")
        tk.Radiobutton(status_frame, text="Under Maintenance", variable=status_var, value="Under Maintenance",
                       bg="white").pack(anchor="w")

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        button_frame = tk.Frame(edit_win, bg="white")
        button_frame.pack(fill="x", pady=15)

        def save_changes():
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
                        type_var.get(),
                        entries["Brand:"].get() or None,
                        entries["Model:"].get() or None,
                        entries["Serial Number:"].get() or None,
                        entries["Processor:"].get() or None,
                        entries["RAM:"].get() or None,
                        entries["Storage:"].get() or None,
                        status_var.get(),
                        entries["Cost:"].get() or None,
                        entries["Assigned To:"].get() or None,
                        entries["Location:"].get() or None,
                        entries["Purchase Date (YYYY-MM-DD):"].get() or None,
                        entries["Warranty Expiry (YYYY-MM-DD):"].get() or None,
                        entries["Notes:"].get() or None,
                        device_id
                    ))
                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Edit Device", f"Edited device ID {device_id}")
                messagebox.showinfo("Success", f"Device {device_id} updated successfully!")

                edit_win.destroy()
                self.refresh_inventory()

            except Exception as e:
                messagebox.showerror("Error", f"Failed to save changes:\n{e}")

        tk.Button(button_frame, text="Save", bg="#16a34a", fg="white", font=("Arial", 11, "bold"),
                  command=save_changes, padx=30, pady=8).pack(side="left", padx=(180, 10))
        tk.Button(button_frame, text="Cancel", bg="#dc2626", fg="white", font=("Arial", 11, "bold"),
                  command=edit_win.destroy, padx=30, pady=8).pack(side="left")

    def archive_selected(self):
        if not self.inventory_tree:
            messagebox.showwarning("Error", "Inventory tree not available.")
            return

        selected = self.inventory_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a device to archive.")
            return

        values = self.inventory_tree.item(selected[0], "values")
        device_id = values[0]

        confirm = messagebox.askyesno("Confirm Archive",
                                      f"Are you sure you want to mark device ID {device_id} as Damaged?")
        if not confirm:
            return

        try:
            conn = models.mydatabase()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE inventory
                    SET status = 'Damaged Device'
                    WHERE device_id = %s
                """, (device_id,))
                conn.commit()
                cursor.close()
                conn.close()

            models.log_activity(self.current_user_id, "Archive Device",
                                f"Archived (Damaged) device ID {device_id}")
            messagebox.showinfo("Archived", f"Device ID {device_id} successfully marked as Damaged.")

            self.refresh_inventory()

        except Exception as e:
            messagebox.showerror("Error", f"Failed to archive device:\n{e}")

    def refresh_inventory(self):
        """Safely refresh the inventory table."""
        try:
            if not self.inventory_tree or not self.inventory_tree.winfo_exists():
                return

            data = models.fetch_inventory()
            self.inventory_tree.delete(*self.inventory_tree.get_children())
            for row in data:
                self.inventory_tree.insert("", "end", values=row)

        except tk.TclError as e:
            if "invalid command name" not in str(e):
                print("Error refreshing inventory:", e)
        except Exception as e:
            print("Error refreshing inventory:", e)

    def add_device_popup(self):
        popup = tk.Toplevel(self.root)
        popup.title("Add New Device")
        popup.geometry("600x750")
        popup.configure(bg="white")

        # Header
        header = tk.Frame(popup, bg="#1e3a5f", height=50)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="Add Device", font=("Arial", 16, "bold"),
                 bg="#1e3a5f", fg="white").pack(pady=10)

        # Scrollable content
        canvas = tk.Canvas(popup, bg="white")
        scrollbar = ttk.Scrollbar(popup, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Type
        tk.Label(scrollable_frame, text="Type:", font=("Arial", 11, "bold"), bg="white").pack(anchor="w", padx=30,
                                                                                              pady=(15, 5))
        type_var = tk.StringVar(value="Desktop")
        type_frame = tk.Frame(scrollable_frame, bg="white")
        type_frame.pack(anchor="w", padx=50, pady=(0, 10))
        tk.Radiobutton(type_frame, text="Desktop", variable=type_var, value="Desktop", bg="white").pack(side="left",
                                                                                                        padx=5)
        tk.Radiobutton(type_frame, text="Laptop", variable=type_var, value="Laptop", bg="white").pack(side="left",
                                                                                                      padx=5)

        # Entry fields
        field_names = [
            "Brand:", "Model:", "Serial Number:", "Processor:", "RAM:", "Storage:",
            "Location:", "Purchase Date (YYYY-MM-DD):", "Warranty Expiry (YYYY-MM-DD):",
            "Cost:", "Notes:"
        ]

        entries = {}
        for field in field_names:
            tk.Label(scrollable_frame, text=field, font=("Arial", 11, "bold"), bg="white").pack(anchor="w", padx=30,
                                                                                                pady=(10, 2))
            entry = tk.Entry(scrollable_frame, width=70, font=("Arial", 10))
            entry.pack(padx=30, pady=(0, 5))
            entries[field] = entry

        # Status
        tk.Label(scrollable_frame, text="Status:", font=("Arial", 11, "bold"), bg="white").pack(anchor="w", padx=30,
                                                                                                pady=(10, 5))
        status_var = tk.StringVar(value="Available")
        status_frame = tk.Frame(scrollable_frame, bg="white")
        status_frame.pack(anchor="w", padx=50, pady=(0, 20))
        tk.Radiobutton(status_frame, text="Available", variable=status_var, value="Available", bg="white").pack(
            anchor="w")
        tk.Radiobutton(status_frame, text="Assigned", variable=status_var, value="Assigned", bg="white").pack(
            anchor="w")
        tk.Radiobutton(status_frame, text="Under Maintenance", variable=status_var, value="Under Maintenance",
                       bg="white").pack(anchor="w")

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Buttons at bottom
        button_frame = tk.Frame(popup, bg="white")
        button_frame.pack(fill="x", pady=15)

        def save_new_device():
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
                        type_var.get(),
                        entries["Brand:"].get() or None,
                        entries["Model:"].get() or None,
                        entries["Serial Number:"].get() or None,
                        entries["Processor:"].get() or None,
                        entries["RAM:"].get() or None,
                        entries["Storage:"].get() or None,
                        status_var.get(),
                        entries["Cost:"].get() or None,
                        None,
                        entries["Location:"].get() or None,
                        entries["Purchase Date (YYYY-MM-DD):"].get() or None,
                        entries["Warranty Expiry (YYYY-MM-DD):"].get() or None,
                        entries["Notes:"].get() or None
                    ))
                    conn.commit()
                    cursor.close()
                    conn.close()

                models.log_activity(self.current_user_id, "Add Device",
                                    f"Added {type_var.get()} - {entries['Brand:'].get()} {entries['Model:'].get()}")
                messagebox.showinfo("Success", "New device added successfully!")

                popup.destroy()
                self.refresh_inventory()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add device:\n{e}")

        tk.Button(button_frame, text="Save", bg="#16a34a", fg="white", font=("Arial", 11, "bold"),
                  command=save_new_device, padx=30, pady=8).pack(side="left", padx=(180, 10))
        tk.Button(button_frame, text="Cancel", bg="#dc2626", fg="white", font=("Arial", 11, "bold"),
                  command=popup.destroy, padx=30, pady=8).pack(side="left")

    def create_maintenance_tab(self):
        """Show maintenance records with refresh button."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.content_frame, bg="white")
        frame.pack(fill="both", expand=True, padx=12, pady=12)

        # Header with title and refresh button
        header_frame = tk.Frame(frame, bg="white")
        header_frame.pack(fill="x", pady=(0, 10))

        tk.Label(header_frame, text="🧰 Maintenance Records", font=("Arial", 14, "bold"), bg="white").pack(side="left")

        tk.Button(
            header_frame,
            text="🔄 Refresh",
            bg="#0891b2",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.refresh_maintenance_now,
            padx=15,
            pady=5
        ).pack(side="right")

        columns = ("ID", "Type", "Brand", "Model", "Processor", "RAM", "Storage", "Location", "Notes", "Status",
                   "Assigned To")
        self.maintenance_tree = ttk.Treeview(frame, columns=columns, show="headings", height=20)

        for col in columns:
            self.maintenance_tree.heading(col, text=col)
            self.maintenance_tree.column(col, width=100 if col != "Notes" else 150, anchor="center")

        # Add scrollbar
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.maintenance_tree.yview)
        self.maintenance_tree.configure(yscrollcommand=scrollbar.set)

        self.maintenance_tree.pack(side="left", expand=1, fill="both")
        scrollbar.pack(side="right", fill="y")

        self.load_maintenance_data()

    def refresh_maintenance_now(self):
        """Manual refresh for maintenance data."""
        try:
            self.load_maintenance_data()
            messagebox.showinfo("Refreshed", "Maintenance data refreshed successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh:\n{e}")

    def load_maintenance_data(self):
        try:
            if not self.maintenance_tree or not self.maintenance_tree.winfo_exists():
                return

            # Clear existing data
            self.maintenance_tree.delete(*self.maintenance_tree.get_children())

            conn = models.mydatabase()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT DISTINCT status FROM inventory")
                all_statuses = cursor.fetchall()
                print("=== ALL STATUS VALUES IN DATABASE ===")
                for s in all_statuses:
                    print(f"Status: '{s[0]}'")
                print("=====================================")
                cursor.execute("""
                    SELECT device_id, type, brand, model, processor, ram, storage, 
                           location, notes, status, COALESCE(assigned_to, '') as assigned_to
                    FROM inventory
                    WHERE status LIKE '%Maintenance%'
                    ORDER BY device_id ASC
                """)
                data = cursor.fetchall()
                print(f"Found {len(data)} maintenance records")
                cursor.close()
                conn.close()

                if data:
                    for row in data:
                        print(f"Adding row: {row}")
                        self.maintenance_tree.insert("", "end", values=row)
                else:
                    print("No devices currently under maintenance")

                    messagebox.showinfo("No Data", "No devices are currently under maintenance.")

        except Exception as e:
            print("Error loading maintenance data:", e)
            messagebox.showerror("Database Error", f"Failed to load maintenance records:\n{e}")

    def create_reports_tab(self):
        """Reports tab."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.content_frame, padx=10, pady=10, bg="#f8fafc")
        frame.pack(fill="both", expand=True)

        tk.Label(frame, text="📊 Reports", font=("Arial", 16, "bold"), bg="#f8fafc").pack(pady=10)

        text_area = tk.Text(frame, wrap="word", font=("Consolas", 11))
        text_area.pack(expand=1, fill="both", side=tk.RIGHT, padx=10)
        scrollbar = ttk.Scrollbar(frame, command=text_area.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_area.configure(yscrollcommand=scrollbar.set)

        def show_report(report_func):
            text_area.delete(1.0, tk.END)
            report = report_func(self.inventory, self.maintenance, self.assignments, self.current_name)
            text_area.insert(tk.END, report)

        btn_frame = tk.Frame(frame, bg="#f8fafc")
        btn_frame.pack(side=tk.LEFT, fill="y", padx=5)

        tk.Button(btn_frame, text="Inventory Report", width=20, bg="#3182ce", fg="white",
                  command=lambda: show_report(lambda i, m, a, n: reports.generate_inventory_report(i, n))).pack(pady=5)
        tk.Button(btn_frame, text="Maintenance Report", width=20, bg="#2f855a", fg="white",
                  command=lambda: show_report(lambda i, m, a, n: reports.generate_maintenance_report(m, n))).pack(
            pady=5)
        tk.Button(btn_frame, text="Cost Report", width=20, bg="#d69e2e", fg="white",
                  command=lambda: show_report(lambda i, m, a, n: reports.generate_cost_report(i, m, n))).pack(pady=5)
        tk.Button(btn_frame, text="Decision Report", width=20, bg="#805ad5", fg="white",
                  command=lambda: show_report(lambda i, m, a, n: reports.generate_decision_report(i, m, n))).pack(
            pady=5)
        tk.Button(btn_frame, text="Summary Report", width=20, bg="#4a5568", fg="white",
                  command=lambda: show_report(lambda i, m, a, n: reports.generate_summary_report(i, m, a, n))).pack(
            pady=5)
        tk.Button(btn_frame, text="💾 Save Report", width=20, bg="#2b6cb0", fg="white", font=("Arial", 10, "bold"),
                  command=lambda: utils.save_report_to_file(text_area.get("1.0", tk.END))).pack(pady=10)

    def create_logs_tab(self):
        """Display system activity logs."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.content_frame, bg="white")
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        tk.Label(frame, text="📜 Activity Logs", font=("Arial", 14, "bold"), bg="white").pack(anchor="w", pady=(0, 10))

        columns = ("ID", "User ID", "Action", "Details", "Timestamp")
        self.logs_tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col in columns:
            self.logs_tree.heading(col, text=col)
            self.logs_tree.column(col, width=160)
        self.logs_tree.pack(expand=1, fill="both")

        self.load_logs_data()

    def load_logs_data(self):
        """Auto-refresh logs safely."""
        try:
            if not self.logs_tree or not self.logs_tree.winfo_exists():
                return

            logs = models.fetch_logs()
            self.logs_tree.delete(*self.logs_tree.get_children())
            for log in logs:
                self.logs_tree.insert("", "end", values=log)

            self.logs_refresh_job = self.root.after(5000, self.load_logs_data)

        except tk.TclError as e:
            if "invalid command name" not in str(e):
                print("Error in load_logs:", e)
        except Exception as e:
            print("Error in load_logs:", e)

    def create_charts_tab(self):
        """Charts tab for visual analysis."""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.content_frame, bg="#f8fafc")
        frame.pack(fill="both", expand=True, padx=15, pady=15)

        tk.Label(frame, text="📈 Visual Data Analysis", font=("Arial", 16, "bold"), bg="#f8fafc").pack(pady=15)
        btn_frame = tk.Frame(frame, bg="#f8fafc")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="Device Status Chart", bg="#3182ce", fg="white", width=20,
                  command=self.show_status_chart).grid(row=0, column=0, padx=10, pady=10)
        tk.Button(btn_frame, text="Device Types Chart", bg="#2f855a", fg="white", width=20,
                  command=self.show_type_chart).grid(row=0, column=1, padx=10, pady=10)
        tk.Button(btn_frame, text="Devices by Location", bg="#d69e2e", fg="white", width=20,
                  command=self.show_location_chart).grid(row=1, column=0, padx=10, pady=10)
        tk.Button(btn_frame, text="Cost Distribution", bg="#805ad5", fg="white", width=20,
                  command=self.show_cost_chart).grid(row=1, column=1, padx=10, pady=10)

    def show_status_chart(self):
        """Show device status distribution chart."""
        models.log_activity(self.current_user_id, "View Chart", "Opened Device Status Chart")
        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT status FROM inventory")
            statuses = [row["status"] for row in cursor.fetchall()]
            cursor.close()
            conn.close()

            if not statuses:
                messagebox.showinfo("No Data", "No device status data available.")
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
        """Show device type distribution chart."""
        models.log_activity(self.current_user_id, "View Chart", "Opened Device Type Chart")
        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT type FROM inventory")
            types = [row["type"] for row in cursor.fetchall()]
            cursor.close()
            conn.close()

            if not types:
                messagebox.showinfo("No Data", "No device type data available.")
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
        """Show devices by location chart."""
        models.log_activity(self.current_user_id, "View Chart", "Opened Devices by Location Chart")
        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT location FROM inventory WHERE location IS NOT NULL AND location != ''")
            locations = [row["location"] for row in cursor.fetchall()]
            cursor.close()
            conn.close()

            if not locations:
                messagebox.showinfo("No Data", "No location data available.")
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
        """Show cost distribution chart."""
        models.log_activity(self.current_user_id, "View Chart", "Opened Cost Distribution Chart")
        conn = models.mydatabase()
        if conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT brand, cost FROM inventory WHERE cost IS NOT NULL AND cost != ''")
            data = cursor.fetchall()
            cursor.close()
            conn.close()

            if not data:
                messagebox.showinfo("No Data", "No cost data available.")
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
        """Logout the current user and return to login screen."""
        confirm = messagebox.askyesno("Logout", "Are you sure you want to logout?")
        if confirm:
            models.log_activity(self.current_user_id, "Logout", f"User {self.current_name} logged out.")
            self.current_user = None
            self.current_name = "Unknown"
            self.current_user_id = None
            self.current_role = None
            self.create_login_interface()
