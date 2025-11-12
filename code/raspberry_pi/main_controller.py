"""
Main Robot Controller
Integrates all subsystems and provides high-level control
"""

import sys
import time
import threading
import signal

# Add module paths
sys.path.append('./sensors')
sys.path.append('./balance')
sys.path.append('./walking')
sys.path.append('./vision')
sys.path.append('./safety')
sys.path.append('../config')

# Import all modules
from imu_sensor import IMUSensor
from force_sensors import ForceSensorArray
from ultrasonic_sensors import UltrasonicSensorArray
from servo_controller import RobotServoController
from pid_controller import BalanceController
from zmp_calculator import ZMPCalculator
from gait_generator import GaitGenerator
from camera_system import CameraSystem, ObjectDetector
from emergency_system import EmergencySystem

# Import config
import robot_config as config


class HumanoidRobot:
    """
    Main humanoid robot controller
    Coordinates all subsystems for complete robot operation
    """

    def __init__(self):
        """Initialize robot and all subsystems"""
        print("=" * 70)
        print("Initializing 3-Feet Humanoid Robot")
        print("=" * 70)

        # Robot state
        self.state = 'INIT'  # INIT, READY, WALKING, EMERGENCY, SHUTDOWN
        self.running = False

        # Initialize all subsystems
        self._init_sensors()
        self._init_controllers()
        self._init_safety()
        self._init_vision()

        # Control thread
        self.control_thread = None
        self.control_rate = config.TIMING['main_loop_rate']  # Hz

        # Signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        print("\nRobot initialization complete!")
        self.state = 'READY'

    def _init_sensors(self):
        """Initialize all sensors"""
        print("\nInitializing sensors...")

        # IMU for balance
        print("  - IMU sensor...")
        self.imu = IMUSensor(
            address=config.SENSORS['imu']['i2c_address'],
            filter_alpha=config.BALANCE['imu_filter_alpha']
        )
        self.imu.calibrate(samples=100)

        # Force sensors on feet
        print("  - Force sensors...")
        self.force_sensors = ForceSensorArray()

        # Ultrasonic sensors
        print("  - Ultrasonic sensors...")
        self.ultrasonic = UltrasonicSensorArray(config.SENSORS['ultrasonic'])
        self.ultrasonic.start_continuous_reading()

        print("Sensors initialized")

    def _init_controllers(self):
        """Initialize control systems"""
        print("\nInitializing controllers...")

        # Servo controller
        print("  - Servo controller...")
        self.servo_controller = RobotServoController(
            config=config,
            mode='serial'  # or 'pwm'
        )

        # Balance controller
        print("  - Balance controller...")
        self.balance_controller = BalanceController(
            roll_gains=tuple(config.BALANCE['pid_roll'].values()),
            pitch_gains=tuple(config.BALANCE['pid_pitch'].values())
        )

        # ZMP calculator
        print("  - ZMP calculator...")
        self.zmp = ZMPCalculator(
            foot_length=config.LEG_GEOMETRY['foot_length'],
            foot_width=config.LEG_GEOMETRY['foot_width']
        )

        # Gait generator
        print("  - Gait generator...")
        self.gait = GaitGenerator(config.WALKING)

        print("Controllers initialized")

    def _init_safety(self):
        """Initialize safety system"""
        print("\nInitializing safety system...")

        self.emergency = EmergencySystem(
            config=config.SAFETY,
            imu_sensor=self.imu,
            servo_controller=self.servo_controller.controller
        )

        # Add emergency callback
        self.emergency.add_emergency_callback(self._emergency_callback)

        # Start safety monitoring
        self.emergency.start_monitoring()

        print("Safety system initialized")

    def _init_vision(self):
        """Initialize vision system"""
        print("\nInitializing vision system...")

        self.camera = CameraSystem(
            camera_id=config.VISION['camera']['device_id'],
            resolution=config.VISION['camera']['resolution'],
            fps=config.VISION['camera']['fps']
        )
        self.camera.start_capture()

        self.object_detector = ObjectDetector(method='haar_cascade')

        print("Vision system initialized")

    def _emergency_callback(self, reason):
        """Callback when emergency is triggered"""
        print(f"\n!!! EMERGENCY STOP: {reason} !!!")
        self.state = 'EMERGENCY'
        self.stop_walking()

    def _signal_handler(self, sig, frame):
        """Handle shutdown signals"""
        print("\n\nShutdown signal received...")
        self.shutdown()
        sys.exit(0)

    def start_control_loop(self):
        """Start main control loop in background thread"""
        if self.running:
            print("Control loop already running")
            return

        self.running = True
        self.control_thread = threading.Thread(target=self._control_loop)
        self.control_thread.daemon = True
        self.control_thread.start()

        print("\nControl loop started at", self.control_rate, "Hz")

    def stop_control_loop(self):
        """Stop control loop"""
        self.running = False
        if self.control_thread:
            self.control_thread.join(timeout=2)
        print("Control loop stopped")

    def _control_loop(self):
        """Main control loop - runs at fixed rate"""
        dt = 1.0 / self.control_rate
        last_time = time.time()

        while self.running:
            loop_start = time.time()

            # Reset watchdog
            self.emergency.reset_watchdog()

            # Check for emergency
            if self.emergency.emergency_active:
                time.sleep(dt)
                continue

            # Update IMU
            self.imu.update()

            # Read force sensors
            forces = self.force_sensors.read_sensors()

            # Calculate ZMP
            self.zmp.set_support_polygon('both')  # Update based on gait
            self.zmp.calculate_zmp_from_forces(forces['left'])

            # Update balance controller
            roll, pitch, yaw = self.imu.get_orientation()
            roll_corr, pitch_corr = self.balance_controller.update(roll, pitch, dt)

            # Update gait if walking
            if self.state == 'WALKING':
                trajectory = self.gait.update(dt)

                # Get joint angles from gait
                joint_angles = self.gait.get_joint_angles(trajectory)

                # Apply balance corrections
                ankle_adj = self.balance_controller.get_ankle_adjustments()
                for joint, adjustment in ankle_adj.items():
                    if joint in joint_angles:
                        joint_angles[joint] += adjustment

                # Send to servos
                self.servo_controller.apply_joint_angles(joint_angles, smooth=True)

            # Sleep to maintain loop rate
            elapsed = time.time() - loop_start
            sleep_time = max(0, dt - elapsed)
            time.sleep(sleep_time)

    def stand_up(self):
        """Stand in ready position"""
        print("Standing up...")
        self.servo_controller.set_pose('standing')
        self.state = 'READY'
        print("Ready to walk")

    def start_walking(self, direction='forward'):
        """
        Start walking

        Args:
            direction: Walking direction ('forward', 'backward', 'left', 'right')
        """
        if self.emergency.emergency_active:
            print("Cannot walk - emergency active")
            return

        if self.state != 'READY' and self.state != 'WALKING':
            print("Robot not ready - please stand up first")
            return

        print(f"Starting to walk {direction}...")
        self.gait.start_walking(direction)
        self.state = 'WALKING'

    def stop_walking(self):
        """Stop walking"""
        if self.state == 'WALKING':
            print("Stopping walking...")
            self.gait.stop_walking()
            self.state = 'READY'

    def get_status(self):
        """
        Get complete robot status

        Returns:
            dict: Robot status
        """
        status = {
            'state': self.state,
            'emergency': self.emergency.get_status(),
            'imu': {
                'orientation': self.imu.get_orientation(),
                'balanced': self.imu.is_balanced(),
            },
            'forces': self.force_sensors.get_weight_distribution(),
            'obstacles': self.ultrasonic.get_obstacle_map(),
            'gait': {
                'is_walking': self.gait.is_walking,
                'phase': self.gait.phase,
                'step_count': self.gait.step_count,
            }
        }
        return status

    def print_status(self):
        """Print human-readable status"""
        status = self.get_status()

        print("\n" + "=" * 70)
        print("ROBOT STATUS")
        print("=" * 70)
        print(f"State: {status['state']}")
        print(f"Emergency: {status['emergency']['emergency_active']}")
        print(f"\nOrientation: Roll={status['imu']['orientation'][0]:6.2f}° "
              f"Pitch={status['imu']['orientation'][1]:6.2f}° "
              f"Yaw={status['imu']['orientation'][2]:6.2f}°")
        print(f"Balanced: {status['imu']['balanced']}")
        print(f"\nWeight Distribution: L={status['forces']['left']:.1f}% "
              f"R={status['forces']['right']:.1f}%")
        print(f"\nObstacles: {status['obstacles']}")
        print(f"\nWalking: {status['gait']['is_walking']} "
              f"| Phase: {status['gait']['phase']:.2f} "
              f"| Steps: {status['gait']['step_count']}")
        print("=" * 70)

    def shutdown(self):
        """Shutdown robot safely"""
        print("\nShutting down robot...")

        self.state = 'SHUTDOWN'

        # Stop walking
        if self.gait.is_walking:
            self.stop_walking()

        # Stop control loop
        self.stop_control_loop()

        # Stop safety monitoring
        self.emergency.stop_monitoring()

        # Stop sensors
        self.ultrasonic.stop_continuous_reading()
        self.camera.release()

        # Relax servos
        self.servo_controller.controller.relax_all_servos()

        print("Robot shutdown complete")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================
def main():
    """Main entry point"""
    print("\n")
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║      3-FEET HUMANOID ROBOT - MAIN CONTROLLER                      ║")
    print("║      Make in India | Atmanirbhar Bharat                           ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    print("\n")

    # Create robot
    robot = HumanoidRobot()

    # Start control loop
    robot.start_control_loop()

    # Stand up
    time.sleep(1)
    robot.stand_up()

    # Interactive commands
    print("\n" + "=" * 70)
    print("ROBOT READY - Enter commands:")
    print("  w - Start walking forward")
    print("  s - Stop walking")
    print("  q - Quit")
    print("  stat - Print status")
    print("=" * 70 + "\n")

    try:
        while True:
            cmd = input("> ").strip().lower()

            if cmd == 'w':
                robot.start_walking('forward')

            elif cmd == 's':
                robot.stop_walking()

            elif cmd == 'q':
                break

            elif cmd == 'stat':
                robot.print_status()

            elif cmd == 'stand':
                robot.stand_up()

            else:
                print("Unknown command")

    except KeyboardInterrupt:
        print("\n")

    finally:
        robot.shutdown()

    print("\nGoodbye!\n")


if __name__ == "__main__":
    main()
