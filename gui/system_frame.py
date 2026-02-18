"""
System Design Frame.

Provides pre-configured system templates (motor, thermal, cruise control)
and PID tuning guidelines.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from core.transfer_function import TransferFunction
from core.system_design import SystemLibrary, PIDTuner, get_system_info


class SystemDesignFrame(ttk.Frame):
    """
    Frame for system templates and PID tuning.
    """
    
    def __init__(self, parent, main_window):
        """
        Initialize the system design frame.
        
        Args:
            parent: Parent widget (notebook)
            main_window: Reference to main window
        """
        super().__init__(parent, padding="10")
        
        self.main_window = main_window
        self.current_tf: Optional[TransferFunction] = None
        
        self._create_system_templates_section()
        self._create_pid_tuning_section()
        self._create_system_info_section()
    
    def _create_system_templates_section(self):
        """Create system templates section."""
        templates_frame = ttk.LabelFrame(self, text="System Templates", padding="10")
        templates_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 10))
        
        # Template selection
        ttk.Label(templates_frame, text="Select System:").grid(row=0, column=0, sticky="w")
        
        self.template_var = ttk.Combobox(templates_frame, width=25, state="readonly")
        self.template_var['values'] = (
            "DC Motor Speed Control",
            "Thermal System",
            "Cruise Control",
            "DC-DC Buck Converter",
            "RLC Circuit",
            "Mass-Spring-Damper"
        )
        self.template_var.current(0)
        self.template_var.grid(row=0, column=1, sticky="w", padx=5)
        self.template_var.bind('<<ComboboxSelected>>', self._on_template_changed)
        
        # Parameters frame
        self.params_frame = ttk.LabelFrame(templates_frame, text="Parameters", padding="10")
        self.params_frame.grid(row=1, column=0, columnspan=3, sticky="nsew", pady=10)
        
        # Parameter entries (will be updated based on template)
        self.param_entries = {}
        self._create_motor_params()
        
        # Create button
        ttk.Button(templates_frame, text="Create Transfer Function",
                  command=self._on_create_template).grid(row=2, column=0, columnspan=2, pady=5)
        
        # Configure grid
        templates_frame.columnconfigure(1, weight=1)
    
    def _create_pid_tuning_section(self):
        """Create PID tuning section."""
        pid_frame = ttk.LabelFrame(self, text="PID Tuning", padding="10")
        pid_frame.grid(row=0, column=1, sticky="nsew", pady=(0, 10), padx=(10, 0))
        
        # Tuning method
        ttk.Label(pid_frame, text="Tuning Method:").grid(row=0, column=0, sticky="w")
        
        self.tuning_method = ttk.Combobox(pid_frame, width=20, state="readonly")
        self.tuning_method['values'] = (
            'Ziegler-Nichols (Step)',
            'Ziegler-Nichols (Frequency)',
            'ITAE - First Order',
            'ITAE - Underdamped 2nd',
            'ITAE - Overdamped 2nd'
        )
        self.tuning_method.current(0)
        self.tuning_method.grid(row=0, column=1, sticky="w", padx=5)
        
        # Additional parameters for frequency method
        ttk.Label(pid_frame, text="Ku (Ultimate Gain):").grid(row=1, column=0, sticky="w", pady=2)
        self.ku_var = tk.StringVar(value="10")
        ttk.Entry(pid_frame, textvariable=self.ku_var, width=10).grid(row=1, column=1, sticky="w", pady=2)
        
        ttk.Label(pid_frame, text="Tu (Ultimate Period, s):").grid(row=2, column=0, sticky="w", pady=2)
        self.tu_var = tk.StringVar(value="2")
        ttk.Entry(pid_frame, textvariable=self.tu_var, width=10).grid(row=2, column=1, sticky="w", pady=2)
        
        # Tune button
        ttk.Button(pid_frame, text="Calculate PID",
                  command=self._on_calculate_pid).grid(row=3, column=0, columnspan=2, pady=10)
        
        # Results
        self.pid_results = tk.Text(pid_frame, width=35, height=10,
                                  wrap=tk.WORD, font=('Courier New', 10))
        self.pid_results.grid(row=4, column=0, columnspan=2, sticky="nsew")
        
        pid_frame.columnconfigure(1, weight=1)
        pid_frame.rowconfigure(4, weight=1)
    
    def _create_system_info_section(self):
        """Create system information section."""
        info_frame = ttk.LabelFrame(self, text="System Characteristics", padding="10")
        info_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=(0, 10))
        
        self.info_text = tk.Text(info_frame, width=80, height=15,
                                wrap=tk.WORD, font=('Courier New', 10))
        self.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        info_scroll = ttk.Scrollbar(info_frame, orient="vertical",
                                  command=self.info_text.yview)
        info_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.info_text.config(yscrollcommand=info_scroll.set)
        
        # Configure grid
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)
    
    def _create_motor_params(self):
        """Create parameter entries for motor template."""
        # Clear previous entries
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.param_entries.clear()
        
        # Motor parameters
        params = [
            ('J', 'Moment of Inertia (kg.m^2)', '0.01'),
            ('b', 'Viscous Friction (N.m.s/rad)', '0.1'),
            ('K', 'Motor Constant (V/(rad/s))', '0.01'),
            ('R', 'Armature Resistance (Ohms)', '1.0'),
            ('L', 'Armature Inductance (H)', '0.5')
        ]
        
        for i, (key, label, default) in enumerate(params):
            ttk.Label(self.params_frame, text=label).grid(row=i, column=0, sticky="w")
            var = tk.StringVar(value=default)
            ttk.Entry(self.params_frame, textvariable=var, width=10).grid(row=i, column=1, padx=5)
            self.param_entries[key] = var
    
    def _create_thermal_params(self):
        """Create parameter entries for thermal template."""
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.param_entries.clear()
        
        params = [
            ('C_th', 'Thermal Capacitance (J/K)', '1000'),
            ('R_th', 'Thermal Resistance (K/W)', '10')
        ]
        
        for i, (key, label, default) in enumerate(params):
            ttk.Label(self.params_frame, text=label).grid(row=i, column=0, sticky="w")
            var = tk.StringVar(value=default)
            ttk.Entry(self.params_frame, textvariable=var, width=10).grid(row=i, column=1, padx=5)
            self.param_entries[key] = var
    
    def _create_cruise_params(self):
        """Create parameter entries for cruise control template."""
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.param_entries.clear()
        
        params = [
            ('m', 'Vehicle Mass (kg)', '1000'),
            ('b', 'Damping Coefficient (N.s/m)', '50'),
            ('Kp_engine', 'Engine Force Constant (N/V)', '500')
        ]
        
        for i, (key, label, default) in enumerate(params):
            ttk.Label(self.params_frame, text=label).grid(row=i, column=0, sticky="w")
            var = tk.StringVar(value=default)
            ttk.Entry(self.params_frame, textvariable=var, width=10).grid(row=i, column=1, padx=5)
            self.param_entries[key] = var
    
    def _create_converter_params(self):
        """Create parameter entries for DC-DC converter template."""
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.param_entries.clear()
        
        params = [
            ('L', 'Inductance (H)', '0.001'),
            ('C', 'Capacitance (F)', '0.0001'),
            ('R_load', 'Load Resistance (Ohms)', '10'),
            ('D', 'Duty Cycle (0-1)', '0.5'),
            ('Vin', 'Input Voltage (V)', '12')
        ]
        
        for i, (key, label, default) in enumerate(params):
            ttk.Label(self.params_frame, text=label).grid(row=i, column=0, sticky="w")
            var = tk.StringVar(value=default)
            ttk.Entry(self.params_frame, textvariable=var, width=10).grid(row=i, column=1, padx=5)
            self.param_entries[key] = var
    
    def _create_rlc_params(self):
        """Create parameter entries for RLC circuit template."""
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.param_entries.clear()
        
        params = [
            ('R', 'Resistance (Ohms)', '10'),
            ('L', 'Inductance (H)', '0.001'),
            ('C', 'Capacitance (F)', '0.0001')
        ]
        
        for i, (key, label, default) in enumerate(params):
            ttk.Label(self.params_frame, text=label).grid(row=i, column=0, sticky="w")
            var = tk.StringVar(value=default)
            ttk.Entry(self.params_frame, textvariable=var, width=10).grid(row=i, column=1, padx=5)
            self.param_entries[key] = var
    
    def _create_msd_params(self):
        """Create parameter entries for mass-spring-damper template."""
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.param_entries.clear()
        
        params = [
            ('m', 'Mass (kg)', '1'),
            ('c', 'Damping (N.s/m)', '0.5'),
            ('k', 'Stiffness (N/m)', '10')
        ]
        
        for i, (key, label, default) in enumerate(params):
            ttk.Label(self.params_frame, text=label).grid(row=i, column=0, sticky="w")
            var = tk.StringVar(value=default)
            ttk.Entry(self.params_frame, textvariable=var, width=10).grid(row=i, column=1, padx=5)
            self.param_entries[key] = var
    
    def _on_template_changed(self, event):
        """Handle template selection change."""
        selection = self.template_var.get()
        
        if selection == "DC Motor Speed Control":
            self._create_motor_params()
        elif selection == "Thermal System":
            self._create_thermal_params()
        elif selection == "Cruise Control":
            self._create_cruise_params()
        elif selection == "DC-DC Buck Converter":
            self._create_converter_params()
        elif selection == "RLC Circuit":
            self._create_rlc_params()
        elif selection == "Mass-Spring-Damper":
            self._create_msd_params()
    
    def _on_create_template(self):
        """Handle create transfer function from template."""
        try:
            selection = self.template_var.get()
            params = {k: float(v.get()) for k, v in self.param_entries.items()}
            
            if selection == "DC Motor Speed Control":
                tf = SystemLibrary.motor_speed_control(**params)
            elif selection == "Thermal System":
                tf = SystemLibrary.thermal_system(**params)
            elif selection == "Cruise Control":
                tf = SystemLibrary.cruise_control(**params)
            elif selection == "DC-DC Buck Converter":
                tf = SystemLibrary.dc_dc_converter(**params)
            elif selection == "RLC Circuit":
                tf = SystemLibrary.rlc_circuit(**params)
            elif selection == "Mass-Spring-Damper":
                tf = SystemLibrary.mass_spring_damper(**params)
            else:
                raise ValueError("Unknown template")
            
            self.main_window.set_transfer_function(tf)
            self._display_system_info(tf)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create system:\n{str(e)}")
    
    def _on_calculate_pid(self):
        """Handle PID calculation."""
        if self.current_tf is None:
            messagebox.showwarning("Warning", "Please enter a transfer function first.")
            return
        
        try:
            method = self.tuning_method.get()
            
            if method == 'Ziegler-Nichols (Step)':
                result = PIDTuner.ziegler_nichols_step_response(self.current_tf)
            elif method == 'Ziegler-Nichols (Frequency)':
                Ku = float(self.ku_var.get())
                Tu = float(self.tu_var.get())
                result = PIDTuner.ziegler_nichols_frequency(Ku, Tu)
            elif method == 'ITAE - First Order':
                tc = self.current_tf.get_time_constants()
                if tc['time_constant'] is None:
                    raise ValueError("Cannot determine time constant")
                result = PIDTuner.itae_tuning('first_order', tc['time_constant'], 
                                              self.current_tf.dc_gain)
            elif method == 'ITAE - Underdamped 2nd':
                tc = self.current_tf.get_time_constants()
                if tc['time_constant'] is None:
                    raise ValueError("Cannot determine time constant")
                result = PIDTuner.itae_tuning('second_order_under', tc['time_constant'],
                                              self.current_tf.dc_gain)
            elif method == 'ITAE - Overdamped 2nd':
                tc = self.current_tf.get_time_constants()
                if tc['time_constant'] is None:
                    raise ValueError("Cannot determine time constant")
                result = PIDTuner.itae_tuning('second_order_over', tc['time_constant'],
                                              self.current_tf.dc_gain)
            else:
                raise ValueError("Unknown tuning method")
            
            self._display_pid_results(result)
            
        except Exception as e:
            messagebox.showerror("Error", f"PID calculation failed:\n{str(e)}")
    
    def _display_pid_results(self, result: dict):
        """Display PID tuning results."""
        info = f"""PID PARAMETERS
{'='*35}

Kp (Proportional): {result.get('Kp', 0):.4g}
Ki (Integral): {result.get('Ki', 0):.4g}
Kd (Derivative): {result.get('Kd', 0):.4g}

Controller Form:
C(s) = Kp + Ki/s + Kd*s

"""
        
        # Add additional info based on method
        if 'Ti' in result:
            info += f"Integral Time (Ti): {result['Ti']:.4g} s\n"
        if 'Td' in result:
            info += f"Derivative Time (Td): {result['Td']:.4g} s\n"
        
        if 'K' in result and 'T' in result and 'L' in result:
            info += f"""
Process Parameters (ZN Step):
  Gain (K): {result['K']:.4g}
  Time Const (T): {result['T']:.4g} s
  Dead Time (L): {result['L']:.4g} s
"""
        
        if 'Ku' in result and 'Tu' in result:
            info += f"""
Process Parameters (ZN Freq):
  Ultimate Gain (Ku): {result['Ku']:.4g}
  Ultimate Period (Tu): {result['Tu']:.4g} s
"""
        
        self.pid_results.delete(1.0, tk.END)
        self.pid_results.insert(1.0, info)
    
    def _display_system_info(self, tf: TransferFunction):
        """Display comprehensive system information."""
        info = get_system_info(tf)
        
        text = f"""SYSTEM CHARACTERISTICS
{'='*50}

Order: {info['order']}
Proper: {'Yes' if info['proper'] else 'No'}
Strictly Proper: {'Yes' if info['strictly_proper'] else 'No'}
BIBO Stable: {'Yes' if info['stable'] else 'No'}

DC Gain: {info['dc_gain']:.6g}

TIME CONSTANTS:
"""
        
        if info['time_constant'] is not None:
            text += f"  Dominant: {info['time_constant']:.4g} s\n"
        else:
            text += "  Not applicable\n"
        
        if 'natural_frequency' in info and info['natural_frequency'] is not None:
            text += f"""
SECOND-ORDER CHARACTERISTICS:
  Natural Frequency (wn): {info['natural_frequency']:.4g} rad/s
  Damping Ratio (zeta): {info['damping_ratio']:.4g}
  Type: {info.get('damping_type', 'N/A')}
"""
            if 'damped_frequency' in info:
                text += f"  Damped Frequency: {info['damped_frequency']:.4g} rad/s\n"
        
        text += f"""
POLES:
"""
        for i, p in enumerate(info['poles']):
            if abs(p.imag) < 1e-10:
                text += f"  p{i}: {p.real:.4g}\n"
            else:
                text += f"  p{i}: {p.real:.4g} {'+' if p.imag > 0 else '-'} {abs(p.imag):.4g}j\n"
        
        text += f"""
ZEROS:
"""
        if len(info['zeros']) > 0:
            for i, z in enumerate(info['zeros']):
                if abs(z.imag) < 1e-10:
                    text += f"  z{i}: {z.real:.4g}\n"
                else:
                    text += f"  z{i}: {z.real:.4g} {'+' if z.imag > 0 else '-'} {abs(z.imag):.4g}j\n"
        else:
            text += "  No finite zeros\n"
        
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, text)
    
    def on_tf_changed(self, tf: TransferFunction):
        """Handle transfer function change."""
        self.current_tf = tf
        self._display_system_info(tf)
