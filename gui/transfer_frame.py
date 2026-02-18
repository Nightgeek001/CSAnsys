"""
Transfer Function Input and Analysis Frame.

Allows users to input numerator and denominator coefficients,
displays basic transfer function properties.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List

from core.transfer_function import TransferFunction


class TransferFunctionFrame(ttk.Frame):
    """
    Frame for transfer function input and basic analysis.
    """
    
    def __init__(self, parent, main_window):
        """
        Initialize the transfer function frame.
        
        Args:
            parent: Parent widget (notebook)
            main_window: Reference to main window for callbacks
        """
        super().__init__(parent, padding="10")
        
        self.main_window = main_window
        self.current_tf: Optional[TransferFunction] = None
        
        self._create_input_section()
        self._create_results_section()
    
    def _create_input_section(self):
        """Create coefficient input section."""
        # Input frame
        input_frame = ttk.LabelFrame(self, text="Transfer Function Input", padding="10")
        input_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        
        # Instructions
        ttk.Label(input_frame, 
                 text="Enter coefficients as comma-separated values (highest power first):",
                 wraplength=600).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 5))
        
        ttk.Label(input_frame,
                 text="Example: For s^2 + 3s + 2, enter: 1, 3, 2",
                 foreground="gray").grid(row=1, column=0, columnspan=3, sticky="w", pady=(0, 10))
        
        # Numerator input
        ttk.Label(input_frame, text="Numerator Coefficients:", 
                 font=('TkDefaultFont', 10, 'bold')).grid(row=2, column=0, sticky="w")
        
        self.num_entry = ttk.Entry(input_frame, width=50)
        self.num_entry.grid(row=2, column=1, sticky="ew", padx=5)
        self.num_entry.insert(0, "1")  # Default: 1 (unity gain)
        
        ttk.Label(input_frame, text="[a_n, a_{n-1}, ..., a_0]").grid(row=2, column=2, sticky="w")
        
        # Denominator input
        ttk.Label(input_frame, text="Denominator Coefficients:", 
                 font=('TkDefaultFont', 10, 'bold')).grid(row=3, column=0, sticky="w", pady=5)
        
        self.den_entry = ttk.Entry(input_frame, width=50)
        self.den_entry.grid(row=3, column=1, sticky="ew", padx=5, pady=5)
        self.den_entry.insert(0, "1, 1")  # Default: s + 1 (first-order)
        
        ttk.Label(input_frame, text="[b_m, b_{m-1}, ..., b_0]").grid(row=3, column=2, sticky="w")
        
        # Buttons
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=10)
        
        ttk.Button(button_frame, text="Analyze", 
                  command=self._on_analyze).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", 
                  command=self._on_clear).pack(side=tk.LEFT, padx=5)
        
        # Examples dropdown
        ttk.Label(button_frame, text="Quick Examples:").pack(side=tk.LEFT, padx=(20, 5))
        self.example_var = tk.StringVar()
        example_combo = ttk.Combobox(button_frame, textvariable=self.example_var, 
                                    width=25, state="readonly")
        example_combo['values'] = (
            "Select Example...",
            "First Order: 1/(s+1)",
            "Second Order Underdamped",
            "Second Order Overdamped",
            "Integrator: 1/s",
            "Differentiator: s",
            "Lead Compensator",
            "Lag Compensator"
        )
        example_combo.current(0)
        example_combo.pack(side=tk.LEFT, padx=5)
        example_combo.bind('<<ComboboxSelected>>', self._on_example_selected)
        
        # Configure grid weights
        input_frame.columnconfigure(1, weight=1)
    
    def _create_results_section(self):
        """Create results display section."""
        # Results frame
        results_frame = ttk.LabelFrame(self, text="Transfer Function Analysis", padding="10")
        results_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, 10))
        
        # Left column: Basic properties
        basic_frame = ttk.LabelFrame(results_frame, text="Basic Properties", padding="5")
        basic_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        self.basic_text = tk.Text(basic_frame, width=40, height=15, 
                                 wrap=tk.WORD, font=('Courier New', 10))
        self.basic_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        basic_scroll = ttk.Scrollbar(basic_frame, orient="vertical", 
                                   command=self.basic_text.yview)
        basic_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.basic_text.config(yscrollcommand=basic_scroll.set)
        
        # Right column: Poles and Zeros
        poles_frame = ttk.LabelFrame(results_frame, text="Poles and Zeros", padding="5")
        poles_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        self.poles_text = tk.Text(poles_frame, width=40, height=15,
                                 wrap=tk.WORD, font=('Courier New', 10))
        self.poles_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        poles_scroll = ttk.Scrollbar(poles_frame, orient="vertical",
                                    command=self.poles_text.yview)
        poles_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.poles_text.config(yscrollcommand=poles_scroll.set)
        
        # Transfer function display
        tf_frame = ttk.LabelFrame(results_frame, text="Transfer Function Display", padding="5")
        tf_frame.grid(row=1, column=0, columnspan=2, sticky="ew", padx=5, pady=5)
        
        self.tf_display = tk.Text(tf_frame, width=80, height=5,
                                wrap=tk.WORD, font=('Courier New', 11))
        self.tf_display.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        tf_scroll = ttk.Scrollbar(tf_frame, orient="vertical",
                                 command=self.tf_display.yview)
        tf_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tf_display.config(yscrollcommand=tf_scroll.set)
        
        # Configure grid weights
        results_frame.columnconfigure(0, weight=1)
        results_frame.columnconfigure(1, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(1, weight=1)
    
    def _parse_coefficients(self, text: str) -> List[float]:
        """Parse comma-separated coefficient string."""
        if not text.strip():
            raise ValueError("Empty coefficient string")
        
        try:
            # Split by comma and convert to float
            coeffs = [float(x.strip()) for x in text.split(',')]
            return coeffs
        except ValueError:
            raise ValueError("Invalid coefficient format. Use comma-separated numbers.")
    
    def _on_analyze(self):
        """Handle analyze button click."""
        try:
            num_coeffs = self._parse_coefficients(self.num_entry.get())
            den_coeffs = self._parse_coefficients(self.den_entry.get())
            
            # Create transfer function
            tf = TransferFunction(num_coeffs, den_coeffs)
            self.current_tf = tf
            
            # Update main window (notifies other tabs)
            self.main_window.set_transfer_function(tf)
            
            # Display results
            self._display_results(tf)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to analyze transfer function:\n{str(e)}")
    
    def _display_results(self, tf: TransferFunction):
        """Display analysis results."""
        # Basic properties
        basic_info = f"""System Order: {tf.order}
Numerator Order: {tf.num_order}
Proper System: {tf.is_proper()}
Strictly Proper: {tf.is_strictly_proper()}
BIBO Stable: {tf.is_stable()}

DC Gain (Kp): {tf.dc_gain:.6g}

Time Constants:
"""
        
        tc = tf.get_time_constants()
        if tc['time_constant'] is not None:
            basic_info += f"  Dominant: {tc['time_constant']:.4g} s\n"
            basic_info += f"  All: {[f'{t:.4g}' for t in tc['all_time_constants']]}\n"
        else:
            basic_info += "  Not applicable for unstable system\n"
        
        # Second-order info if applicable
        if tf.order == 2:
            so = tf.get_natural_frequency_damping()
            if so['wn'] is not None:
                basic_info += f"\nNatural Frequency (wn): {so['wn']:.4g} rad/s\n"
                basic_info += f"Damping Ratio (zeta): {so['zeta']:.4g}\n"
                
                zeta = so['zeta']
                if zeta < 1:
                    wd = so['wn'] * (1 - zeta**2)**0.5
                    basic_info += f"Damped Frequency: {wd:.4g} rad/s\n"
                    basic_info += f"System Type: Underdamped\n"
                elif zeta == 1:
                    basic_info += f"System Type: Critically Damped\n"
                else:
                    basic_info += f"System Type: Overdamped\n"
        
        self.basic_text.delete(1.0, tk.END)
        self.basic_text.insert(1.0, basic_info)
        
        # Poles and zeros
        poles_zeros_info = f"""ZEROS (Numerator Roots):
"""
        zeros = tf.zeros
        if len(zeros) > 0:
            for i, z in enumerate(zeros):
                if abs(z.imag) < 1e-10:
                    poles_zeros_info += f"  z{i}: {z.real:.6g}\n"
                else:
                    poles_zeros_info += f"  z{i}: {z.real:.6g} {'+' if z.imag > 0 else '-'} {abs(z.imag):.6g}j\n"
        else:
            poles_zeros_info += "  No finite zeros\n"
        
        poles_zeros_info += f"\nPOLES (Denominator Roots):\n"
        poles = tf.poles
        for i, p in enumerate(poles):
            stability = "STABLE" if p.real < 0 else "UNSTABLE" if p.real > 0 else "MARGINALLY STABLE"
            if abs(p.imag) < 1e-10:
                poles_zeros_info += f"  p{i}: {p.real:.6g} ({stability})\n"
            else:
                sign = '+' if p.imag > 0 else '-'
                poles_zeros_info += f"  p{i}: {p.real:.6g} {sign} {abs(p.imag):.6g}j ({stability})\n"
        
        self.poles_text.delete(1.0, tk.END)
        self.poles_text.insert(1.0, poles_zeros_info)
        
        # Transfer function display
        num_str = str(tf.numerator).replace('\n', ' ')
        den_str = str(tf.denominator).replace('\n', ' ')
        
        max_len = max(len(num_str), len(den_str))
        separator = '-' * max_len
        
        tf_str = f"Numerator:\n{num_str}\n\nDenominator:\n{den_str}\n\nH(s) =\n{num_str}\n{separator}\n{den_str}"
        
        self.tf_display.delete(1.0, tk.END)
        self.tf_display.insert(1.0, tf_str)
    
    def _on_clear(self):
        """Handle clear button click."""
        self.num_entry.delete(0, tk.END)
        self.num_entry.insert(0, "1")
        self.den_entry.delete(0, tk.END)
        self.den_entry.insert(0, "1, 1")
        
        self.basic_text.delete(1.0, tk.END)
        self.poles_text.delete(1.0, tk.END)
        self.tf_display.delete(1.0, tk.END)
        
        self.current_tf = None
    
    def _on_example_selected(self, event):
        """Handle example selection."""
        selection = self.example_var.get()
        
        examples = {
            "First Order: 1/(s+1)": ("1", "1, 1"),
            "Second Order Underdamped": ("1", "1, 0.5, 1"),
            "Second Order Overdamped": ("1", "1, 3, 2"),
            "Integrator: 1/s": ("1", "1, 0"),
            "Differentiator: s": ("1, 0", "1"),
            "Lead Compensator": ("1, 2", "1, 5"),
            "Lag Compensator": ("1, 0.5", "1, 0.1")
        }
        
        if selection in examples:
            num, den = examples[selection]
            self.num_entry.delete(0, tk.END)
            self.num_entry.insert(0, num)
            self.den_entry.delete(0, tk.END)
            self.den_entry.insert(0, den)
            self._on_analyze()
    
    def on_tf_changed(self, tf: TransferFunction):
        """Handle transfer function change from other tabs."""
        self.current_tf = tf
        
        # Update input fields
        self.num_entry.delete(0, tk.END)
        self.num_entry.insert(0, ", ".join(map(str, tf.num)))
        
        self.den_entry.delete(0, tk.END)
        self.den_entry.insert(0, ", ".join(map(str, tf.den)))
        
        # Display results
        self._display_results(tf)
    
    def clear(self):
        """Clear all inputs and results."""
        self._on_clear()
