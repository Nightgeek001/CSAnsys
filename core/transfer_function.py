"""
Transfer Function Core Module

Handles transfer function representation using NumPy polynomials.
Supports conversion between different forms and extraction of system properties.

Engineering Applications:
- Control system analysis
- Dynamic response characterization
- Stability analysis
"""

import numpy as np  # Import numpy library for numerical operations on arrays and polynomials
from typing import List, Tuple, Optional, Dict, Union  # Import type hints for function signatures and variable annotations
import warnings  # Import warnings module for issuing warning messages


class TransferFunction:
    """
    Represents a transfer function H(s) = N(s) / D(s)
    where N(s) is the numerator polynomial and D(s) is the denominator polynomial.
    
    Attributes:
        num: Numerator coefficients [a_n, a_{n-1}, ..., a_0]
        den: Denominator coefficients [b_m, b_{m-1}, ..., b_0]
        numerator: NumPy polynomial object for numerator
        denominator: NumPy polynomial object for denominator
    """
    
    def __init__(self, numerator_coeffs: List[float], denominator_coeffs: List[float]):  # Define the constructor method to initialize a new TransferFunction object
        """
        Initialize transfer function with numerator and denominator coefficients.
        
        Args:
            numerator_coeffs: List of numerator coefficients [a_n, ..., a_0]
                             where a_n corresponds to s^n term
            denominator_coeffs: List of denominator coefficients [b_m, ..., b_0]
                                 where b_m corresponds to s^m term
        
        Raises:
            ValueError: If denominator is zero or coefficients are invalid
        """
        # Validate inputs
        if not numerator_coeffs or not denominator_coeffs:  # Validate that numerator coefficients list is not empty
            raise ValueError("Numerator and denominator coefficients cannot be empty")  # Raise an error if either coefficient list is empty
        
        if all(coef == 0 for coef in denominator_coeffs):  # Check if all denominator coefficients are zero
            raise ValueError("Denominator cannot be all zeros")  # Raise an error because division by zero is not allowed
        
        # Remove leading zeros
        numerator_coeffs = self._remove_leading_zeros(numerator_coeffs)  # Remove leading zeros from numerator coefficients to normalize the polynomial
        denominator_coeffs = self._remove_leading_zeros(denominator_coeffs)  # Remove leading zeros from denominator coefficients to normalize the polynomial
        
        # Store coefficients (highest power first, as per engineering convention)
        self.num = np.array(numerator_coeffs, dtype=float)  # Convert numerator coefficients to numpy array with float data type and store
        self.den = np.array(denominator_coeffs, dtype=float)  # Convert denominator coefficients to numpy array with float data type and store
        
        # Create NumPy polynomial objects (highest power first)
        self.numerator = np.poly1d(self.num)  # Create a NumPy polynomial object from numerator coefficients
        self.denominator = np.poly1d(self.den)  # Create a NumPy polynomial object from denominator coefficients
        
        # System properties cache
        self._poles: Optional[np.ndarray] = None  # Initialize cached value for poles (None means not calculated yet)
        self._zeros: Optional[np.ndarray] = None  # Initialize cached value for zeros (None means not calculated yet)
        self._dc_gain: Optional[float] = None  # Initialize cached value for DC gain (None means not calculated yet)
        self._static_gain: Optional[float] = None  # Initialize cached value for static gain (None means not calculated yet)
    
    @staticmethod  # Define a static method that doesn't depend on instance state
    def _remove_leading_zeros(coeffs: List[float]) -> List[float]:  # Define method to remove leading zeros from coefficient list
        """Remove leading zeros from coefficient list."""
        coeffs = list(coeffs)  # Create a copy of the input list to avoid modifying the original
        while len(coeffs) > 1 and coeffs[0] == 0:  # Keep removing the first element while it's zero and there are multiple elements
            coeffs.pop(0)  # Remove the first element (leading zero) from the list
        return coeffs if coeffs else [0.0]  # Return the cleaned list, or [0.0] if list becomes empty
    
    @property  # Define a property that calculates the system order on demand
    def order(self) -> int:  # Define method to return the order of the system
        """Return the order of the system (denominator degree)."""
        return len(self.den) - 1  # Calculate order by subtracting 1 from the number of denominator coefficients
    
    @property  # Define a property that calculates the numerator order on demand
    def num_order(self) -> int:  # Define method to return the order of the numerator polynomial
        """Return the order of the numerator."""
        return len(self.num) - 1  # Calculate order by subtracting 1 from the number of numerator coefficients
    
    @property  # Define a property that calculates poles on demand with caching
    def poles(self) -> np.ndarray:  # Define method to calculate and return system poles
        """
        Calculate and return system poles (roots of denominator).
        
        Returns:
            Array of complex pole locations
        """
        if self._poles is None:  # Check if poles have already been calculated (cache hit)
            self._poles = np.roots(self.den)  # Calculate roots of denominator polynomial using NumPy
        return self._poles  # Return the cached or newly calculated poles
    
    @property  # Define a property that calculates zeros on demand with caching
    def zeros(self) -> np.ndarray:  # Define method to calculate and return system zeros
        """
        Calculate and return system zeros (roots of numerator).
        
        Returns:
            Array of complex zero locations
        """
        if self._zeros is None:  # Check if zeros have already been calculated (cache hit)
            self._zeros = np.roots(self.num)  # Calculate roots of numerator polynomial using NumPy
        return self._zeros  # Return the cached or newly calculated zeros
    
    @property  # Define a property that calculates DC gain on demand with caching
    def dc_gain(self) -> float:  # Define method to calculate the DC gain (steady-state gain at s=0)
        """
        Calculate DC gain (value at s = 0).
        H(0) = a_0 / b_0 (constant term ratio)
        
        Returns:
            DC gain value
        """
        if self._dc_gain is None:  # Check if DC gain has already been calculated (cache hit)
            self._dc_gain = self.num[-1] / self.den[-1]  # Calculate DC gain as ratio of last coefficients (constant terms)
        return self._dc_gain  # Return the cached or newly calculated DC gain
    
    @property  # Define a property that provides an alias for DC gain
    def static_gain(self) -> float:  # Define method that returns DC gain as an alias
        """Alias for DC gain."""
        return self.dc_gain  # Simply return the dc_gain property value
    
    def evaluate(self, s: Union[float, complex, np.ndarray]) -> Union[float, complex, np.ndarray]:  # Define method to evaluate the transfer function at a given complex frequency
        """
        Evaluate transfer function at given complex frequency(s).
        
        Args:
            s: Complex frequency or array of frequencies
            
        Returns:
            Transfer function value(s) at s
        """
        return self.numerator(s) / self.denominator(s)  # Evaluate numerator polynomial at s using NumPy poly1d, evaluate denominator polynomial at s using NumPy poly1d, return the quotient (transfer function value)
    
    def __call__(self, s: Union[float, complex, np.ndarray]) -> Union[float, complex, np.ndarray]:  # Define the __call__ method to allow object to be called like a function
        """Allow calling the object directly: tf(s)"""
        return self.evaluate(s)  # Delegate to the evaluate method
    
    def get_time_constants(self) -> Dict[str, Union[float, List[float]]]:  # Define method to extract time constants from the system's poles
        """
        Extract time constants from poles for first and second-order approximations.
        
        Returns:
            Dictionary containing:
            - 'dominant_pole': Location of dominant (slowest) pole
            - 'time_constant': Time constant (tau = 1/|Re(pole)|)
            - 'all_time_constants': List of time constants for all poles
        """
        real_parts = np.real(self.poles)  # Extract the real parts of all poles (time constants depend on real part)
        stable_poles = real_parts[real_parts < 0]  # Filter to get only stable poles (those with negative real parts)
        
        if len(stable_poles) == 0:  # Check if there are any stable poles
            return {  # Return a dictionary with None values if no stable poles exist
                'dominant_pole': None,
                'time_constant': None,
                'all_time_constants': []
            }
        
        # Dominant pole is the one closest to imaginary axis (smallest magnitude)
        dominant_idx = np.argmin(np.abs(stable_poles))  # Find the index of the dominant pole (closest to imaginary axis, smallest magnitude)
        dominant_pole = stable_poles[dominant_idx]  # Get the value of the dominant pole using the index
        
        time_constants = -1.0 / stable_poles  # Calculate time constants as negative reciprocal of real parts
        
        return {  # Return dictionary with all time constant information
            'dominant_pole': dominant_pole,
            'time_constant': time_constants[dominant_idx],
            'all_time_constants': time_constants.tolist()
        }
    
    def get_natural_frequency_damping(self) -> Dict[str, Optional[float]]:  # Define method to calculate natural frequency and damping ratio
        """
        Calculate natural frequency and damping ratio for second-order systems.
        
        For a second-order system: s^2 + 2*zeta*wn*s + wn^2 = 0
        
        Returns:
            Dictionary with 'wn' (natural frequency in rad/s), 'zeta' (damping ratio)
            Returns None values if not a valid second-order system
        """
        if self.order != 2:  # Check if system is exactly second-order
            return {'wn': None, 'zeta': None}  # Return None values if not a second-order system
        
        # Standard form: s^2 + 2*zeta*wn*s + wn^2
        # Normalize denominator: divide by leading coefficient
        # a2 is the s^2 coefficient (should be 1 after normalization)
        # a1 is the s coefficient (equals 2*zeta*wn)
        # a0 is the constant term (equals wn^2)
        a2, a1, a0 = self.den / self.den[0]  # Normalize denominator by dividing by leading coefficient
        
        # wn^2 = a0/a2 => wn = sqrt(a0/a2)
        # 2*zeta*wn = a1/a2 => zeta = a1/(2*wn*a2)
        wn = np.sqrt(a0)  # Calculate natural frequency as square root of constant term
        zeta = a1 / (2 * wn)  # Calculate damping ratio from s coefficient and natural frequency
        
        return {'wn': wn, 'zeta': zeta}  # Return dictionary with natural frequency and damping ratio
    
    def is_stable(self) -> bool:  # Define method to check BIBO stability of the system
        """
        Check if system is BIBO stable (all poles in LHP).
        
        Returns:
            True if stable, False otherwise
        """
        return all(np.real(self.poles) < 0)  # Check if all poles have negative real parts (left half plane)
    
    def is_proper(self) -> bool:  # Define method to check if transfer function is proper
        """Check if order of numerator <= order of denominator."""
        return self.num_order <= self.order  # Return True if numerator order is less than or equal to denominator order
    
    def is_strictly_proper(self) -> bool:  # Define method to check if transfer function is strictly proper
        """Check if order of numerator < order of denominator."""
        return self.num_order < self.order  # Return True if numerator order is strictly less than denominator order
    
    def __repr__(self) -> str:  # Define __repr__ method for official string representation of the object
        """String representation showing the transfer function."""
        num_str = str(self.numerator).replace('\n', ' ')  # Convert numerator polynomial to string and remove newlines
        den_str = str(self.denominator).replace('\n', ' ')  # Convert denominator polynomial to string and remove newlines
        return f"TransferFunction(\n  num: {num_str}\n  den: {den_str}\n)"  # Return formatted string representation
    
    def __str__(self) -> str:  # Define __str__ method for readable string representation
        """Pretty print transfer function."""
        num_str = str(self.numerator).replace('\n', ' ')  # Convert numerator polynomial to string and remove newlines
        den_str = str(self.denominator).replace('\n', ' ')  # Convert denominator polynomial to string and remove newlines
        max_len = max(len(num_str), len(den_str))  # Calculate the length of the separator line
        return f"{num_str}\n{'-' * max_len}\n{den_str}"  # Return formatted fraction with separator line


def create_first_order_system(time_constant: float, gain: float = 1.0) -> TransferFunction:  # Define function to create a first-order system transfer function
    """
    Create a first-order system: G(s) = K / (tau*s + 1)
    
    Engineering applications:
    - RC circuits: tau = R*C
    - Thermal systems: tau = thermal capacitance/resistance
    - Motor speed response
    
    Args:
        time_constant: Time constant tau (seconds)
        gain: DC gain K (dimensionless or in appropriate units)
    
    Returns:
        TransferFunction object
    """
    if time_constant <= 0:  # Validate that time constant is positive (required for stable system)
        raise ValueError("Time constant must be positive")  # Raise error if time constant is not positive
    
    # G(s) = K / (tau*s + 1) = K / (tau*s + 1)
    # Coefficients: numerator = [K], denominator = [tau, 1]
    return TransferFunction([gain], [time_constant, 1])  # Create and return TransferFunction with numerator [K] and denominator [tau, 1] representing K / (tau*s + 1)


def create_second_order_system(wn: float, zeta: float, gain: float = 1.0) -> TransferFunction:  # Define function to create a second-order system transfer function
    """
    Create a second-order system: G(s) = K*wn^2 / (s^2 + 2*zeta*wn*s + wn^2)
    
    Engineering applications:
    - RLC circuits
    - Mass-spring-damper systems
    - Position control systems
    
    Args:
        wn: Natural frequency (rad/s)
        zeta: Damping ratio (dimensionless)
        gain: DC gain K
    
    Returns:
        TransferFunction object
    """
    if wn <= 0:  # Validate that natural frequency is positive
        raise ValueError("Natural frequency must be positive")  # Raise error if natural frequency is not positive
    
    # G(s) = K*wn^2 / (s^2 + 2*zeta*wn*s + wn^2)
    num = [gain * wn**2]  # Calculate numerator coefficients: K*wn^2 (constant term for DC gain)
    den = [1, 2*zeta*wn, wn**2]  # Calculate denominator coefficients: [1, 2*zeta*wn, wn^2] representing s^2 + 2*zeta*wn*s + wn^2
    return TransferFunction(num, den)  # Create and return the TransferFunction object


def create_pid_controller(Kp: float, Ki: float = 0, Kd: float = 0,
                          tau_f: float = 0) -> TransferFunction:  # Define function to create a PID controller transfer function
    """
    Create a PID controller transfer function.

    Standard PID: C(s) = Kp + Ki/s + Kd*s
    With derivative filter: C(s) = Kp + Ki/s + Kd*s/(tau_f*s + 1)

    Args:
        Kp: Proportional gain
        Ki: Integral gain (1/s term)
        Kd: Derivative gain (s term)
        tau_f: Derivative filter time constant (0 for ideal PID)

    Returns:
        TransferFunction for PID controller
    """
    if tau_f == 0:  # Check if we're creating an ideal PID (no derivative filter)
        # Ideal PID: Kp + Ki/s + Kd*s = (Kd*s^2 + Kp*s + Ki) / s
        num = [Kd, Kp, Ki]  # Numerator coefficients: [Kd, Kp, Ki]
        den = [1, 0]  # Denominator coefficients: [1, 0] represents s
    else:
        # Real PID with derivative filter
        # C(s) = Kp + Ki/s + Kd*s/(tau_f*s + 1)
        # Combine over common denominator s*(tau_f*s + 1) = tau_f*s^2 + s
        num = [Kd + Kp*tau_f, Kp + Ki*tau_f, Ki]  # Numerator comes from combining terms
        den = [tau_f, 1, 0]  # Denominator: tau_f*s^2 + s = [tau_f, 1, 0]

    return TransferFunction(num, den)  # Create and return the PID controller TransferFunction


def feedback_system(G: TransferFunction, H: TransferFunction,
                    sign: int = -1) -> TransferFunction:  # Define function to create a feedback system transfer function
    """
    Create closed-loop transfer function: T(s) = G / (1 + sign*G*H)

    For negative feedback (standard): sign = -1
    For positive feedback: sign = 1

    Args:
        G: Forward path transfer function
        H: Feedback path transfer function
        sign: -1 for negative feedback, +1 for positive feedback

    Returns:
        Closed-loop transfer function
    """
    # T(s) = G / (1 + sign*G*H)
    # Numerator: G.num * H.den
    # Denominator: G.den * H.den + sign * G.num * H.num

    num = np.convolve(G.num, H.den)  # Calculate numerator of closed-loop: G.num * H.den
    den1 = np.convolve(G.den, H.den)  # Calculate first part of denominator: G.den * H.den
    den2 = np.convolve(G.num, H.num)  # Calculate second part of denominator: G.num * H.num
    den = den1 + sign * den2  # Combine to get full denominator: den1 + sign*den2

    return TransferFunction(num.tolist(), den.tolist())  # Create and return the closed-loop TransferFunction


def parallel_system(G1: TransferFunction, G2: TransferFunction) -> TransferFunction:  # Define function to create a parallel connection of two transfer functions
    """
    Create parallel connection: G1 + G2.

    Args:
        G1: First transfer function
        G2: Second transfer function

    Returns:
        Sum of transfer functions
    """
    # G1 + G2 = (G1.num*G2.den + G2.num*G1.den) / (G1.den*G2.den)
    num1 = np.convolve(G1.num, G2.den)  # Calculate first cross term: G1.num * G2.den
    num2 = np.convolve(G2.num, G1.den)  # Calculate second cross term: G2.num * G1.den
    num = num1 + num2  # Sum the cross terms to get final numerator
    den = np.convolve(G1.den, G2.den)  # Calculate denominator as product of both denominators

    return TransferFunction(num.tolist(), den.tolist())  # Create and return the parallel connection TransferFunction


def series_system(G1: TransferFunction, G2: TransferFunction) -> TransferFunction:  # Define function to create a series/cascade connection of two transfer functions
    """
    Create series/cascade connection: G1 * G2.

    Args:
        G1: First transfer function
        G2: Second transfer function

    Returns:
        Product of transfer functions
    """
    num = np.convolve(G1.num, G2.num)  # Calculate numerator as convolution (polynomial multiplication) of both numerators
    den = np.convolve(G1.den, G2.den)  # Calculate denominator as convolution of both denominators

    return TransferFunction(num.tolist(), den.tolist())  # Create and return the series connection TransferFunction
