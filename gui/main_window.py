"""
Main Window for Control System Transfer Function Analyzer GUI.

Provides the primary application interface with tabbed panels for:
- Transfer function input and basic analysis
- Time response analysis
- Frequency response analysis
- System design templates
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from core.transfer_function import TransferFunction
from gui.transfer_frame import TransferFunctionFrame
from gui.time_frame import TimeResponseFrame
from gui.frequency_frame import FrequencyResponseFrame
from gui.system_frame import SystemDesignFrame


class MainWindow:
    """
    Main application window with tabbed interface.
    """
    
    def __init__(self, root: Optional[tk.Tk] = None):
        """
        Initialize the main window.
        
        Args:
            root: Tk root window (created if None)
        """
        if root is None:
            self.root = tk.Tk()
        else:
            self.root = root
        
        self.root.title("CSAnsys")
        self.root.geometry("1200x800")
        self.root.minsize(900, 600)
        
        # Current transfer function (shared across tabs)
        self.current_tf: Optional[TransferFunction] = None
        
        self._create_menu()
        self._create_notebook()
        self._create_status_bar()
        
        # Bind resize event
        self.root.bind('<Configure>', self._on_resize)
    
    def _create_menu(self):
        """Create application menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self._on_new)
        file_menu.add_command(label="Exit", command=self._on_exit)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="About", command=self._on_about)
    
    def _create_notebook(self):
        """Create tabbed notebook interface."""
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nsew")
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=0, column=0, sticky="nsew")
        
        # Create tabs
        self.transfer_frame = TransferFunctionFrame(self.notebook, self)
        self.time_frame = TimeResponseFrame(self.notebook, self)
        self.frequency_frame = FrequencyResponseFrame(self.notebook, self)
        self.system_frame = SystemDesignFrame(self.notebook, self)
        
        # Add tabs to notebook
        self.notebook.add(self.transfer_frame, text="Transfer Function")
        self.notebook.add(self.time_frame, text="Time Response")
        self.notebook.add(self.frequency_frame, text="Frequency Response")
        self.notebook.add(self.system_frame, text="System Design")
        
        # Bind tab change event
        self.notebook.bind('<<NotebookTabChanged>>', self._on_tab_changed)
    
    def _create_status_bar(self):
        """Create status bar at bottom of window."""
        self.status_bar = ttk.Label(self.root, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=1, column=0, sticky="ew")
    
    def set_transfer_function(self, tf: TransferFunction):
        """
        Set the current transfer function and notify all tabs.
        
        Args:
            tf: TransferFunction to set as current
        """
        self.current_tf = tf
        self._update_status(f"Transfer Function: {self._tf_to_string(tf)}")
        
        # Notify all frames
        self.transfer_frame.on_tf_changed(tf)
        self.time_frame.on_tf_changed(tf)
        self.frequency_frame.on_tf_changed(tf)
        self.system_frame.on_tf_changed(tf)
    
    def get_transfer_function(self) -> Optional[TransferFunction]:
        """Get the current transfer function."""
        return self.current_tf
    
    def _update_status(self, message: str):
        """Update status bar message."""
        self.status_bar.config(text=message)
    
    def _tf_to_string(self, tf: TransferFunction) -> str:
        """Convert transfer function to compact string representation."""
        num_str = self._poly_to_string(tf.num)
        den_str = self._poly_to_string(tf.den)
        return f"({num_str}) / ({den_str})"
    
    def _poly_to_string(self, coeffs) -> str:
        """Convert polynomial coefficients to string."""
        if len(coeffs) == 0:
            return "0"
        
        terms = []
        degree = len(coeffs) - 1
        
        for i, coef in enumerate(coeffs):
            if abs(coef) < 1e-10:
                continue
            
            power = degree - i
            
            if power == 0:
                term = f"{abs(coef):.3g}"
            elif power == 1:
                term = f"{abs(coef):.3g}s"
            else:
                term = f"{abs(coef):.3g}s^{power}"
            
            if coef < 0:
                terms.append("- " + term)
            else:
                terms.append("+ " + term)
        
        if not terms:
            return "0"
        
        # Remove leading + and join
        result = " ".join(terms)
        if result.startswith("+ "):
            result = result[2:]
        return result
    
    def _on_new(self):
        """Handle New menu command."""
        self.current_tf = None
        self.transfer_frame.clear()
        self._update_status("Ready")
    
    def _on_exit(self):
        """Handle Exit menu command."""
        if messagebox.askokcancel("Exit", "Do you want to exit?"):
            self.root.quit()
    
    def _on_about(self):
        """Handle About menu command."""
        messagebox.showinfo(
            "About",
            "CSAnsys\n\n"
            "Control System Analysis Tool\n"
            "Built with Python, NumPy, and Tkinter"
        )
    
    def _on_tab_changed(self, event):
        """Handle tab change event."""
        tab_id = self.notebook.select()
        tab_text = self.notebook.tab(tab_id, "text")
        self._update_status(f"Current tab: {tab_text}")
    
    def _on_resize(self, event):
        """Handle window resize."""
        # Could implement responsive layout adjustments here
        pass
    
    def run(self):
        """Start the main event loop."""
        self.root.mainloop()


def main():
    """Main entry point for the GUI application."""
    app = MainWindow()
    app.run()


if __name__ == "__main__":
    main()
