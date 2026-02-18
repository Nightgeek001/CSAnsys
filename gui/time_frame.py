"""
Time Response Analysis Frame.

Provides step response, impulse response simulation and
performance metrics display.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
import numpy as np

from core.transfer_function import TransferFunction
from core.time_response import TimeResponseAnalyzer

# Try to import matplotlib for plotting
try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    MATPLOTLIB_AVAILABLE = False


class TimeResponseFrame(ttk.Frame):
    """
    Frame for time-domain response analysis.
    """
    
    def __init__(self, parent, main_window):
        """
        Initialize the time response frame.
        
        Args:
            parent: Parent widget (notebook)
            main_window: Reference to main window
        """
        super().__init__(parent, padding="10")
        
        self.main_window = main_window
        self.current_tf: Optional[TransferFunction] = None
        self.analyzer: Optional[TimeResponseAnalyzer] = None
        
        self._create_control_panel()
        self._create_results_panel()
    
    def _create_control_panel(self):
        """Create simulation control panel."""
        control_frame = ttk.LabelFrame(self, text="Simulation Controls", padding="10")
        control_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        
        # Response type selection
        ttk.Label(control_frame, text="Response Type:").grid(row=0, column=0, sticky="w")
        self.response_type = ttk.Combobox(control_frame, width=15, state="readonly")
        self.response_type['values'] = ('Step', 'Impulse', 'Ramp')
        self.response_type.current(0)
        self.response_type.grid(row=0, column=1, sticky="w", padx=5)
        
        # Time settings
        ttk.Label(control_frame, text="Final Time (s):").grid(row=0, column=2, sticky="w", padx=(20, 5))
        self.t_final_var = tk.StringVar(value="10")
        ttk.Entry(control_frame, textvariable=self.t_final_var, width=10).grid(row=0, column=3, sticky="w")
        
        ttk.Label(control_frame, text="Points:").grid(row=0, column=4, sticky="w", padx=(10, 5))
        self.num_points_var = tk.StringVar(value="1000")
        ttk.Entry(control_frame, textvariable=self.num_points_var, width=8).grid(row=0, column=5, sticky="w")
        
        # Simulate button
        ttk.Button(control_frame, text="Simulate", 
                  command=self._on_simulate).grid(row=0, column=6, padx=(20, 5))
        
        # Configure grid
        for i in range(7):
            control_frame.columnconfigure(i, weight=1 if i == 6 else 0)
    
    def _create_results_panel(self):
        """Create results display panel."""
        # Metrics frame
        metrics_frame = ttk.LabelFrame(self, text="Performance Metrics", padding="10")
        metrics_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 10))
        
        self.metrics_text = tk.Text(metrics_frame, width=40, height=20,
                                   wrap=tk.WORD, font=('Courier New', 10))
        self.metrics_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        metrics_scroll = ttk.Scrollbar(metrics_frame, orient="vertical",
                                     command=self.metrics_text.yview)
        metrics_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.metrics_text.config(yscrollcommand=metrics_scroll.set)
        
        # Plot frame
        plot_frame = ttk.LabelFrame(self, text="Response Plot", padding="10")
        plot_frame.grid(row=1, column=1, sticky="nsew", pady=(0, 10))
        
        if MATPLOTLIB_AVAILABLE:
            self.fig = Figure(figsize=(8, 6), dpi=100)
            self.ax = self.fig.add_subplot(111)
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
    
    def _on_simulate(self):
        """Handle simulate button click."""
        if self.current_tf is None:
            messagebox.showwarning("Warning", "Please enter a transfer function first.")
            return
        
        try:
            t_final = float(self.t_final_var.get())
            num_points = int(self.num_points_var.get())
            
            if t_final <= 0 or num_points <= 0:
                raise ValueError("Time and points must be positive")
            
            self.analyzer = TimeResponseAnalyzer(self.current_tf)
            
            response_type = self.response_type.get()
            
            if response_type == 'Step':
                t, y = self.analyzer.step_response(t_final=t_final, num_points=num_points)
                metrics = self.analyzer.calculate_metrics(t, y)
            elif response_type == 'Impulse':
                t, y = self.analyzer.impulse_response(t_final=t_final, num_points=num_points)
                metrics = {}  # Standard metrics don't apply to impulse
            elif response_type == 'Ramp':
                t, y = self.analyzer.ramp_response(t_final=t_final, num_points=num_points)
                metrics = {}
            else:
                raise ValueError("Unknown response type")
            
            self._display_metrics(metrics, response_type)
            self._plot_response(t, y, response_type)
            
        except Exception as e:
            messagebox.showerror("Error", f"Simulation failed:\n{str(e)}")
    
    def _display_metrics(self, metrics: dict, response_type: str):
        """Display performance metrics."""
        if response_type == 'Step' and metrics:
            info = f"""STEP RESPONSE METRICS
{'='*40}

Rise Time (10%-90%):
  {metrics.get('rise_time', float('nan')):.4g} s

Settling Time (±2%):
  {metrics.get('settling_time', float('nan')):.4g} s

Peak Time:
  {metrics.get('peak_time', float('nan')):.4g} s

Percent Overshoot:
  {metrics.get('percent_overshoot', float('nan')):.2f}%

Steady-State Value:
  {metrics.get('steady_state_value', float('nan')):.6g}

Steady-State Error:
  {metrics.get('steady_state_error', float('nan')):.6g}

THEORETICAL STEADY-STATE ERRORS:
"""
            # Calculate theoretical errors
            if self.analyzer:
                step_error = self.analyzer.steady_state_error('step')
                ramp_error = self.analyzer.steady_state_error('ramp')
                
                info += f"  Step Input: {step_error:.6g}\n"
                info += f"  Ramp Input: {ramp_error:.6g}\n"
        else:
            info = f"""{response_type.upper()} RESPONSE
{'='*40}

Simulation completed successfully.

Note: Standard performance metrics 
(rise time, settling time, etc.) are only 
applicable to step response analysis.

Use Step Response for control system 
performance evaluation.
"""
        
        self.metrics_text.delete(1.0, tk.END)
        self.metrics_text.insert(1.0, info)
    
    def _plot_response(self, t: np.ndarray, y: np.ndarray, response_type: str):
        """Plot the time response."""
        if not MATPLOTLIB_AVAILABLE or self.fig is None:
            return
        
        self.ax.clear()
        
        self.ax.plot(t, y, 'b-', linewidth=2, label=response_type + ' Response')
        self.ax.axhline(y=0, color='k', linestyle='-', linewidth=0.5)
        self.ax.axvline(x=0, color='k', linestyle='-', linewidth=0.5)
        
        # Add grid
        self.ax.grid(True, alpha=0.3)
        
        # Labels
        self.ax.set_xlabel('Time (s)', fontsize=11)
        self.ax.set_ylabel('Amplitude', fontsize=11)
        self.ax.set_title(response_type + ' Response', fontsize=12, fontweight='bold')
        
        # Add legend if there's steady-state value
        if response_type == 'Step':
            self.ax.axhline(y=y[-1], color='r', linestyle='--', 
                           alpha=0.7, label=f'Steady-State: {y[-1]:.4g}')
            self.ax.legend()
        
        self.fig.tight_layout()
        self.canvas.draw()
    
    def on_tf_changed(self, tf: TransferFunction):
        """Handle transfer function change."""
        self.current_tf = tf
        self.analyzer = TimeResponseAnalyzer(tf)
        
        # Auto-simulate
        self._on_simulate()
