# functions/utils.py

import json
import csv
import os
from datetime import datetime
from tkinter import filedialog, messagebox
import pandas as pd


# ============================================================
# ✅ EXPORT INVENTORY DATA
# ============================================================
def export_inventory(inventory_data):
    """
    Export the current inventory list to CSV or JSON format.
    Uses tkinter's file dialog for saving the file.
    """
    if not inventory_data:
        messagebox.showwarning("No Data", "There is no data to export.")
        return

    filename = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv"), ("JSON files", "*.json"), ("All files", "*.*")]
    )
    if not filename:
        return

    try:
        if filename.endswith(".csv"):
            df = pd.DataFrame(inventory_data)
            df.to_csv(filename, index=False)
        elif filename.endswith(".json"):
            export_data = {
                "export_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_devices": len(inventory_data),
                "devices": inventory_data
            }
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(export_data, f, indent=2, default=str)
        else:
            messagebox.showerror("Error", "Unsupported file format.")
            return

        messagebox.showinfo("Export Successful", f"Data exported to:\n{filename}")
    except Exception as e:
        messagebox.showerror("Export Failed", f"An error occurred while exporting:\n{e}")


# ============================================================
# ✅ GENERIC DATA EXPORT (LOGS, REPORTS, ETC.)
# ============================================================
def export_data_as_csv(data, filename_prefix="export"):
    """
    Export any list of dictionaries as CSV.
    """
    if not data:
        messagebox.showwarning("No Data", "There is no data to export.")
        return

    filename = filedialog.asksaveasfilename(
        initialfile=f"{filename_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv")]
    )
    if not filename:
        return

    try:
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        messagebox.showinfo("Success", f"Data exported successfully to {filename}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to export data: {e}")


# ============================================================
# ✅ FILE SAVING FOR REPORT TEXT
# ============================================================
def save_report_to_file(report_text, filename_prefix="report"):
    """
    Save report text (generated reports) to a .txt file.
    """
    if not report_text.strip():
        messagebox.showwarning("Empty Report", "No content to save.")
        return

    filename = filedialog.asksaveasfilename(
        initialfile=f"{filename_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        defaultextension=".txt",
        filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
    )
    if not filename:
        return

    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write(report_text)
        messagebox.showinfo("Saved", f"Report saved to {filename}")
    except Exception as e:
        messagebox.showerror("Error", f"Could not save file: {e}")


# ============================================================
# ✅ HELPER: FORMAT CURRENCY
# ============================================================
def format_currency(value):
    try:
        return f"₱{float(value):,.2f}"
    except (ValueError, TypeError):
        return "₱0.00"


# ============================================================
# ✅ HELPER: TIMESTAMP UTILITY
# ============================================================
def current_timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ============================================================
# ✅ HELPER: CLEAR SCREEN (DEBUGGING)
# ============================================================
def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')
