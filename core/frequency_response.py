"""
Frequency Response Analysis Module

Provides tools for analyzing system behavior in frequency domain:
- Bode plot data generation (magnitude and phase)
- Gain margin and phase margin calculation
- Bandwidth and resonant frequency
- Stability analysis using Routh-Hurwitz criteria

Engineering Applications:
- Control loop stability analysis
- Filter design and characterization
- System identification
"""

import numpy as np  # Import numpy for numerical operations on arrays
from typing import Tuple, Optional, Dict, List  # Import type hints for function signatures
from core.transfer_function import TransferFunction  # Import TransferFunction class from core module


class FrequencyResponseAnalyzer:  # Define class to analyze frequency-domain characteristics of transfer functions
    """
    Analyzes frequency-domain characteristics of transfer functions.
    """
    
    def __init__(self, tf: TransferFunction):  # Define constructor method to initialize FrequencyResponseAnalyzer
        """
        Initialize with transfer function.
        
        Args:
            tf: TransferFunction to analyze
        """
        self.tf = tf  # Store the transfer function in instance variable
    
    def bode_data(self, omega: Optional[np.ndarray] = None,
                  omega_range: Tuple[float, float] = (0.01, 1000),
                  num_points: int = 1000) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:  # Define method to generate Bode plot data
        """
        Generate Bode plot data: magnitude (dB) and phase (degrees).
        
        H(jw) = |H(jw)| * exp(j*phi(w))
        Magnitude in dB: 20*log10(|H(jw)|)
        Phase in degrees: angle(H(jw)) * 180/pi
        
        Args:
            omega: Frequency array in rad/s (optional)
            omega_range: (min, max) frequency range if omega not provided
            num_points: Number of frequency points
            
        Returns:
            Tuple of (omega, magnitude_dB, phase_deg)
        """
        if omega is None:  # Check if frequency array is not provided
            # Logarithmically spaced frequencies
            omega = np.logspace(np.log10(omega_range[0]),  # Generate logarithmically spaced frequencies from min
                               np.log10(omega_range[1]),   # to max value
                               num_points)                 # with specified number of points
        
        # Evaluate transfer function at s = jw
        s = 1j * omega  # Create complex frequency s = j*omega (where j is imaginary unit)
        H = self.tf.evaluate(s)  # Evaluate transfer function at complex frequencies
        
        # Magnitude in dB
        magnitude = np.abs(H)  # Calculate magnitude (absolute value) of complex transfer function
        magnitude_dB = 20 * np.log10(magnitude + 1e-20)  # Convert magnitude to decibels (add small value to avoid log(0))
        
        # Phase in degrees
        phase_rad = np.angle(H)  # Calculate phase angle in radians
        phase_deg = np.degrees(phase_rad)  # Convert phase from radians to degrees
        
        # Unwrap phase to remove discontinuities
        phase_deg = np.unwrap(phase_deg, period=360)  # Unwrap phase to remove 360-degree discontinuities
        
        return omega, magnitude_dB, phase_deg  # Return tuple of frequency array, magnitude in dB, and phase in degrees
    
    def nyquist_data(self, omega: Optional[np.ndarray] = None,
                     omega_range: Tuple[float, float] = (0.001, 1000),
                     num_points: int = 1000) -> Tuple[np.ndarray, np.ndarray]:  # Define method to generate Nyquist plot data
        """
        Generate Nyquist plot data (real vs imaginary parts).
        
        Args:
            omega: Frequency array (optional)
            omega_range: Frequency range if omega not provided
            num_points: Number of points
            
        Returns:
            Tuple of (real part, imaginary part)
        """
        if omega is None:  # Check if frequency array is not provided
            omega = np.logspace(np.log10(omega_range[0]),  # Generate logarithmically spaced frequencies from min
                               np.log10(omega_range[1]),   # to max value
                               num_points)                 # with specified number of points
        
        s = 1j * omega  # Create complex frequency s = j*omega
        H = self.tf.evaluate(s)  # Evaluate transfer function at complex frequencies
        
        return np.real(H), np.imag(H)  # Return tuple of real part and imaginary part of transfer function
    
    def calculate_margins(self) -> Dict[str, Optional[float]]:  # Define method to calculate gain and phase margins
        """
        Calculate gain margin and phase margin.
        
        Gain Margin: Amount of gain increase needed to make system unstable
        (measured at phase = -180 degrees)
        
        Phase Margin: Amount of phase shift needed to make system unstable
        (measured at gain = 0 dB / unity gain)
        
        Returns:
            Dictionary with 'gain_margin_dB', 'phase_margin_deg', 
            'gain_crossover_freq', 'phase_crossover_freq'
        """
        # Generate fine-grained frequency data
        omega, mag_dB, phase = self.bode_data(num_points=5000)  # Generate Bode data with high resolution
        
        # Find phase crossover (phase = -180)
        # Look for sign changes in (phase + 180)
        phase_shifted = phase + 180  # Shift phase by 180 degrees to find crossover
        
        gain_margin_dB = None  # Initialize gain margin as None
        phase_crossover_freq = None  # Initialize phase crossover frequency as None
        
        # Find phase crossover frequencies
        for i in range(len(phase_shifted) - 1):  # Iterate through phase data
            if phase_shifted[i] * phase_shifted[i + 1] < 0:  # Sign change detected
                # Interpolate
                frac = abs(phase_shifted[i]) / (abs(phase_shifted[i]) + abs(phase_shifted[i + 1]))  # Calculate interpolation fraction
                f_cross = omega[i] + frac * (omega[i + 1] - omega[i])  # Interpolate crossover frequency
                
                # Find corresponding magnitude
                mag_cross = mag_dB[i] + frac * (mag_dB[i + 1] - mag_dB[i])  # Interpolate magnitude
                
                # Gain margin at this frequency
                gm = -mag_cross  # Calculate gain margin
                
                # Use the first (lowest frequency) phase crossover
                if gain_margin_dB is None or f_cross < phase_crossover_freq:  # Check if this is the first or lowest crossover
                    gain_margin_dB = gm  # Store gain margin
                    phase_crossover_freq = f_cross  # Store phase crossover frequency
        
        # Find gain crossover (magnitude = 0 dB)
        phase_margin_deg = None  # Initialize phase margin as None
        gain_crossover_freq = None  # Initialize gain crossover frequency as None
        
        for i in range(len(mag_dB) - 1):  # Iterate through magnitude data
            if mag_dB[i] * mag_dB[i + 1] < 0:  # Sign change around 0 dB
                # Interpolate
                frac = abs(mag_dB[i]) / (abs(mag_dB[i]) + abs(mag_dB[i + 1]))  # Calculate interpolation fraction
                f_cross = omega[i] + frac * (omega[i + 1] - omega[i])  # Interpolate crossover frequency
                
                # Find corresponding phase
                phase_cross = phase[i] + frac * (phase[i + 1] - phase[i])  # Interpolate phase
                
                # Phase margin
                pm = 180 + phase_cross  # Calculate phase margin
                
                # Use the first (lowest frequency) gain crossover
                if phase_margin_deg is None or f_cross < gain_crossover_freq:  # Check if this is the first or lowest crossover
                    phase_margin_deg = pm  # Store phase margin
                    gain_crossover_freq = f_cross  # Store gain crossover frequency
        
        return {  # Return dictionary with all margin data
            'gain_margin_dB': gain_margin_dB,
            'phase_margin_deg': phase_margin_deg,
            'gain_crossover_freq': gain_crossover_freq,
            'phase_crossover_freq': phase_crossover_freq
        }
    
    def bandwidth(self, omega: Optional[np.ndarray] = None) -> Optional[float]:  # Define method to calculate system bandwidth
        """
        Calculate bandwidth (frequency where magnitude drops 3 dB from DC).
        
        For low-pass systems: frequency where |H(jw)| = |H(0)|/sqrt(2)
        
        Args:
            omega: Frequency array (optional)
            
        Returns:
            Bandwidth in rad/s, or None if cannot be determined
        """
        omega, mag_dB, _ = self.bode_data(omega)  # Generate Bode data
        
        # DC magnitude
        dc_mag_dB = mag_dB[0]  # Get DC magnitude (first point)
        target_mag_dB = dc_mag_dB - 3  # 3 dB down from DC
        
        # Find where magnitude crosses -3 dB point
        for i in range(len(mag_dB) - 1):  # Iterate through magnitude data
            if (mag_dB[i] - target_mag_dB) * (mag_dB[i + 1] - target_mag_dB) < 0:  # Check for sign change
                # Interpolate
                frac = abs(mag_dB[i] - target_mag_dB) / (abs(mag_dB[i] - target_mag_dB) + 
                                                         abs(mag_dB[i + 1] - target_mag_dB))  # Calculate interpolation fraction
                return omega[i] + frac * (omega[i + 1] - omega[i])  # Return interpolated bandwidth frequency
        
        return None  # Return None if bandwidth cannot be determined
    
    def resonant_frequency(self, omega: Optional[np.ndarray] = None) -> Optional[float]:  # Define method to find resonant frequency
        """
        Find resonant frequency (frequency of maximum magnitude).
        
        Only meaningful for underdamped second-order systems.
        
        Args:
            omega: Frequency array (optional)
            
        Returns:
            Resonant frequency in rad/s, or None if no resonance
        """
        omega, mag_dB, _ = self.bode_data(omega)  # Generate Bode data
        
        # Find peak
        peak_idx = np.argmax(mag_dB)  # Find index of maximum magnitude
        peak_mag = mag_dB[peak_idx]  # Get peak magnitude value
        
        # Check if there's actual resonance (peak is above DC)
        if peak_idx > 0 and peak_mag > mag_dB[0] + 0.1:  # At least 0.1 dB above DC
            return omega[peak_idx]  # Return resonant frequency
        
        return None  # Return None if no resonance detected
    
    def peak_magnitude(self, omega: Optional[np.ndarray] = None) -> Optional[float]:  # Define method to find peak magnitude
        """
        Find peak magnitude in dB.
        
        Args:
            omega: Frequency array (optional)
            
        Returns:
            Peak magnitude in dB, or None
        """
        _, mag_dB, _ = self.bode_data(omega)  # Generate Bode data (only need magnitude)
        return np.max(mag_dB)  # Return maximum magnitude value


def routh_hurwitz_coefficients(den_coeffs: List[float]) -> Tuple[np.ndarray, bool, List[str]]:  # Define function to build Routh-Hurwitz array and determine stability
    """
    Build Routh-Hurwitz array and determine stability.
    
    The Routh-Hurwitz criterion determines system stability by examining
    the sign changes in the first column of the Routh array.
    
    Args:
        den_coeffs: Denominator coefficients [a_n, a_{n-1}, ..., a_0]
    
    Returns:
        Tuple of (Routh array, is_stable, list of stability messages)
    """
    n = len(den_coeffs) - 1  # Calculate order of system from number of coefficients
    
    if n < 0:  # Check if polynomial is invalid (negative order)
        return np.array([]), False, ["Invalid polynomial"]  # Return empty array and error message
    
    if n == 0:  # Check if first-order system
        # First order: a0 is the only coefficient, stable if a0 > 0
        stable = den_coeffs[0] > 0  # Determine stability based on coefficient sign
        return np.array([[den_coeffs[0]]]), stable, ["System is stable" if stable else "System is unstable"]  # Return result for first-order
    
    # Initialize Routh array
    # Maximum rows needed = n + 1
    routh = np.zeros((n + 1, (n + 1) // 2 + 1))  # Create zero-filled array for Routh array
    
    # Fill first two rows from coefficients
    # Even powers (s^n, s^{n-2}, ...) in row 0
    # Odd powers (s^{n-1}, s^{n-3}, ...) in row 1
    
    row0_idx = 0  # Initialize index for row 0
    row1_idx = 0  # Initialize index for row 1
    
    for i, coef in enumerate(den_coeffs):  # Iterate through denominator coefficients
        power = n - i  # Calculate power of s for this coefficient
        if power % 2 == 0:  # Check if even power
            routh[0, row0_idx] = coef  # Place coefficient in row 0
            row0_idx += 1  # Increment row 0 index
        else:  # Odd power
            routh[1, row1_idx] = coef  # Place coefficient in row 1
            row1_idx += 1  # Increment row 1 index
    
    # If n is odd, second row might be shorter - pad with zeros
    # This is already handled by zero initialization
    
    # Compute remaining rows
    for i in range(2, n + 1):  # Iterate through remaining rows
        for j in range((n - i) // 2 + 1):  # Iterate through columns
            # Element (i, j) = -1/routh[i-1, 0] * det([[routh[i-1, 0], routh[i-1, j+1]],
            #                                             [routh[i-2, 0], routh[i-2, j+1]]])
            
            if routh[i - 1, 0] != 0:  # Check if divisor is not zero
                a = routh[i - 1, 0]  # Get element from previous row
                b = routh[i - 1, j + 1] if j + 1 < routh.shape[1] else 0  # Get element with bounds check
                c = routh[i - 2, 0]  # Get element from two rows back
                d = routh[i - 2, j + 1] if j + 1 < routh.shape[1] else 0  # Get element with bounds check
                
                routh[i, j] = (b * c - a * d) / a  # Calculate Routh array element
            else:
                # Handle special case: first element is zero
                # Use epsilon method or shift coefficients
                routh[i, j] = 0  # Set to zero if divisor is zero
    
    # Check sign changes in first column
    first_col = routh[:, 0]  # Extract first column of Routh array
    first_col = first_col[first_col != 0]  # Remove zero elements from first column
    
    if len(first_col) == 0:  # Check if first column is empty
        return routh, False, ["Unable to determine stability"]  # Return error if no valid elements
    
    sign_changes = 0  # Initialize sign change counter
    for i in range(len(first_col) - 1):  # Iterate through first column
        if first_col[i] * first_col[i + 1] < 0:  # Check for sign change
            sign_changes += 1  # Increment sign change counter
    
    is_stable = (sign_changes == 0)  # Determine stability (stable if no sign changes)
    
    messages = []  # Initialize messages list
    if is_stable:  # Check if system is stable
        messages.append("System is BIBO stable (no sign changes in first column)")  # Add stability message
    else:
        messages.append(f"System is unstable ({sign_changes} sign change(s) in first column)")  # Add instability message
        messages.append(f"Number of RHP poles: {sign_changes}")  # Add RHP poles count
    
    return routh, is_stable, messages  # Return Routh array, stability status, and messages


def routh_hurwitz_analysis(tf: TransferFunction) -> Dict:  # Define function to perform complete Routh-Hurwitz analysis
    """
    Perform complete Routh-Hurwitz stability analysis.
    
    Args:
        tf: TransferFunction to analyze
        
    Returns:
        Dictionary with Routh array, stability status, and messages
    """
    routh_array, is_stable, messages = routh_hurwitz_coefficients(tf.den.tolist())  # Call Routh-Hurwitz calculation
    
    return {  # Return dictionary with analysis results
        'routh_array': routh_array,
        'is_stable': is_stable,
        'messages': messages,
        'poles': tf.poles,
        'poles_in_rhp': np.sum(np.real(tf.poles) > 0)
    }


def get_frequency_response_summary(tf: TransferFunction) -> Dict:  # Define function to get complete frequency response summary
    """
    Get complete frequency response summary.
    
    Args:
        tf: TransferFunction to analyze
        
    Returns:
        Dictionary with all frequency response characteristics
    """
    analyzer = FrequencyResponseAnalyzer(tf)  # Create frequency response analyzer
    
    margins = analyzer.calculate_margins()  # Calculate gain and phase margins
    bw = analyzer.bandwidth()  # Calculate bandwidth
    wr = analyzer.resonant_frequency()  # Find resonant frequency
    peak_mag = analyzer.peak_magnitude()  # Find peak magnitude
    
    # Generate Bode data for plotting
    omega, mag_dB, phase = analyzer.bode_data()  # Generate Bode plot data
    
    return {  # Return dictionary with all frequency response data
        'gain_margin_dB': margins['gain_margin_dB'],
        'phase_margin_deg': margins['phase_margin_deg'],
        'gain_crossover_freq': margins['gain_crossover_freq'],
        'phase_crossover_freq': margins['phase_crossover_freq'],
        'bandwidth_rad_s': bw,
        'resonant_frequency_rad_s': wr,
        'peak_magnitude_dB': peak_mag,
        'bode_omega': omega,
        'bode_magnitude_dB': mag_dB,
        'bode_phase_deg': phase,
        'stability_analysis': routh_hurwitz_analysis(tf)
    }
