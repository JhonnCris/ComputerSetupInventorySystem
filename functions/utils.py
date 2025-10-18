# functions/utils.py

import json
import os
import pandas as pd
from datetime import datetime
from PyQt6.QtWidgets import QFileDialog, QMessageBox


# ============================================================
# ✅ EXPORT INVENTORY DATA
# ============================================================
def export_inventory(inventory_data, parent=None):
    """
    Export the current inventory list to CSV or JSON format.
    """
    if not inventory_data:
        QMessageBox.warning(parent, "No Data", "There is no data to export.")
        return

    dialog = QFileDialog(parent)
    filename, _ = dialog.getSaveFileName(
        parent,
        "Save Inventory Data",
        "",
        "CSV Files (*.csv);;JSON Files (*.json);;All Files (*.*)"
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
            QMessageBox.critical(parent, "Error", "Unsupported file format.")
            return

        QMessageBox.information(parent, "Export Successful", f"Data exported to:\n{filename}")
    except Exception as e:
        QMessageBox.critical(parent, "Export Failed", f"An error occurred while exporting:\n{e}")


# ============================================================
# ✅ GENERIC DATA EXPORT (LOGS, REPORTS, ETC.)
# ============================================================
def export_data_as_csv(data, parent=None, filename_prefix="export"):
    """
    Export any list of dictionaries as CSV.
    """
    if not data:
        QMessageBox.warning(parent, "No Data", "There is no data to export.")
        return

    dialog = QFileDialog(parent)
    filename, _ = dialog.getSaveFileName(
        parent,
        "Export Data",
        f"{filename_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        "CSV Files (*.csv)"
    )

    if not filename:
        return

    try:
        df = pd.DataFrame(data)
        df.to_csv(filename, index=False)
        QMessageBox.information(parent, "Success", f"Data exported successfully to {filename}")
    except Exception as e:
        QMessageBox.critical(parent, "Error", f"Failed to export data: {e}")


# ============================================================
# ✅ FILE SAVING FOR REPORT TEXT
# ============================================================
def save_report_to_file(report_text, parent=None, filename_prefix="report"):
    """
    Save report text (generated reports) to a .txt file.
    """
    if not report_text.strip():
        QMessageBox.warning(parent, "Empty Report", "No content to save.")
        return

    dialog = QFileDialog(parent)
    filename, _ = dialog.getSaveFileName(
        parent,
        "Save Report",
        f"{filename_prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        "Text Files (*.txt);;All Files (*.*)"
    )

    if not filename:
        return

    try:
        with open(filename, "w", encoding="utf-8") as file:
            file.write(report_text)
        QMessageBox.information(parent, "Saved", f"Report saved to {filename}")
    except Exception as e:
        QMessageBox.critical(parent, "Error", f"Could not save file: {e}")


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
# ✅ HELPER: CLEAR CONSOLE (DEBUGGING)
# ============================================================
def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')
