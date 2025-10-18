import importlib.util
import sys
import faulthandler
faulthandler.enable()


def check_package(package_name):
    """Check if an optional Python package is installed."""
    spec = importlib.util.find_spec(package_name)
    return spec is not None


MATPLOTLIB_AVAILABLE = check_package('matplotlib')
PANDAS_AVAILABLE = check_package('pandas')
REPORTLAB_AVAILABLE = check_package('reportlab')


def main():
    # Import here to avoid issues if packages are missing
    from PyQt6.QtWidgets import QApplication
    from frontend.gui import CSISApp

    app = QApplication(sys.argv)

    # Set global stylesheet for all tables
    app.setStyleSheet("""
        QTableWidget {
            gridline-color: #d0d0d0;
            background-color: white;
        }
        QTableWidget::item {
            padding: 8px;
            min-height: 30px;
        }
        QTableWidget::item:selected {
            background-color: #0078d4;
            color: white;
        }
        QHeaderView::section {
            background-color: #f0f0f0;
            padding: 8px;
            border: 1px solid #d0d0d0;
            font-weight: bold;
        }
    """)

    window = CSISApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    print("Computer Setup Inventory System - CSIS 2798")
    print("By: Jhonn Crisler C. Lazar")
    print("-" * 50)

    optional_packages = {
        'matplotlib': MATPLOTLIB_AVAILABLE,
        'pandas': PANDAS_AVAILABLE,
        'reportlab': REPORTLAB_AVAILABLE
    }

    missing_packages = [pkg for pkg, available in optional_packages.items() if not available]

    if missing_packages:
        print("Note: Some optional features are disabled due to missing packages:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\nTo enable all features, install missing packages:")
        print(f"pip install {' '.join(missing_packages)}")
        print("\nThe application will run with basic functionality.")
        print("-" * 50)

    print("Starting application...")

    try:
        main()
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        import traceback

        traceback.print_exc()
        input("\nPress Enter to exit...")