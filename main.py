"""
Control System Transfer Function Analyzer

Main entry point for the application.

This application provides a GUI for analyzing control system transfer functions
including time response, frequency response, and system design tools.

Usage:
    python main.py

Requirements:
    - numpy
    - scipy
    - matplotlib (optional, for plotting)
"""

import sys
import tkinter as tk
from tkinter import messagebox


def check_dependencies():
    """Check if required dependencies are available."""
    missing = []
    
    try:
        import numpy
    except ImportError:
        missing.append("numpy")
    
    try:
        import scipy
    except ImportError:
        missing.append("scipy")
    
    # matplotlib is optional
    try:
        import matplotlib
    except ImportError:
        print("Warning: matplotlib not available. Plots will be disabled.")
    
    if missing:
        deps_str = ", ".join(missing)
        messagebox.showerror(
            "Missing Dependencies",
            f"The following required packages are missing:\n{deps_str}\n\n"
            f"Please install them using:\npip install {deps_str}"
        )
        return False
    
    return True


def main():
    """Main application entry point."""
    # Check dependencies first
    if not check_dependencies():
        sys.exit(1)
    
    try:
        # Import and run the GUI
        from gui.main_window import MainWindow
        
        app = MainWindow()
        app.run()
        
    except Exception as e:
        messagebox.showerror(
            "Application Error",
            f"Failed to start application:\n{str(e)}"
        )
        raise


if __name__ == "__main__":
    main()
