"""
Time Response Analysis Module

Provides numerical simulation and analysis of system time responses including:
- Step response
- Impulse response
- Performance metrics (rise time, settling time, overshoot, steady-state error)

Engineering Applications:
- Motor speed control characterization
- Temperature control system response
- Cruise control transient analysis
"""

import numpy as np  # Import numpy library for numerical array operations
from typing import Tuple, Optional, Dict, List  # Import type hints for function signatures
from scipy import signal, integrate  # Import scipy signal processing and integration modules
from core.transfer_function import TransferFunction  # Import TransferFunction class from core module


class TimeResponseAnalyzer:  # Define class for analyzing time-domain responses of transfer functions
    """
    Analyzes time-domain responses of transfer functions.
    
    Uses numerical integration (scipy.signal) for accurate simulation.
    """
    
    def __init__(self, tf: TransferFunction):  # Define constructor method to initialize TimeResponseAnalyzer
        """
        Initialize with transfer function.
        
        Args:
            tf: TransferFunction to analyze
        """
        self.tf = tf  # Store the transfer function in instance variable
        # Create scipy LTI system for simulation
        self.system = signal.TransferFunction(tf.num, tf.den)  # Create scipy LTI system object from TF coefficients
    
    def step_response(self, t: Optional[np.ndarray] = None,
                      t_final: float = 10.0,
                      num_points: int = 1000) -> Tuple[np.ndarray, np.ndarray]:  # Define method to calculate unit step response
        """
        Calculate unit step response.
        
        For a unit step input U(s) = 1/s, output Y(s) = H(s)/s
        
        Args:
            t: Time vector (optional, auto-generated if None)
            t_final: Final time if t not provided
            num_points: Number of time points if t not provided
            
        Returns:
            Tuple of (time array, output array)
        """
        if t is None:  # Check if time vector is not provided
            # Auto-generate time vector based on system dynamics
            t = self._generate_time_vector(t_final, num_points)  # Generate time vector using helper method
        
        # Use scipy to compute step response
        t_out, y = signal.step(self.system, T=t)  # Call scipy.signal.step to compute step response
        return t_out, y  # Return time array and output array as tuple
    
    def impulse_response(self, t: Optional[np.ndarray] = None,
                         t_final: float = 10.0,
                         num_points: int = 1000) -> Tuple[np.ndarray, np.ndarray]:  # Define method to calculate unit impulse response
        """
        Calculate unit impulse response.
        
        For impulse input U(s) = 1, output Y(s) = H(s)
        
        Args:
            t: Time vector (optional)
            t_final: Final time if t not provided
            num_points: Number of time points
            
        Returns:
            Tuple of (time array, output array)
        """
        if t is None:  # Check if time vector is not provided
            t = self._generate_time_vector(t_final, num_points)  # Generate time vector using helper method
        
        t_out, y = signal.impulse(self.system, T=t)  # Call scipy.signal.impulse to compute impulse response
        return t_out, y  # Return time array and output array as tuple
    
    def ramp_response(self, t: Optional[np.ndarray] = None,
                      t_final: float = 10.0,
                      num_points: int = 1000) -> Tuple[np.ndarray, np.ndarray]:  # Define method to calculate ramp response
        """
        Calculate ramp response (input = t).
        
        For ramp input U(s) = 1/s^2, output Y(s) = H(s)/s^2
        
        Args:
            t: Time vector (optional)
            t_final: Final time if t not provided
            num_points: Number of time points
            
        Returns:
            Tuple of (time array, output array)
        """
        if t is None:  # Check if time vector is not provided
            t = self._generate_time_vector(t_final, num_points)  # Generate time vector using helper method
        
        # Ramp response = integral of step response
        t_step, y_step = self.step_response(t)  # Compute step response first
        
        # Numerical integration using cumulative trapezoid
        y_ramp = integrate.cumulative_trapezoid(y_step, t_step, initial=0)  # Integrate step response to get ramp response
        
        return t_step, y_ramp  # Return time array and ramp output array as tuple
    
    def forced_response(self, u: np.ndarray, t: np.ndarray,
                        initial_conditions: Optional[np.ndarray] = None) -> Tuple[np.ndarray, np.ndarray]:  # Define method for arbitrary input response
        """
        Calculate response to arbitrary input u(t).
        
        Args:
            u: Input signal array
            t: Time vector
            initial_conditions: Initial state (for state-space)
            
        Returns:
            Tuple of (time array, output array)
        """
        t_out, y, _ = signal.lsim(self.system, U=u, T=t, X0=initial_conditions)  # Use scipy.signal.lsim for arbitrary input
        return t_out, y  # Return time array and output array as tuple
    
    def _generate_time_vector(self, t_final: float, num_points: int) -> np.ndarray:  # Define helper method to generate time vector based on system dynamics
        """
        Generate appropriate time vector based on system dynamics.
        
        Uses time constants to determine appropriate simulation time.
        """
        time_constants = self.tf.get_time_constants()  # Get time constants from transfer function
        
        if time_constants['time_constant'] is not None:  # Check if time constant was found
            # Use 5*tau to 10*tau as simulation time
            tau = time_constants['time_constant']  # Extract the dominant time constant
            t_final = max(t_final, 5 * tau)  # Extend final time to at least 5 time constants
        else:
            # For unstable systems, use shorter time
            poles = self.tf.poles  # Get system poles
            if len(poles) > 0:  # Check if there are poles
                fastest_pole = np.max(np.abs(np.real(poles)))  # Find the fastest pole magnitude
                if fastest_pole > 0:  # Check if system is unstable
                    t_final = min(t_final, 5 / fastest_pole)  # Limit simulation time for unstable systems
        
        return np.linspace(0, t_final, num_points)  # Generate linearly spaced time vector from 0 to t_final
    
    def calculate_metrics(self, t: np.ndarray, y: np.ndarray,
                          steady_state_value: Optional[float] = None) -> Dict[str, float]:  # Define method to calculate step response performance metrics
        """
        Calculate standard step response performance metrics.
        
        Metrics (per control engineering standards):
        - Rise time: Time from 10% to 90% of final value
        - Settling time: Time to reach and stay within 2% of final value
        - Peak time: Time to reach maximum overshoot
        - Percent overshoot: Maximum overshoot as percentage of final value
        - Steady-state error: Difference between input (1.0) and final output
        
        Args:
            t: Time array
            y: Output array
            steady_state_value: Known steady-state value (default: last value)
            
        Returns:
            Dictionary of performance metrics
        """
        if steady_state_value is None:  # Check if steady-state value was not provided
            # Estimate steady-state as last value (assuming settled)
            steady_state_value = y[-1]  # Use the final output value as steady-state estimate
        
        # Handle zero steady-state
        if abs(steady_state_value) < 1e-10:  # Check if steady-state is effectively zero
            return {  # Return metrics with NaN for undefined values
                'rise_time': np.nan,
                'settling_time': np.nan,
                'peak_time': np.nan,
                'percent_overshoot': np.nan,
                'steady_state_error': 1.0,  # Unit step input = 1
                'steady_state_value': 0.0
            }
        
        # Normalize output relative to steady-state
        y_normalized = y / steady_state_value  # Scale output to fraction of steady-state value
        
        # Find peak value and time
        y_max = np.max(y)  # Find maximum output value
        peak_idx = np.argmax(y)  # Find index of maximum output
        peak_time = t[peak_idx]  # Get time at which peak occurs
        
        # Percent overshoot
        percent_overshoot = ((y_max - steady_state_value) / steady_state_value) * 100  # Calculate percentage overshoot
        if percent_overshoot < 0:  # Check if there's no overshoot (negative means undershoot)
            percent_overshoot = 0.0  # Set to zero if no overshoot
        
        # Rise time: 10% to 90%
        rise_lower = 0.1  # Define lower threshold for rise time (10%)
        rise_upper = 0.9  # Define upper threshold for rise time (90%)
        
        # Find 10% crossing
        idx_10 = np.where(y_normalized >= rise_lower)[0]  # Find indices where output crosses 10%
        t_10 = t[idx_10[0]] if len(idx_10) > 0 else np.nan  # Get time at 10% crossing or NaN
        
        # Find 90% crossing
        idx_90 = np.where(y_normalized >= rise_upper)[0]  # Find indices where output crosses 90%
        t_90 = t[idx_90[0]] if len(idx_90) > 0 else np.nan  # Get time at 90% crossing or NaN
        
        rise_time = t_90 - t_10 if not (np.isnan(t_10) or np.isnan(t_90)) else np.nan  # Calculate rise time
        
        # Settling time: within 2% of final value
        settling_band = 0.02  # Define 2% settling band
        lower_bound = 1 - settling_band  # Calculate lower bound (98%)
        upper_bound = 1 + settling_band  # Calculate upper bound (102%)
        
        # Find where signal stays within bounds
        settled = (y_normalized >= lower_bound) & (y_normalized <= upper_bound)  # Boolean array of settled points
        
        # Work backwards to find last time it was outside bounds
        settling_time = np.nan  # Initialize settling time as NaN
        for i in range(len(t) - 1, -1, -1):  # Iterate backwards through time array
            if not settled[i]:  # Check if point is outside settling bounds
                if i < len(t) - 1:  # Check if this is not the last point
                    settling_time = t[i + 1]  # Set settling time to next point (first settled point)
                break  # Exit loop once found
        else:
            # Never settled or always settled
            settling_time = 0.0 if settled[0] else np.nan  # Set to 0 if always settled, else NaN
        
        # Steady-state error (for unit step input)
        steady_state_error = 1.0 - steady_state_value  # Calculate error as difference from unity
        
        return {  # Return dictionary with all calculated metrics
            'rise_time': rise_time,
            'settling_time': settling_time,
            'peak_time': peak_time,
            'percent_overshoot': percent_overshoot,
            'steady_state_error': steady_state_error,
            'steady_state_value': steady_state_value
        }
    
    def steady_state_error(self, input_type: str = 'step') -> float:  # Define method to calculate theoretical steady-state error
        """
        Calculate theoretical steady-state error using Final Value Theorem.
        
        Final Value Theorem: lim(t->inf) y(t) = lim(s->0) s*Y(s)
        
        For step input: ess = 1 / (1 + Kp) where Kp = lim(s->0) G(s)
        For ramp input: ess = 1 / Kv where Kv = lim(s->0) s*G(s)
        
        Args:
            input_type: 'step', 'ramp', or 'parabola'
            
        Returns:
            Steady-state error value
        """
        if input_type == 'step':  # Check if input type is step
            # Position error constant Kp = lim(s->0) G(s) = DC gain
            Kp = self.tf.dc_gain  # Get position error constant from DC gain
            if np.isinf(Kp):  # Check if system has infinite DC gain (type 1 or higher)
                return 0.0  # Return zero error for type 1+ systems with step input
            return 1.0 / (1 + Kp)  # Calculate and return steady-state error for step
        
        elif input_type == 'ramp':  # Check if input type is ramp
            # Velocity error constant Kv = lim(s->0) s*G(s)
            s = 0  # Set s to 0 for limit calculation
            # Evaluate s*G(s) at s=0 using limit
            # s*G(s) = s * num(s)/den(s)
            # At s=0: if den has no zero at origin, this is 0
            # If den has 1 zero at origin (type 1), need to compute limit
            
            # Check if system has integrator (pole at origin)
            poles_at_origin = np.sum(np.abs(self.tf.poles) < 1e-10)  # Count poles near origin
            
            if poles_at_origin >= 1:  # Check if type 1 or higher
                # Type 1 or higher: finite Kv
                # Remove one integrator and evaluate
                den_reduced = np.polyder(np.poly1d(self.tf.den))  # Take derivative of denominator
                Kv = self.tf.num[-1] / den_reduced(0) if den_reduced(0) != 0 else np.inf  # Calculate Kv
                return 1.0 / Kv if Kv != 0 else np.inf  # Return reciprocal of Kv
            else:
                # Type 0: Kv = 0, ess = infinity
                return np.inf  # Return infinity for type 0 with ramp input
        
        elif input_type == 'parabola':  # Check if input type is parabola
            # Acceleration error constant Ka = lim(s->0) s^2*G(s)
            poles_at_origin = np.sum(np.abs(self.tf.poles) < 1e-10)  # Count poles near origin
            
            if poles_at_origin >= 2:  # Check if type 2 or higher
                # Type 2 or higher
                return 0.0  # Return zero error for type 2+ with parabola input
            else:
                return np.inf  # Return infinity for lower types with parabola input
        
        else:  # Handle unknown input type
            raise ValueError(f"Unknown input type: {input_type}")  # Raise error for invalid input type
    
    def get_step_response_data(self, t_final: float = 10.0,
                               num_points: int = 1000) -> Dict:  # Define method to get complete step response data
        """
        Get complete step response data including time, output, and metrics.
        
        Args:
            t_final: Final simulation time
            num_points: Number of points
            
        Returns:
            Dictionary with 'time', 'output', and 'metrics'
        """
        t, y = self.step_response(t_final=t_final, num_points=num_points)  # Compute step response
        metrics = self.calculate_metrics(t, y)  # Calculate performance metrics
        
        return {  # Return dictionary with all step response data
            'time': t,
            'output': y,
            'metrics': metrics
        }


def simulate_step_response(num: List[float], den: List[float],
                           t_final: float = 10.0,
                           num_points: int = 1000) -> Dict:  # Define convenience function for step response simulation
    """
    Convenience function to simulate step response directly from coefficients.
    
    Args:
        num: Numerator coefficients
        den: Denominator coefficients
        t_final: Final time
        num_points: Number of points
        
    Returns:
            Dictionary with simulation results
    """
    tf = TransferFunction(num, den)  # Create TransferFunction from coefficients
    analyzer = TimeResponseAnalyzer(tf)  # Create analyzer for the transfer function
    return analyzer.get_step_response_data(t_final, num_points)  # Return step response data


def compare_responses(tf_list: List[TransferFunction],
                      labels: List[str],
                      t_final: float = 10.0,
                      num_points: int = 1000) -> Dict:  # Define function to compare step responses of multiple systems
    """
    Compare step responses of multiple systems.
    
    Args:
        tf_list: List of transfer functions
        labels: List of labels for each system
        t_final: Final time
        num_points: Number of points
        
    Returns:
        Dictionary with comparison data
    """
    results = {}  # Initialize empty dictionary to store results
    
    for tf, label in zip(tf_list, labels):  # Iterate through transfer functions and labels
        analyzer = TimeResponseAnalyzer(tf)  # Create analyzer for current transfer function
        data = analyzer.get_step_response_data(t_final, num_points)  # Get step response data
        results[label] = data  # Store data in dictionary with label as key
    
    return results  # Return dictionary with all comparison results
