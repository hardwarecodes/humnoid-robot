"""
Servo Motor Controller
Controls all servos via PCA9685 PWM driver or Arduino
"""

import time
import math

try:
    import board
    import busio
    from adafruit_pca9685 import PCA9685
    from adafruit_motor import servo
    PCA9685_AVAILABLE = True
except ImportError:
    print("Warning: PCA9685 library not available. Running in simulation mode.")
    PCA9685_AVAILABLE = False

try:
    import serial
    SERIAL_AVAILABLE = True
except ImportError:
    print("Warning: Serial library not available.")
    SERIAL_AVAILABLE = False


class ServoController:
    """
    Control multiple servos using PCA9685 16-channel PWM driver
    or via Serial communication with Arduino
    """

    def __init__(self, mode='pwm', device='/dev/ttyACM0', baudrate=115200):
        """
        Initialize servo controller

        Args:
            mode: 'pwm' for PCA9685 or 'serial' for Arduino control
            device: Serial device path (for serial mode)
            baudrate: Serial baudrate (for serial mode)
        """
        self.mode = mode
        self.servos = {}
        self.servo_positions = {}  # Current positions
        self.servo_limits = {}     # Min/max angles
        self.servo_offsets = {}    # Calibration offsets

        if mode == 'pwm':
            self._init_pwm()
        elif mode == 'serial':
            self._init_serial(device, baudrate)

        print(f"Servo controller initialized in {mode} mode")

    def _init_pwm(self):
        """Initialize PCA9685 PWM driver"""
        if not PCA9685_AVAILABLE:
            print("PWM mode not available - running in simulation")
            self.pca = None
            return

        try:
            i2c = busio.I2C(board.SCL, board.SDA)
            self.pca = PCA9685(i2c)
            self.pca.frequency = 50  # 50Hz for servos
            print("PCA9685 initialized at 50Hz")
        except Exception as e:
            print(f"Error initializing PCA9685: {e}")
            self.pca = None

    def _init_serial(self, device, baudrate):
        """Initialize Serial communication with Arduino"""
        if not SERIAL_AVAILABLE:
            print("Serial mode not available - running in simulation")
            self.serial = None
            return

        try:
            self.serial = serial.Serial(device, baudrate, timeout=1)
            time.sleep(2)  # Wait for Arduino to reset
            print(f"Serial connection established: {device} at {baudrate}")
        except Exception as e:
            print(f"Error initializing serial: {e}")
            self.serial = None

    def add_servo(self, name, channel, min_angle=-90, max_angle=90, center_offset=0):
        """
        Add a servo to the controller

        Args:
            name: Servo name (e.g., 'left_knee')
            channel: PWM channel (0-15 for PCA9685) or servo number for Arduino
            min_angle: Minimum angle in degrees
            max_angle: Maximum angle in degrees
            center_offset: Calibration offset in degrees
        """
        self.servos[name] = channel
        self.servo_limits[name] = (min_angle, max_angle)
        self.servo_offsets[name] = center_offset
        self.servo_positions[name] = 0  # Initialize to center

        print(f"Added servo '{name}' on channel {channel} ({min_angle}° to {max_angle}°)")

    def set_angle(self, name, angle, speed=None):
        """
        Set servo to specific angle

        Args:
            name: Servo name
            angle: Target angle in degrees
            speed: Movement speed (degrees/second) - None for instant
        """
        if name not in self.servos:
            print(f"Warning: Servo '{name}' not found")
            return

        # Apply offset
        angle_adjusted = angle + self.servo_offsets[name]

        # Clamp to limits
        min_angle, max_angle = self.servo_limits[name]
        angle_clamped = max(min_angle, min(angle_adjusted, max_angle))

        if angle_adjusted != angle_clamped:
            print(f"Warning: Angle {angle_adjusted:.1f}° clamped to {angle_clamped:.1f}° for {name}")

        # Move servo based on mode
        if self.mode == 'pwm':
            self._set_pwm_angle(name, angle_clamped)
        elif self.mode == 'serial':
            self._set_serial_angle(name, angle_clamped)

        self.servo_positions[name] = angle_clamped

    def _set_pwm_angle(self, name, angle):
        """Set servo angle via PWM"""
        if not self.pca:
            return

        channel = self.servos[name]

        # Convert angle to pulse width
        # Standard servo: 1ms (0°) to 2ms (180°)
        # At 50Hz: 1ms = 1/20 = 0.05 = 204.8 counts (4096 counts per cycle)
        # 2ms = 2/20 = 0.1 = 409.6 counts

        # Map -90° to +90° => 1ms to 2ms
        angle_normalized = (angle + 90) / 180.0  # 0 to 1
        pulse_min = 150  # ~0.73ms (adjust based on your servos)
        pulse_max = 600  # ~2.93ms
        pulse = int(pulse_min + angle_normalized * (pulse_max - pulse_min))

        try:
            self.pca.channels[channel].duty_cycle = pulse
        except Exception as e:
            print(f"Error setting PWM for {name}: {e}")

    def _set_serial_angle(self, name, angle):
        """Set servo angle via Serial to Arduino"""
        if not self.serial:
            return

        channel = self.servos[name]

        # Send command to Arduino: "S,channel,angle\n"
        command = f"S,{channel},{int(angle)}\n"
        try:
            self.serial.write(command.encode())
        except Exception as e:
            print(f"Error sending serial command for {name}: {e}")

    def set_multiple_angles(self, angle_dict, interpolate=False, duration=1.0):
        """
        Set multiple servos at once

        Args:
            angle_dict: Dictionary of {servo_name: angle}
            interpolate: If True, smoothly interpolate to target angles
            duration: Duration of interpolation in seconds
        """
        if not interpolate:
            # Set all instantly
            for name, angle in angle_dict.items():
                self.set_angle(name, angle)
        else:
            # Interpolate smoothly
            self._interpolate_to_angles(angle_dict, duration)

    def _interpolate_to_angles(self, target_angles, duration):
        """
        Smoothly interpolate servos to target angles

        Args:
            target_angles: Dictionary of {servo_name: angle}
            duration: Duration in seconds
        """
        # Get starting angles
        start_angles = {}
        for name in target_angles:
            if name in self.servo_positions:
                start_angles[name] = self.servo_positions[name]
            else:
                start_angles[name] = 0

        # Interpolate
        steps = int(duration * 50)  # 50Hz update rate
        dt = duration / steps

        for step in range(steps + 1):
            alpha = step / steps  # 0 to 1

            for name, target_angle in target_angles.items():
                if name in start_angles:
                    current_angle = start_angles[name] + alpha * (target_angle - start_angles[name])
                    self.set_angle(name, current_angle)

            time.sleep(dt)

    def get_angle(self, name):
        """
        Get current servo angle

        Args:
            name: Servo name

        Returns:
            float: Current angle in degrees
        """
        return self.servo_positions.get(name, 0)

    def get_all_angles(self):
        """
        Get all current servo angles

        Returns:
            dict: All servo angles
        """
        return self.servo_positions.copy()

    def center_all_servos(self):
        """Move all servos to center position (0°)"""
        print("Centering all servos...")
        for name in self.servos:
            self.set_angle(name, 0)
        time.sleep(1)
        print("All servos centered")

    def relax_all_servos(self):
        """Turn off all servos (relax mode)"""
        if self.mode == 'pwm' and self.pca:
            for channel in range(16):
                try:
                    self.pca.channels[channel].duty_cycle = 0
                except:
                    pass
            print("All servos relaxed")
        elif self.mode == 'serial' and self.serial:
            self.serial.write(b"RELAX\n")
            print("All servos relaxed")

    def calibrate_servo(self, name, offset):
        """
        Calibrate servo by setting offset

        Args:
            name: Servo name
            offset: Offset angle in degrees
        """
        if name in self.servo_offsets:
            self.servo_offsets[name] = offset
            print(f"Servo '{name}' offset set to {offset}°")
        else:
            print(f"Warning: Servo '{name}' not found")

    def set_speed_limit(self, max_speed):
        """
        Set maximum servo speed

        Args:
            max_speed: Maximum speed in degrees/second
        """
        # TODO: Implement speed limiting
        pass

    def emergency_stop(self):
        """Emergency stop - freeze all servos at current position"""
        print("EMERGENCY STOP!")
        # In PWM mode, servos will hold position
        # In serial mode, send STOP command
        if self.mode == 'serial' and self.serial:
            self.serial.write(b"STOP\n")

    def __del__(self):
        """Cleanup on destruction"""
        if self.mode == 'serial' and self.serial:
            self.serial.close()


# ============================================================================
# Wrapper class for complete robot control
# ============================================================================
class RobotServoController:
    """
    High-level robot servo controller
    Manages all 28+ servos for complete humanoid robot
    """

    def __init__(self, config, mode='pwm'):
        """
        Initialize robot servo controller

        Args:
            config: Robot configuration dictionary
            mode: 'pwm' or 'serial'
        """
        self.controller = ServoController(mode=mode)
        self.config = config

        # Add all servos from config
        self._setup_servos()

    def _setup_servos(self):
        """Setup all servos from configuration"""
        joints = self.config.get('JOINTS', {})

        for joint_name, joint_config in joints.items():
            self.controller.add_servo(
                name=joint_name,
                channel=joint_config['pin'],
                min_angle=joint_config['min'],
                max_angle=joint_config['max'],
                center_offset=joint_config['center']
            )

    def set_pose(self, pose_name):
        """
        Set robot to predefined pose

        Args:
            pose_name: Name of pose ('standing', 'sitting', 'crouching', etc.)
        """
        poses = {
            'standing': {
                # Legs straight, arms at sides
                'left_hip_pitch': 0, 'right_hip_pitch': 0,
                'left_knee': 0, 'right_knee': 0,
                'left_ankle_pitch': 0, 'right_ankle_pitch': 0,
            },
            'crouching': {
                # Legs bent for low center of gravity
                'left_hip_pitch': 45, 'right_hip_pitch': 45,
                'left_knee': 90, 'right_knee': 90,
                'left_ankle_pitch': -45, 'right_ankle_pitch': -45,
            },
            'ready': {
                # Ready to walk position
                'left_hip_pitch': 10, 'right_hip_pitch': 10,
                'left_knee': 20, 'right_knee': 20,
                'left_ankle_pitch': -10, 'right_ankle_pitch': -10,
            }
        }

        if pose_name in poses:
            print(f"Setting pose: {pose_name}")
            self.controller.set_multiple_angles(poses[pose_name], interpolate=True, duration=2.0)
        else:
            print(f"Unknown pose: {pose_name}")

    def apply_joint_angles(self, joint_angles, smooth=True):
        """
        Apply joint angles from gait generator or other source

        Args:
            joint_angles: Dictionary of joint angles
            smooth: If True, interpolate smoothly
        """
        if smooth:
            self.controller.set_multiple_angles(joint_angles, interpolate=True, duration=0.1)
        else:
            self.controller.set_multiple_angles(joint_angles, interpolate=False)


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("Servo Controller Test")
    print("=" * 60)

    # Create controller
    controller = ServoController(mode='pwm')  # or 'serial'

    # Add test servos
    controller.add_servo('left_knee', 0, min_angle=0, max_angle=150)
    controller.add_servo('right_knee', 1, min_angle=0, max_angle=150)
    controller.add_servo('left_ankle', 2, min_angle=-30, max_angle=30)

    # Test 1: Center all servos
    print("\nTest 1: Centering servos")
    controller.center_all_servos()

    # Test 2: Move individual servo
    print("\nTest 2: Moving left_knee to 90°")
    controller.set_angle('left_knee', 90)
    time.sleep(1)

    # Test 3: Move multiple servos
    print("\nTest 3: Moving multiple servos")
    controller.set_multiple_angles({
        'left_knee': 45,
        'right_knee': 45,
        'left_ankle': 15
    }, interpolate=True, duration=2.0)

    # Test 4: Get current angles
    print("\nTest 4: Current angles:")
    angles = controller.get_all_angles()
    for name, angle in angles.items():
        print(f"  {name}: {angle:.1f}°")

    # Cleanup
    print("\nRelaxing servos...")
    controller.relax_all_servos()

    print("\n" + "=" * 60)
    print("Test complete!")
