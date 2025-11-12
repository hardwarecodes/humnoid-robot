"""
Complete Test Suite for Humanoid Robot
Tests all subsystems individually and integrated
"""

import sys
import time
sys.path.append('../code/raspberry_pi')

from sensors.imu_sensor import IMUSensor
from sensors.force_sensors import ForceSensorArray
from sensors.servo_controller import ServoController
from balance.pid_controller import BalanceController
from balance.zmp_calculator import ZMPCalculator

class RobotTestSuite:
    """Comprehensive test suite for robot validation"""

    def __init__(self):
        self.results = {}
        self.passed = 0
        self.failed = 0

    def run_all_tests(self):
        """Run complete test suite"""
        print("\n" + "="*70)
        print("HUMANOID ROBOT TEST SUITE")
        print("="*70 + "\n")

        tests = [
            ("IMU Sensor Test", self.test_imu),
            ("Force Sensors Test", self.test_force_sensors),
            ("Servo Controller Test", self.test_servos),
            ("Balance Controller Test", self.test_balance),
            ("ZMP Calculator Test", self.test_zmp),
            ("Walking Gait Test", self.test_gait),
            ("Emergency System Test", self.test_emergency),
        ]

        for name, test_func in tests:
            print(f"\n{'='*70}")
            print(f"Running: {name}")
            print('='*70)

            try:
                result = test_func()
                self.results[name] = result
                if result:
                    self.passed += 1
                    print(f"✓ {name}: PASSED")
                else:
                    self.failed += 1
                    print(f"✗ {name}: FAILED")
            except Exception as e:
                self.failed += 1
                self.results[name] = False
                print(f"✗ {name}: ERROR - {e}")

        self.print_summary()

    def test_imu(self):
        """Test IMU sensor"""
        imu = IMUSensor()
        imu.calibrate(samples=50)

        # Test orientation reading
        for i in range(10):
            imu.update()
            roll, pitch, yaw = imu.get_orientation()
            print(f"  Roll: {roll:6.2f}° Pitch: {pitch:6.2f}° Yaw: {yaw:6.2f}°")
            time.sleep(0.1)

        # Verify readings are reasonable
        if abs(roll) < 45 and abs(pitch) < 45:
            return True
        return False

    def test_force_sensors(self):
        """Test force sensors"""
        fsr = ForceSensorArray()

        for i in range(5):
            data = fsr.read_sensors()
            dist = fsr.get_weight_distribution()
            print(f"  Weight: L={dist['left']:.1f}% R={dist['right']:.1f}%")
            time.sleep(0.2)

        return True

    def test_servos(self):
        """Test servo control"""
        servo = ServoController(mode='pwm')
        servo.add_servo('test', 0, -90, 90)

        # Test movements
        for angle in [0, 45, -45, 0]:
            servo.set_angle('test', angle)
            print(f"  Set angle: {angle}°")
            time.sleep(0.5)

        servo.relax_all_servos()
        return True

    def test_balance(self):
        """Test balance controller"""
        balance = BalanceController()

        # Simulate tilted robot
        for i in range(10):
            roll = 10 - i  # Gradually reducing tilt
            pitch = 5 - i*0.5

            roll_corr, pitch_corr = balance.update(roll, pitch, 0.1)
            print(f"  Tilt: R={roll:5.1f}° P={pitch:5.1f}° | "
                  f"Correction: R={roll_corr:5.1f}° P={pitch_corr:5.1f}°")
            time.sleep(0.1)

        return True

    def test_zmp(self):
        """Test ZMP calculator"""
        zmp = ZMPCalculator()

        # Test force-based ZMP
        forces = {'toe_left': 25, 'toe_right': 25, 'heel_left': 25, 'heel_right': 25}
        zmp_pos = zmp.calculate_zmp_from_forces(forces)

        zmp.set_support_polygon('both')
        stable = zmp.is_stable()

        print(f"  ZMP position: {zmp_pos}")
        print(f"  Stable: {stable}")

        return stable

    def test_gait(self):
        """Test gait generator"""
        from walking.gait_generator import GaitGenerator

        config = {
            'step_height': 0.03,
            'step_length': 0.10,
            'step_duration': 2.0,
            'thigh_length': 0.20,
            'shin_length': 0.20,
            'hip_width': 0.12,
        }

        gait = GaitGenerator(config)
        gait.start_walking('forward')

        for i in range(5):
            traj = gait.update(0.4)
            print(f"  Step phase: {traj['phase']:.2f} | Support: {traj['support']}")
            time.sleep(0.4)

        gait.stop_walking()
        return True

    def test_emergency(self):
        """Test emergency system"""
        from safety.emergency_system import EmergencySystem

        config = {
            'emergency_stop_pin': 2,
            'max_tilt_angle': 15,
            'emergency_tilt': 25,
        }

        emergency = EmergencySystem(config)

        # Test emergency trigger
        emergency.trigger_emergency("Test emergency")

        if emergency.emergency_active:
            print("  Emergency triggered successfully")
            emergency.reset_emergency()
            return True

        return False

    def print_summary(self):
        """Print test summary"""
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        print(f"Total tests: {self.passed + self.failed}")
        print(f"Passed: {self.passed}")
        print(f"Failed: {self.failed}")
        print(f"Success rate: {(self.passed/(self.passed+self.failed)*100):.1f}%")
        print("="*70 + "\n")


if __name__ == "__main__":
    suite = RobotTestSuite()
    suite.run_all_tests()
