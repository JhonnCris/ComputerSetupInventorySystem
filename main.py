import importlib.util
import tkinter as tk
from frontend.gui import CSISApp


def check_package(package_name):
    spec = importlib.util.find_spec(package_name)
    return spec is not None


MATPLOTLIB_AVAILABLE = check_package('matplotlib')
PANDAS_AVAILABLE = check_package('pandas')
REPORTLAB_AVAILABLE = check_package('reportlab')


def main():
    """Start the Computer Setup Inventory System (CSIS) application."""
    root = tk.Tk()
    app = CSISApp(root)
    root.mainloop()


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
    main()
