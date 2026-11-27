import importlib.util
import sys
import faulthandler
faulthandler.enable()


def check_package(package_name):
    """Check if an optional Python package is installed."""
    spec = importlib.util.find_spec(package_name)
    return spec is not None


REQUIRED_PACKAGES = {
    'PyQt6': check_package('PyQt6'),
    'pymysql': check_package('pymysql'),
    'matplotlib': check_package('matplotlib'),
    'pandas': check_package('pandas'),
}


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

    missing_packages = [pkg for pkg, available in REQUIRED_PACKAGES.items() if not available]

    if missing_packages:
        print("Missing required packages:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\nInstall the project dependencies with:")
        print("pip install -r requirements.txt")
        print("-" * 50)
        sys.exit(1)

    print("Starting application...")

    try:
        main()
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        import traceback

        traceback.print_exc()
        input("\nPress Enter to exit...")
