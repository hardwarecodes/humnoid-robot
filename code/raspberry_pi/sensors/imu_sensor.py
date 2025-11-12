"""
IMU Sensor Module - MPU9250/MPU6050
Handles gyroscope, accelerometer, and magnetometer data
Provides filtered orientation data for balance control
"""

import time
import math
import numpy as np
try:
    import smbus
except ImportError:
    print("Warning: smbus not available. Running in simulation mode.")
    smbus = None

class IMUSensor:
    """
    IMU Sensor class for MPU9250/MPU6050
    Provides roll, pitch, yaw angles with complementary filter
    """

    # MPU9250 Register Addresses
    MPU9250_ADDRESS = 0x68
    PWR_MGMT_1 = 0x6B
    ACCEL_XOUT_H = 0x3B
    GYRO_XOUT_H = 0x43
    TEMP_OUT_H = 0x41

    # Sensitivity scale factors
    ACCEL_SCALE = 16384.0  # for ±2g
    GYRO_SCALE = 131.0     # for ±250°/s

    def __init__(self, address=0x68, bus=1, filter_alpha=0.98):
        """
        Initialize IMU sensor

        Args:
            address: I2C address of MPU9250
            bus: I2C bus number (1 for Raspberry Pi)
            filter_alpha: Complementary filter coefficient (0.9-0.99)
        """
        self.address = address
        self.filter_alpha = filter_alpha
        self.beta = 1 - filter_alpha

        # Initialize orientation
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0

        # Raw sensor data
        self.accel_x = 0.0
        self.accel_y = 0.0
        self.accel_z = 0.0
        self.gyro_x = 0.0
        self.gyro_y = 0.0
        self.gyro_z = 0.0
        self.temperature = 0.0

        # Calibration offsets
        self.gyro_x_offset = 0.0
        self.gyro_y_offset = 0.0
        self.gyro_z_offset = 0.0
        self.accel_x_offset = 0.0
        self.accel_y_offset = 0.0
        self.accel_z_offset = 0.0

        # Timing
        self.last_update_time = time.time()
        self.dt = 0.01  # Default 10ms

        # Initialize I2C bus
        if smbus:
            try:
                self.bus = smbus.SMBus(bus)
                self.initialize()
                print(f"IMU initialized at address 0x{address:02X}")
            except Exception as e:
                print(f"Error initializing IMU: {e}")
                self.bus = None
        else:
            self.bus = None
            print("IMU running in simulation mode")

    def initialize(self):
        """Initialize MPU9250 sensor"""
        if not self.bus:
            return

        # Wake up MPU9250
        self.bus.write_byte_data(self.address, self.PWR_MGMT_1, 0x00)
        time.sleep(0.1)

        # Set accelerometer range to ±4g
        self.bus.write_byte_data(self.address, 0x1C, 0x08)

        # Set gyroscope range to ±500°/s
        self.bus.write_byte_data(self.address, 0x1B, 0x08)

        time.sleep(0.1)

    def read_raw_data(self, addr):
        """Read 16-bit signed data from sensor"""
        if not self.bus:
            return 0

        try:
            high = self.bus.read_byte_data(self.address, addr)
            low = self.bus.read_byte_data(self.address, addr + 1)
            value = (high << 8) | low

            if value > 32767:
                value -= 65536

            return value
        except:
            return 0

    def read_sensors(self):
        """Read all sensor data"""
        # Read accelerometer
        accel_x_raw = self.read_raw_data(self.ACCEL_XOUT_H)
        accel_y_raw = self.read_raw_data(self.ACCEL_XOUT_H + 2)
        accel_z_raw = self.read_raw_data(self.ACCEL_XOUT_H + 4)

        # Read gyroscope
        gyro_x_raw = self.read_raw_data(self.GYRO_XOUT_H)
        gyro_y_raw = self.read_raw_data(self.GYRO_XOUT_H + 2)
        gyro_z_raw = self.read_raw_data(self.GYRO_XOUT_H + 4)

        # Read temperature
        temp_raw = self.read_raw_data(self.TEMP_OUT_H)

        # Convert to physical units
        self.accel_x = (accel_x_raw / self.ACCEL_SCALE) - self.accel_x_offset
        self.accel_y = (accel_y_raw / self.ACCEL_SCALE) - self.accel_y_offset
        self.accel_z = (accel_z_raw / self.ACCEL_SCALE) - self.accel_z_offset

        self.gyro_x = (gyro_x_raw / self.GYRO_SCALE) - self.gyro_x_offset
        self.gyro_y = (gyro_y_raw / self.GYRO_SCALE) - self.gyro_y_offset
        self.gyro_z = (gyro_z_raw / self.GYRO_SCALE) - self.gyro_z_offset

        self.temperature = (temp_raw / 340.0) + 36.53

    def calibrate(self, samples=200):
        """
        Calibrate gyroscope and accelerometer
        Robot must be stationary during calibration

        Args:
            samples: Number of samples to average
        """
        if not self.bus:
            print("Cannot calibrate - no IMU connected")
            return

        print("Calibrating IMU... Keep robot stationary!")

        gyro_x_sum = 0
        gyro_y_sum = 0
        gyro_z_sum = 0
        accel_x_sum = 0
        accel_y_sum = 0
        accel_z_sum = 0

        for i in range(samples):
            self.read_sensors()
            gyro_x_sum += self.gyro_x + self.gyro_x_offset
            gyro_y_sum += self.gyro_y + self.gyro_y_offset
            gyro_z_sum += self.gyro_z + self.gyro_z_offset
            accel_x_sum += self.accel_x + self.accel_x_offset
            accel_y_sum += self.accel_y + self.accel_y_offset
            accel_z_sum += self.accel_z + self.accel_z_offset
            time.sleep(0.01)

        self.gyro_x_offset = gyro_x_sum / samples
        self.gyro_y_offset = gyro_y_sum / samples
        self.gyro_z_offset = gyro_z_sum / samples
        self.accel_x_offset = accel_x_sum / samples
        self.accel_y_offset = accel_y_sum / samples
        self.accel_z_offset = (accel_z_sum / samples) - 1.0  # Gravity compensation

        print(f"Calibration complete!")
        print(f"Gyro offsets: X={self.gyro_x_offset:.3f}, Y={self.gyro_y_offset:.3f}, Z={self.gyro_z_offset:.3f}")
        print(f"Accel offsets: X={self.accel_x_offset:.3f}, Y={self.accel_y_offset:.3f}, Z={self.accel_z_offset:.3f}")

    def update(self):
        """
        Update orientation using complementary filter
        Call this at regular intervals (100Hz recommended)
        """
        # Calculate time delta
        current_time = time.time()
        self.dt = current_time - self.last_update_time
        self.last_update_time = current_time

        # Read sensor data
        self.read_sensors()

        # Calculate angles from accelerometer
        accel_roll = math.atan2(self.accel_y, self.accel_z) * 180.0 / math.pi
        accel_pitch = math.atan2(-self.accel_x, math.sqrt(self.accel_y**2 + self.accel_z**2)) * 180.0 / math.pi

        # Integrate gyroscope data
        gyro_roll = self.roll + self.gyro_x * self.dt
        gyro_pitch = self.pitch + self.gyro_y * self.dt
        gyro_yaw = self.yaw + self.gyro_z * self.dt

        # Complementary filter
        self.roll = self.filter_alpha * gyro_roll + self.beta * accel_roll
        self.pitch = self.filter_alpha * gyro_pitch + self.beta * accel_pitch
        self.yaw = gyro_yaw  # No accelerometer reference for yaw

        # Keep yaw in -180 to 180 range
        if self.yaw > 180:
            self.yaw -= 360
        elif self.yaw < -180:
            self.yaw += 360

    def get_orientation(self):
        """
        Get current orientation

        Returns:
            tuple: (roll, pitch, yaw) in degrees
        """
        return (self.roll, self.pitch, self.yaw)

    def get_acceleration(self):
        """
        Get linear acceleration

        Returns:
            tuple: (accel_x, accel_y, accel_z) in g
        """
        return (self.accel_x, self.accel_y, self.accel_z)

    def get_gyro(self):
        """
        Get angular velocity

        Returns:
            tuple: (gyro_x, gyro_y, gyro_z) in degrees/second
        """
        return (self.gyro_x, self.gyro_y, self.gyro_z)

    def get_temperature(self):
        """Get sensor temperature in Celsius"""
        return self.temperature

    def is_balanced(self, max_tilt=15.0):
        """
        Check if robot is balanced

        Args:
            max_tilt: Maximum allowed tilt in degrees

        Returns:
            bool: True if balanced, False otherwise
        """
        return abs(self.roll) < max_tilt and abs(self.pitch) < max_tilt

    def detect_fall(self, threshold=30.0):
        """
        Detect if robot is falling

        Args:
            threshold: Fall detection threshold in degrees

        Returns:
            bool: True if falling, False otherwise
        """
        return abs(self.roll) > threshold or abs(self.pitch) > threshold

    def get_tilt_magnitude(self):
        """
        Get total tilt magnitude

        Returns:
            float: Tilt magnitude in degrees
        """
        return math.sqrt(self.roll**2 + self.pitch**2)

    def reset_orientation(self):
        """Reset orientation to zero"""
        self.roll = 0.0
        self.pitch = 0.0
        self.yaw = 0.0

    def __str__(self):
        """String representation"""
        return f"Roll: {self.roll:6.2f}° Pitch: {self.pitch:6.2f}° Yaw: {self.yaw:6.2f}°"


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("IMU Sensor Test")
    print("=" * 50)

    # Initialize IMU
    imu = IMUSensor(address=0x68, bus=1, filter_alpha=0.98)

    # Calibrate
    imu.calibrate(samples=200)

    print("\nStarting orientation tracking...")
    print("Press Ctrl+C to stop\n")

    try:
        while True:
            imu.update()

            # Get orientation
            roll, pitch, yaw = imu.get_orientation()

            # Get acceleration
            ax, ay, az = imu.get_acceleration()

            # Get gyro
            gx, gy, gz = imu.get_gyro()

            # Display
            print(f"\rRoll: {roll:7.2f}° | Pitch: {pitch:7.2f}° | Yaw: {yaw:7.2f}° | "
                  f"Temp: {imu.get_temperature():5.1f}°C | "
                  f"Balanced: {'YES' if imu.is_balanced() else 'NO '}", end='')

            time.sleep(0.01)  # 100Hz update rate

    except KeyboardInterrupt:
        print("\n\nTest stopped by user")
