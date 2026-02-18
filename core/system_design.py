"""
System Design Module

Provides pre-configured system templates and PID tuning guidelines.

Engineering Applications:
- Motor speed control
- Temperature control systems
- Cruise control
- DC-DC converter control
"""

import numpy as np
from typing import Dict, Tuple, Optional
from core.transfer_function import TransferFunction, create_first_order_system, create_second_order_system


class SystemLibrary:
    """
    Library of common control system templates.
    """
    
    @staticmethod
    def motor_speed_control(J: float = 0.01,  # Moment of inertia (kg.m^2)
                           b: float = 0.1,   # Viscous friction (N.m.s/rad)
                           K: float = 0.01,  # Motor constant (V/(rad/s) or N.m/A)
                           R: float = 1.0,   # Armature resistance (Ohms)
                           L: float = 0.5    # Armature inductance (H)
                           ) -> TransferFunction:
        """
        Create DC motor speed control transfer function.
        
        Transfer function: omega(s)/Va(s) = K / ((J*s + b)*(L*s + R) + K^2)
        
        For small inductance (L -> 0): first-order approximation
        G(s) = K_m / (tau_m*s + 1) where K_m = K/(b*R + K^2) and tau_m = J*R/(b*R + K^2)
        
        Args:
            J: Moment of inertia (kg.m^2)
            b: Viscous friction coefficient (N.m.s/rad)
            K: Motor torque/back-EMF constant (V/(rad/s))
            R: Armature resistance (Ohms)
            L: Armature inductance (H)
            
        Returns:
            TransferFunction for motor speed to armature voltage
        """
        # Validate physical constraints
        if J <= 0 or b < 0 or K <= 0 or R <= 0 or L < 0:
            raise ValueError("All motor parameters must be positive (except friction can be zero)")
        
        # Numerator: K
        num = [K]
        
        # Denominator: (J*s + b)*(L*s + R) + K^2
        # = J*L*s^2 + (J*R + b*L)*s + (b*R + K^2)
        den = [J*L, J*R + b*L, b*R + K**2]
        
        return TransferFunction(num, den)
    
    @staticmethod
    def thermal_system(C_th: float = 1000.0,  # Thermal capacitance (J/K)
                      R_th: float = 10.0     # Thermal resistance (K/W)
                      ) -> TransferFunction:
        """
        Create first-order thermal system model.
        
        Transfer function: T(s)/Q(s) = R_th / (tau*s + 1)
        where tau = R_th * C_th (thermal time constant)
        
        Engineering example: Room temperature control, heat exchanger
        
        Args:
            C_th: Thermal capacitance (J/K) - product of mass and specific heat
            R_th: Thermal resistance (K/W)
            
        Returns:
            First-order TransferFunction
        """
        if C_th <= 0 or R_th <= 0:
            raise ValueError("Thermal capacitance and resistance must be positive")
        
        tau = R_th * C_th
        # G(s) = R_th / (tau*s + 1)
        return TransferFunction([R_th], [tau, 1])
    
    @staticmethod
    def cruise_control(m: float = 1000.0,    # Vehicle mass (kg)
                       b: float = 50.0,    # Damping coefficient (N.s/m)
                       Kp_engine: float = 500.0  # Engine force constant (N/V or N/%throttle)
                       ) -> TransferFunction:
        """
        Create cruise control system model (vehicle longitudinal dynamics).
        
        Transfer function: V(s)/U(s) = Kp_engine / (m*s + b)
        = (Kp_engine/b) / ((m/b)*s + 1)
        
        This is a first-order system with:
        - DC gain = Kp_engine/b (m/s per control unit)
        - Time constant = m/b (seconds)
        
        Args:
            m: Vehicle mass (kg)
            b: Aerodynamic/rolling resistance coefficient (N.s/m)
            Kp_engine: Engine gain (N of force per unit control input)
            
        Returns:
            TransferFunction for vehicle speed to throttle input
        """
        if m <= 0 or b <= 0 or Kp_engine <= 0:
            raise ValueError("All cruise control parameters must be positive")
        
        # G(s) = Kp_engine / (m*s + b)
        return TransferFunction([Kp_engine], [m, b])
    
    @staticmethod
    def dc_dc_converter(L: float = 1e-3,      # Inductance (H)
                       C: float = 100e-6,    # Capacitance (F)
                       R_load: float = 10.0, # Load resistance (Ohms)
                       D: float = 0.5,        # Duty cycle (dimensionless, 0-1)
                       Vin: float = 12.0      # Input voltage (V)
                       ) -> TransferFunction:
        """
        Create simplified DC-DC buck converter control model.
        
        Control-to-output transfer function (small signal):
        v_out(s)/d(s) = Vin / (L*C*s^2 + L/R*s + 1)
        
        This models how small changes in duty cycle affect output voltage.
        
        Args:
            L: Inductance (H)
            C: Output capacitance (F)
            R_load: Load resistance (Ohms)
            D: Operating point duty cycle (0-1)
            Vin: Input voltage (V)
            
        Returns:
            Second-order TransferFunction for control-to-output
        """
        if L <= 0 or C <= 0 or R_load <= 0 or not (0 <= D <= 1) or Vin <= 0:
            raise ValueError("Invalid converter parameters")
        
        # v_out(s)/d(s) = Vin / (L*C*s^2 + L/R*s + 1)
        num = [Vin]
        den = [L*C, L/R_load, 1]
        
        return TransferFunction(num, den)
    
    @staticmethod
    def rlc_circuit(R: float = 10.0,      # Resistance (Ohms)
                   L: float = 1e-3,      # Inductance (H)
                   C: float = 100e-6,    # Capacitance (F)
                   output: str = 'voltage'  # Output: 'voltage' (capacitor) or 'current'
                   ) -> TransferFunction:
        """
        Create RLC circuit transfer function.
        
        For voltage output (capacitor voltage to input voltage):
        Vc(s)/Vin(s) = 1 / (L*C*s^2 + R*C*s + 1)
        
        For current output:
        I(s)/Vin(s) = C*s / (L*C*s^2 + R*C*s + 1)
        
        Args:
            R: Resistance (Ohms)
            L: Inductance (H)
            C: Capacitance (F)
            output: 'voltage' or 'current'
            
        Returns:
            TransferFunction for RLC circuit
        """
        if R < 0 or L <= 0 or C <= 0:
            raise ValueError("L and C must be positive, R must be non-negative")
        
        if output == 'voltage':
            # Vc(s)/Vin(s) = 1 / (L*C*s^2 + R*C*s + 1)
            num = [1]
            den = [L*C, R*C, 1]
        elif output == 'current':
            # I(s)/Vin(s) = C*s / (L*C*s^2 + R*C*s + 1)
            num = [C, 0]
            den = [L*C, R*C, 1]
        else:
            raise ValueError("Output must be 'voltage' or 'current'")
        
        return TransferFunction(num, den)
    
    @staticmethod
    def mass_spring_damper(m: float = 1.0,   # Mass (kg)
                          c: float = 0.5,  # Damping (N.s/m)
                          k: float = 10.0   # Stiffness (N/m)
                          ) -> TransferFunction:
        """
        Create mass-spring-damper transfer function.
        
        Transfer function: X(s)/F(s) = 1 / (m*s^2 + c*s + k)
        
        Args:
            m: Mass (kg)
            c: Damping coefficient (N.s/m)
            k: Spring stiffness (N/m)
            
        Returns:
            TransferFunction for position to force
        """
        if m <= 0 or c < 0 or k <= 0:
            raise ValueError("m and k must be positive, c must be non-negative")
        
        # X(s)/F(s) = 1 / (m*s^2 + c*s + k)
        num = [1]
        den = [m, c, k]
        
        return TransferFunction(num, den)


class PIDTuner:
    """
    Provides PID tuning guidelines and parameter calculation methods.
    """
    
    @staticmethod
    def ziegler_nichols_step_response(tf: TransferFunction) -> Dict[str, float]:
        """
        Ziegler-Nichols step response method (open-loop tuning).
        
        Approximates system as first-order with dead time: G(s) = K*exp(-L*s)/(T*s + 1)
        Uses inflection point tangent method to estimate parameters.
        
        Returns PID parameters based on:
        - Kp = 1.2*T/(K*L)
        - Ti = 2*L
        - Td = 0.5*L
        
        Args:
            tf: TransferFunction to tune
            
        Returns:
            Dictionary with Kp, Ki, Kd parameters
        """
        from core.time_response import TimeResponseAnalyzer
        
        # Get step response
        analyzer = TimeResponseAnalyzer(tf)
        t, y = analyzer.step_response(t_final=50, num_points=2000)
        
        # Estimate DC gain
        K = y[-1]  # Final value
        
        if K <= 0:
            raise ValueError("Ziegler-Nichols requires positive DC gain")
        
        # Find steepest slope (inflection point)
        dy = np.gradient(y, t)
        max_slope_idx = np.argmax(dy)
        max_slope = dy[max_slope_idx]
        t_inflection = t[max_slope_idx]
        y_inflection = y[max_slope_idx]
        
        # Draw tangent line: y - y_inflection = max_slope*(t - t_inflection)
        # L = time axis intercept of tangent: t_inflection - y_inflection/max_slope
        # T = time from L to where tangent reaches steady-state
        
        L = max(0.001, t_inflection - y_inflection / max_slope)  # Dead time
        T = (K - y_inflection) / max_slope + t_inflection - L  # Time constant
        
        if L <= 0 or T <= 0:
            raise ValueError("Unable to identify first-order characteristics")
        
        # Ziegler-Nichols PID parameters
        Kp = 1.2 * T / (K * L)
        Ti = 2 * L
        Td = 0.5 * L
        
        Ki = Kp / Ti
        Kd = Kp * Td
        
        return {
            'Kp': Kp,
            'Ki': Ki,
            'Kd': Kd,
            'Ti': Ti,
            'Td': Td,
            'L': L,  # Dead time
            'T': T,  # Time constant
            'K': K   # Process gain
        }
    
    @staticmethod
    def ziegler_nichols_frequency(Ku: float,  # Ultimate gain
                                   Tu: float   # Ultimate period (seconds)
                                   ) -> Dict[str, float]:
        """
        Ziegler-Nichols frequency response method (closed-loop tuning).
        
        Bring system to sustained oscillation with proportional-only control,
        record Ku (gain at oscillation) and Tu (period of oscillation).
        
        Classic PID parameters:
        - Kp = 0.6*Ku
        - Ti = Tu/2
        - Td = Tu/8
        
        Args:
            Ku: Ultimate gain (gain at which system oscillates)
            Tu: Ultimate period (seconds)
            
        Returns:
            Dictionary with Kp, Ki, Kd parameters
        """
        if Ku <= 0 or Tu <= 0:
            raise ValueError("Ku and Tu must be positive")
        
        Kp = 0.6 * Ku
        Ti = Tu / 2
        Td = Tu / 8
        
        Ki = Kp / Ti
        Kd = Kp * Td
        
        return {
            'Kp': Kp,
            'Ki': Ki,
            'Kd': Kd,
            'Ti': Ti,
            'Td': Td,
            'Ku': Ku,
            'Tu': Tu
        }
    
    @staticmethod
    def itae_tuning(system_type: str, 
                    tau: float, 
                    K: float = 1.0) -> Dict[str, float]:
        """
        ITAE (Integral of Time multiplied by Absolute Error) optimal tuning.
        
        Provides optimal PID parameters that minimize ITAE criterion.
        
        Args:
            system_type: 'first_order', 'second_order_under', or 'second_order_over'
            tau: Dominant time constant
            K: Process gain
            
        Returns:
            Dictionary with Kp, Ki, Kd parameters
        """
        if tau <= 0 or K <= 0:
            raise ValueError("Time constant and gain must be positive")
        
        if system_type == 'first_order':
            # First-order system: G(s) = K/(tau*s + 1)
            # ITAE setpoint tracking
            Kp = 1.0 / K
            Ki = Kp / tau
            Kd = 0  # No derivative for first-order
            
        elif system_type == 'second_order_under':
            # Underdamped second-order
            Kp = 2.0 / K
            Ki = Kp / (1.5 * tau)
            Kd = Kp * (0.3 * tau)
            
        elif system_type == 'second_order_over':
            # Overdamped second-order
            Kp = 1.5 / K
            Ki = Kp / (2.0 * tau)
            Kd = Kp * (0.5 * tau)
            
        else:
            raise ValueError("Unknown system type")
        
        return {
            'Kp': Kp,
            'Ki': Ki,
            'Kd': Kd,
            'system_type': system_type,
            'tau': tau,
            'K': K
        }
    
    @staticmethod
    def manual_tuning_guidelines() -> str:
        """
        Return manual PID tuning guidelines.
        
        Returns:
            String with tuning procedure
        """
        return """
        Manual PID Tuning Procedure:
        
        1. START WITH P-ONLY:
           - Set Ki = 0, Kd = 0
           - Increase Kp until system oscillates or overshoot is acceptable
           - Reduce Kp by 50% for starting point
        
        2. ADD INTEGRAL ACTION:
           - Start with small Ki (Kp/100)
           - Increase Ki until steady-state error is eliminated
           - If oscillation increases, reduce Ki
        
        3. ADD DERIVATIVE ACTION (if needed):
           - Start with small Kd (Kp/10)
           - Increase Kd to reduce overshoot
           - Too much Kd causes noise amplification
        
        4. FINE TUNING:
           - Overshoot too high: Increase Kd or decrease Kp
           - Response too slow: Increase Kp
           - Steady-state error: Increase Ki
           - Oscillation: Decrease all gains
        
        Typical Relationships:
        - Ki ≈ Kp / (2 to 5 times dominant time constant)
        - Kd ≈ Kp * (0.1 to 0.5 times dominant time constant)
        """


def get_system_info(tf: TransferFunction) -> Dict:
    """
    Get comprehensive system information.
    
    Args:
        tf: TransferFunction to analyze
        
    Returns:
        Dictionary with system characteristics
    """
    info = {
        'order': tf.order,
        'num_order': tf.num_order,
        'proper': tf.is_proper(),
        'strictly_proper': tf.is_strictly_proper(),
        'stable': tf.is_stable(),
        'dc_gain': tf.dc_gain,
        'poles': tf.poles,
        'zeros': tf.zeros,
    }
    
    # Time constants
    time_constants = tf.get_time_constants()
    info.update(time_constants)
    
    # Second-order characteristics (if applicable)
    if tf.order == 2:
        second_order = tf.get_natural_frequency_damping()
        info['natural_frequency'] = second_order['wn']
        info['damping_ratio'] = second_order['zeta']
        
        if second_order['zeta'] is not None:
            zeta = second_order['zeta']
            if zeta < 1:
                info['damping_type'] = 'underdamped'
                info['damped_frequency'] = second_order['wn'] * np.sqrt(1 - zeta**2)
            elif zeta == 1:
                info['damping_type'] = 'critically_damped'
            else:
                info['damping_type'] = 'overdamped'
    
    return info
