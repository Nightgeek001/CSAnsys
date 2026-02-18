"""
Frequency Response Analysis Frame.

Provides Bode plots, stability margins, and frequency-domain analysis.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
import numpy as np

from core.transfer_function import TransferFunction
from core.frequency_response import FrequencyResponseAnalyzer, routh_hurwitz_analysis

# Try to import matplotlib for plotting
try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class FrequencyResponseFrame(ttk.Frame):
    """
    Frame for frequency-domain analysis.
    """
    
    def __init__(self, parent, main_window):
        """
        Initialize the frequency response frame.
        
        Args:
            parent: Parent widget (notebook)
            main_window: Reference to main window
        """
        super().__init__(parent, padding="10")
        
        self.main_window = main_window
        self.current_tf: Optional[TransferFunction] = None
        self.analyzer: Optional[FrequencyResponseAnalyzer] = None
        
        self._create_control_panel()
        self._create_results_panel()
    
    def _create_control_panel(self):
        """Create control panel."""
        control_frame = ttk.LabelFrame(self, text="Analysis Controls", padding="10")
        control_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        
        # Frequency range
        ttk.Label(control_frame, text="Frequency Range (rad/s):").grid(row=0, column=0, sticky="w")
        
        ttk.Label(control_frame, text="Min:").grid(row=0, column=1, sticky="w", padx=(10, 2))
        self.omega_min_var = tk.StringVar(value="0.01")
        ttk.Entry(control_frame, textvariable=self.omega_min_var, width=10).grid(row=0, column=2, sticky="w")
        
        ttk.Label(control_frame, text="Max:").grid(row=0, column=3, sticky="w", padx=(10, 2))
        self.omega_max_var = tk.StringVar(value="1000")
        ttk.Entry(control_frame, textvariable=self.omega_max_var, width=10).grid(row=0, column=4, sticky="w")
        
        # Analyze button
        ttk.Button(control_frame, text="Analyze",
                  command=self._on_analyze).grid(row=0, column=5, padx=(20, 5))
        
        # Configure grid
        for i in range(6):
            control_frame.columnconfigure(i, weight=0)
        control_frame.columnconfigure(5, weight=1)
    
    def _create_results_panel(self):
        """Create results panel with Bode plot and stability info."""
        # Stability info frame
        stability_frame = ttk.LabelFrame(self, text="Stability Analysis", padding="10")
        stability_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        
        self.stability_text = tk.Text(stability_frame, width=40, height=20,
                                     wrap=tk.WORD, font=('Courier New', 10))
        self.stability_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        stability_scroll = ttk.Scrollbar(stability_frame, orient="vertical",
                                       command=self.stability_text.yview)
        stability_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.stability_text.config(yscrollcommand=stability_scroll.set)
        
        # Plot frame
        plot_frame = ttk.LabelFrame(self, text="Bode Plot", padding="10")
        plot_frame.grid(row=1, column=1, sticky="nsew", pady=(0, 10))
        
        if MATPLOTLIB_AVAILABLE:
            self.fig = Figure(figsize=(8, 6), dpi=100)
            
            # Create two subplots for magnitude and phase
            self.ax_mag = self.fig.add_subplot(211)
            self.ax_phase = self.fig.add_subplot(212, sharex=self.ax_mag)
            
            self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
            self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        else:
            ttk.Label(plot_frame,
                     text="Matplotlib not available.\nInstall matplotlib for plotting.",
                     justify=tk.CENTER).pack(expand=True)
            self.fig = None
        
        # Configure grid weights
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)
    
    def _on_analyze(self):
        """Handle analyze button click."""
        if self.current_tf is None:
            messagebox.showwarning("Warning", "Please enter a transfer function first.")
            return
        
        try:
            omega_min = float(self.omega_min_var.get())
            omega_max = float(self.omega_max_var.get())
            
            if omega_min <= 0 or omega_max <= omega_min:
                raise ValueError("Invalid frequency range")
            
            self.analyzer = FrequencyResponseAnalyzer(self.current_tf)
            
            # Generate Bode data
            omega, mag_dB, phase = self.analyzer.bode_data(
                omega_range=(omega_min, omega_max),
                num_points=1000
            )
            
            # Calculate margins
            margins = self.analyzer.calculate_margins()
            
            # Calculate bandwidth and resonant frequency
            bw = self.analyzer.bandwidth()
            wr = self.analyzer.resonant_frequency()
            
            # Routh-Hurwitz analysis
            rh_analysis = routh_hurwitz_analysis(self.current_tf)
            
            self._display_stability_info(margins, bw, wr, rh_analysis)
            self._plot_bode(omega, mag_dB, phase, margins)
            
        except Exception as e:
            messagebox.showerror("Error", f"Analysis failed:\n{str(e)}")
    
    def _display_stability_info(self, margins: dict, bw: Optional[float], 
                                   wr: Optional[float], rh_analysis: dict):
        """Display stability and frequency response information."""
        info = f"""STABILITY MARGINS
{'='*40}

Gain Margin: {f"{margins['gain_margin_dB']:.2f}" if margins['gain_margin_dB'] is not None else 'N/A'} dB
  at frequency: {f"{margins['phase_crossover_freq']:.4g}" if margins['phase_crossover_freq'] is not None else 'N/A'} rad/s

Phase Margin: {f"{margins['phase_margin_deg']:.2f}" if margins['phase_margin_deg'] is not None else 'N/A'} degrees
  at frequency: {f"{margins['gain_crossover_freq']:.4g}" if margins['gain_crossover_freq'] is not None else 'N/A'} rad/s

FREQUENCY CHARACTERISTICS
{'='*40}

Bandwidth: {f"{bw:.4g}" if bw is not None else 'N/A'} rad/s
Resonant Frequency: {f"{wr:.4g}" if wr is not None else 'N/A'} rad/s

BIBO STABILITY (Routh-Hurwitz)
{'='*40}

System is {'STABLE' if rh_analysis['is_stable'] else 'UNSTABLE'}

Messages:
"""
        for msg in rh_analysis['messages']:
            info += f"  • {msg}\n"
        
        info += f"\nPoles in RHP: {rh_analysis['poles_in_rhp']}\n"
        
        info += f"""
Routh Array (First Column):
"""
        routh_array = rh_analysis['routh_array']
        for i in range(routh_array.shape[0]):
            if routh_array[i, 0] != 0:
                info += f"  Row {i}: {routh_array[i, 0]:.6g}\n"
        
        self.stability_text.delete(1.0, tk.END)
        self.stability_text.insert(1.0, info)
    
    def _plot_bode(self, omega: np.ndarray, mag_dB: np.ndarray, 
                   phase: np.ndarray, margins: dict):
        """Plot Bode diagram."""
        if not MATPLOTLIB_AVAILABLE or self.fig is None:
            return
        
        # Clear previous plots
        self.ax_mag.clear()
        self.ax_phase.clear()
        
        # Magnitude plot
        self.ax_mag.semilogx(omega, mag_dB, 'b-', linewidth=2)
        self.ax_mag.axhline(y=0, color='r', linestyle='--', alpha=0.7, label='0 dB')
        
        # Mark gain crossover
        if margins['gain_crossover_freq'] is not None:
            self.ax_mag.axvline(x=margins['gain_crossover_freq'],
                               color='g', linestyle=':', alpha=0.7,
                               label=f'ω_gc = {margins["gain_crossover_freq"]:.3g}')
        
        self.ax_mag.set_ylabel('Magnitude (dB)', fontsize=10)
        self.ax_mag.set_title('Bode Plot', fontsize=11, fontweight='bold')
        self.ax_mag.grid(True, which='both', alpha=0.3)
        self.ax_mag.legend()
        
        # Phase plot
        self.ax_phase.semilogx(omega, phase, 'b-', linewidth=2)
        self.ax_phase.axhline(y=-180, color='r', linestyle='--', alpha=0.7, label='-180°')
        
        # Mark phase crossover
        if margins['phase_crossover_freq'] is not None:
            self.ax_phase.axvline(x=margins['phase_crossover_freq'],
                                 color='orange', linestyle=':', alpha=0.7,
                                 label=f'ω_pc = {margins["phase_crossover_freq"]:.3g}')
        
        self.ax_phase.set_xlabel('Frequency (rad/s)', fontsize=10)
        self.ax_phase.set_ylabel('Phase (degrees)', fontsize=10)
        self.ax_phase.grid(True, which='both', alpha=0.3)
        self.ax_phase.legend()
        
        self.fig.tight_layout()
        self.canvas.draw()
    
    def on_tf_changed(self, tf: TransferFunction):
        """Handle transfer function change."""
        self.current_tf = tf
        self.analyzer = FrequencyResponseAnalyzer(tf)
        
        # Auto-analyze
        self._on_analyze()
