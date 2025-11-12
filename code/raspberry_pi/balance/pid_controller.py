"""
PID Controller Module
For balance control, joint control, and trajectory following
"""

import time

class PIDController:
    """
    PID (Proportional-Integral-Derivative) Controller
    Used for balance control and servo position control
    """

    def __init__(self, kp=1.0, ki=0.0, kd=0.0, output_limits=None):
        """
        Initialize PID controller

        Args:
            kp: Proportional gain
            ki: Integral gain
            kd: Derivative gain
            output_limits: Tuple of (min, max) output limits
        """
        self.kp = kp
        self.ki = ki
        self.kd = kd

        # Output limits
        if output_limits is None:
            self.output_min = float('-inf')
            self.output_max = float('inf')
        else:
            self.output_min, self.output_max = output_limits

        # State variables
        self.setpoint = 0.0
        self.last_error = 0.0
        self.integral = 0.0
        self.last_time = None
        self.last_output = 0.0

        # Anti-windup
        self.integral_limit = 100.0

    def set_gains(self, kp=None, ki=None, kd=None):
        """Update PID gains"""
        if kp is not None:
            self.kp = kp
        if ki is not None:
            self.ki = ki
        if kd is not None:
            self.kd = kd

    def set_setpoint(self, setpoint):
        """Set target setpoint"""
        self.setpoint = setpoint

    def reset(self):
        """Reset controller state"""
        self.integral = 0.0
        self.last_error = 0.0
        self.last_time = None
        self.last_output = 0.0

    def update(self, measured_value, dt=None):
        """
        Update PID controller

        Args:
            measured_value: Current measured value
            dt: Time delta (optional, will auto-calculate if None)

        Returns:
            float: Control output
        """
        # Calculate time delta
        current_time = time.time()
        if dt is None:
            if self.last_time is None:
                dt = 0.0
            else:
                dt = current_time - self.last_time
        self.last_time = current_time

        # Avoid division by zero
        if dt <= 0.0:
            dt = 0.001

        # Calculate error
        error = self.setpoint - measured_value

        # Proportional term
        p_term = self.kp * error

        # Integral term with anti-windup
        self.integral += error * dt
        # Clamp integral to prevent windup
        self.integral = max(-self.integral_limit, min(self.integral, self.integral_limit))
        i_term = self.ki * self.integral

        # Derivative term
        derivative = (error - self.last_error) / dt if dt > 0 else 0.0
        d_term = self.kd * derivative

        # Calculate output
        output = p_term + i_term + d_term

        # Apply output limits
        output = max(self.output_min, min(output, self.output_max))

        # Save state
        self.last_error = error
        self.last_output = output

        return output

    def get_components(self):
        """
        Get individual PID components for debugging

        Returns:
            tuple: (p_term, i_term, d_term)
        """
        error = self.setpoint - self.last_error  # Approximation
        p_term = self.kp * error
        i_term = self.ki * self.integral
        d_term = self.kd * (error - self.last_error)
        return (p_term, i_term, d_term)

    def __str__(self):
        """String representation"""
        return f"PID(Kp={self.kp}, Ki={self.ki}, Kd={self.kd}, SP={self.setpoint:.2f}, Out={self.last_output:.2f})"


class BalanceController:
    """
    Balance Controller using dual PID loops
    Controls roll and pitch independently
    """

    def __init__(self, roll_gains=(1.5, 0.2, 0.1), pitch_gains=(1.5, 0.2, 0.1)):
        """
        Initialize balance controller

        Args:
            roll_gains: (kp, ki, kd) for roll control
            pitch_gains: (kp, ki, kd) for pitch control
        """
        # Create PID controllers
        self.roll_pid = PIDController(
            kp=roll_gains[0],
            ki=roll_gains[1],
            kd=roll_gains[2],
            output_limits=(-30, 30)  # Maximum correction angle in degrees
        )

        self.pitch_pid = PIDController(
            kp=pitch_gains[0],
            ki=pitch_gains[1],
            kd=pitch_gains[2],
            output_limits=(-30, 30)
        )

        # Target orientation (normally 0, 0)
        self.target_roll = 0.0
        self.target_pitch = 0.0

        # Correction angles
        self.roll_correction = 0.0
        self.pitch_correction = 0.0

    def set_target_orientation(self, roll=0.0, pitch=0.0):
        """
        Set target orientation

        Args:
            roll: Target roll angle in degrees
            pitch: Target pitch angle in degrees
        """
        self.target_roll = roll
        self.target_pitch = pitch
        self.roll_pid.set_setpoint(roll)
        self.pitch_pid.set_setpoint(pitch)

    def update(self, current_roll, current_pitch, dt=None):
        """
        Update balance controller

        Args:
            current_roll: Current roll angle in degrees
            current_pitch: Current pitch angle in degrees
            dt: Time delta (optional)

        Returns:
            tuple: (roll_correction, pitch_correction) in degrees
        """
        # Update PIDs
        self.roll_correction = self.roll_pid.update(current_roll, dt)
        self.pitch_correction = self.pitch_pid.update(current_pitch, dt)

        return (self.roll_correction, self.pitch_correction)

    def get_ankle_adjustments(self, foot='both'):
        """
        Convert balance corrections to ankle adjustments

        Args:
            foot: 'left', 'right', or 'both'

        Returns:
            dict: Ankle angle adjustments
        """
        adjustments = {}

        if foot in ['left', 'both']:
            adjustments['left_ankle_pitch'] = self.pitch_correction
            adjustments['left_ankle_roll'] = self.roll_correction

        if foot in ['right', 'both']:
            adjustments['right_ankle_pitch'] = self.pitch_correction
            adjustments['right_ankle_roll'] = self.roll_correction

        return adjustments

    def get_hip_adjustments(self):
        """
        Convert balance corrections to hip adjustments

        Returns:
            dict: Hip angle adjustments
        """
        return {
            'left_hip_roll': -self.roll_correction * 0.5,
            'right_hip_roll': -self.roll_correction * 0.5,
            'left_hip_pitch': -self.pitch_correction * 0.5,
            'right_hip_pitch': -self.pitch_correction * 0.5,
        }

    def reset(self):
        """Reset both PIDs"""
        self.roll_pid.reset()
        self.pitch_pid.reset()

    def __str__(self):
        """String representation"""
        return (f"Balance: Roll correction={self.roll_correction:6.2f}°, "
                f"Pitch correction={self.pitch_correction:6.2f}°")


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("PID Controller Test")
    print("=" * 50)

    # Test 1: Simple PID controller
    print("\nTest 1: Simple PID tracking")
    pid = PIDController(kp=1.0, ki=0.1, kd=0.05, output_limits=(-10, 10))
    pid.set_setpoint(10.0)

    measured = 0.0
    for i in range(50):
        output = pid.update(measured, dt=0.1)
        measured += output * 0.1  # Simulate system response
        print(f"Step {i:2d}: Setpoint={pid.setpoint:5.1f}, Measured={measured:6.2f}, Output={output:6.2f}")

    # Test 2: Balance controller
    print("\n" + "=" * 50)
    print("Test 2: Balance Controller")
    balance = BalanceController(
        roll_gains=(2.0, 0.2, 0.1),
        pitch_gains=(2.0, 0.2, 0.1)
    )

    # Simulate tilting robot
    current_roll = 10.0  # Robot tilted 10 degrees
    current_pitch = 5.0  # Robot tilted 5 degrees

    print(f"\nInitial tilt: Roll={current_roll}°, Pitch={current_pitch}°")
    print("Applying balance corrections...\n")

    for i in range(20):
        roll_corr, pitch_corr = balance.update(current_roll, current_pitch, dt=0.1)

        # Simulate correction effect
        current_roll -= roll_corr * 0.1
        current_pitch -= pitch_corr * 0.1

        print(f"Step {i:2d}: Roll={current_roll:6.2f}° (corr={roll_corr:6.2f}°), "
              f"Pitch={current_pitch:6.2f}° (corr={pitch_corr:6.2f}°)")

        # Get ankle adjustments
        if i == 10:
            print(f"\nAnkle adjustments: {balance.get_ankle_adjustments()}")

    print("\n" + "=" * 50)
    print("Test complete!")
