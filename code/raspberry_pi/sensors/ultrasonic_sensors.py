"""
Ultrasonic Sensor Module (HC-SR04)
For obstacle detection and distance measurement
"""

import time
import threading

try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    print("Warning: RPi.GPIO not available. Running in simulation mode.")
    GPIO_AVAILABLE = False


class UltrasonicSensor:
    """
    Single ultrasonic sensor (HC-SR04)
    Measures distance using time-of-flight
    """

    def __init__(self, trig_pin, echo_pin, name="sensor"):
        """
        Initialize ultrasonic sensor

        Args:
            trig_pin: GPIO pin for trigger
            echo_pin: GPIO pin for echo
            name: Sensor name
        """
        self.trig_pin = trig_pin
        self.echo_pin = echo_pin
        self.name = name
        self.distance = 0.0
        self.max_range = 4.0  # meters

        # Speed of sound: 343 m/s at 20°C
        self.sound_speed = 343.0

        if GPIO_AVAILABLE:
            GPIO.setmode(GPIO.BCM)
            GPIO.setup(trig_pin, GPIO.OUT)
            GPIO.setup(echo_pin, GPIO.IN)
            GPIO.output(trig_pin, GPIO.LOW)
            time.sleep(0.1)

    def measure_distance(self):
        """
        Measure distance to obstacle

        Returns:
            float: Distance in meters (or -1 if error)
        """
        if not GPIO_AVAILABLE:
            # Simulation mode
            return 2.0  # Return dummy value

        try:
            # Send trigger pulse
            GPIO.output(self.trig_pin, GPIO.HIGH)
            time.sleep(0.00001)  # 10 microseconds
            GPIO.output(self.trig_pin, GPIO.LOW)

            # Wait for echo
            timeout_start = time.time()
            while GPIO.input(self.echo_pin) == GPIO.LOW:
                pulse_start = time.time()
                if pulse_start - timeout_start > 0.1:  # 100ms timeout
                    return -1

            while GPIO.input(self.echo_pin) == GPIO.HIGH:
                pulse_end = time.time()
                if pulse_end - pulse_start > 0.1:  # 100ms timeout
                    return -1

            # Calculate distance
            pulse_duration = pulse_end - pulse_start
            distance = (pulse_duration * self.sound_speed) / 2.0

            # Validate range
            if 0.02 <= distance <= self.max_range:
                self.distance = distance
                return distance
            else:
                return -1

        except Exception as e:
            print(f"Error measuring distance on {self.name}: {e}")
            return -1

    def is_obstacle_detected(self, threshold=0.5):
        """
        Check if obstacle is within threshold

        Args:
            threshold: Distance threshold in meters

        Returns:
            bool: True if obstacle detected
        """
        dist = self.measure_distance()
        return 0 < dist < threshold

    def __str__(self):
        """String representation"""
        return f"{self.name}: {self.distance:.2f}m"


class UltrasonicSensorArray:
    """
    Manage multiple ultrasonic sensors
    Typically 4 sensors: front, left, right, rear
    """

    def __init__(self, sensor_config):
        """
        Initialize sensor array

        Args:
            sensor_config: Dictionary of sensor configurations
                          {'name': {'trig': pin, 'echo': pin, 'max_range': meters}}
        """
        self.sensors = {}
        self.distances = {}
        self.running = False
        self.update_thread = None

        # Create sensors
        for name, config in sensor_config.items():
            sensor = UltrasonicSensor(
                trig_pin=config['trig'],
                echo_pin=config['echo'],
                name=name
            )
            sensor.max_range = config.get('max_range', 4.0)
            self.sensors[name] = sensor
            self.distances[name] = 0.0

        print(f"Initialized {len(self.sensors)} ultrasonic sensors")

    def read_all_sensors(self):
        """
        Read all sensors once

        Returns:
            dict: Distance readings for all sensors
        """
        for name, sensor in self.sensors.items():
            dist = sensor.measure_distance()
            self.distances[name] = dist if dist > 0 else self.distances.get(name, 0.0)

        return self.distances.copy()

    def start_continuous_reading(self, interval=0.1):
        """
        Start continuous sensor reading in background thread

        Args:
            interval: Reading interval in seconds
        """
        if self.running:
            print("Already running")
            return

        self.running = True
        self.update_thread = threading.Thread(target=self._continuous_read_loop, args=(interval,))
        self.update_thread.daemon = True
        self.update_thread.start()
        print("Started continuous sensor reading")

    def stop_continuous_reading(self):
        """Stop continuous reading"""
        self.running = False
        if self.update_thread:
            self.update_thread.join(timeout=1)
        print("Stopped continuous sensor reading")

    def _continuous_read_loop(self, interval):
        """Background loop for continuous reading"""
        while self.running:
            self.read_all_sensors()
            time.sleep(interval)

    def get_distance(self, sensor_name):
        """
        Get distance from specific sensor

        Args:
            sensor_name: Name of sensor

        Returns:
            float: Distance in meters
        """
        return self.distances.get(sensor_name, -1)

    def is_path_clear(self, direction='front', threshold=0.5):
        """
        Check if path is clear in given direction

        Args:
            direction: 'front', 'left', 'right', 'rear'
            threshold: Minimum safe distance in meters

        Returns:
            bool: True if path is clear
        """
        dist = self.get_distance(direction)
        return dist < 0 or dist > threshold

    def get_nearest_obstacle(self):
        """
        Find nearest obstacle from all sensors

        Returns:
            tuple: (sensor_name, distance) or (None, -1) if no obstacles
        """
        min_dist = float('inf')
        min_sensor = None

        for name, dist in self.distances.items():
            if 0 < dist < min_dist:
                min_dist = dist
                min_sensor = name

        if min_sensor:
            return (min_sensor, min_dist)
        else:
            return (None, -1)

    def get_obstacle_map(self):
        """
        Get a simple obstacle map

        Returns:
            dict: Obstacle presence in each direction
        """
        threshold = 0.5  # meters

        return {
            'front': not self.is_path_clear('front', threshold),
            'left': not self.is_path_clear('left', threshold) if 'left' in self.distances else False,
            'right': not self.is_path_clear('right', threshold) if 'right' in self.distances else False,
            'rear': not self.is_path_clear('rear', threshold) if 'rear' in self.distances else False,
        }

    def get_safe_direction(self):
        """
        Determine safest direction to move

        Returns:
            str: Safest direction ('front', 'left', 'right', 'rear')
        """
        # Find direction with maximum clearance
        max_dist = -1
        safe_dir = None

        for name, dist in self.distances.items():
            if dist > max_dist:
                max_dist = dist
                safe_dir = name

        return safe_dir

    def __str__(self):
        """String representation"""
        lines = ["Ultrasonic Sensors:"]
        for name, dist in sorted(self.distances.items()):
            status = "CLEAR" if dist > 0.5 or dist < 0 else "OBSTACLE"
            lines.append(f"  {name:6s}: {dist:5.2f}m [{status}]")
        return "\n".join(lines)

    def __del__(self):
        """Cleanup"""
        self.stop_continuous_reading()
        if GPIO_AVAILABLE:
            GPIO.cleanup()


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("Ultrasonic Sensor Array Test")
    print("=" * 60)

    # Configure sensors
    sensor_config = {
        'front': {'trig': 22, 'echo': 23, 'max_range': 4.0},
        'left':  {'trig': 24, 'echo': 25, 'max_range': 2.0},
        'right': {'trig': 26, 'echo': 27, 'max_range': 2.0},
        'rear':  {'trig': 28, 'echo': 29, 'max_range': 2.0},
    }

    # Initialize sensor array
    sensors = UltrasonicSensorArray(sensor_config)

    # Test 1: Single reading
    print("\nTest 1: Single sensor reading")
    distances = sensors.read_all_sensors()
    print(sensors)

    # Test 2: Obstacle detection
    print("\n" + "=" * 60)
    print("Test 2: Obstacle detection")
    obstacle_map = sensors.get_obstacle_map()
    print("Obstacle map:")
    for direction, has_obstacle in obstacle_map.items():
        status = "BLOCKED" if has_obstacle else "CLEAR"
        print(f"  {direction:6s}: {status}")

    # Test 3: Nearest obstacle
    print("\n" + "=" * 60)
    print("Test 3: Nearest obstacle")
    nearest = sensors.get_nearest_obstacle()
    if nearest[0]:
        print(f"Nearest obstacle: {nearest[0]} at {nearest[1]:.2f}m")
    else:
        print("No obstacles detected")

    # Test 4: Safe direction
    print("\n" + "=" * 60)
    print("Test 4: Safe direction")
    safe_dir = sensors.get_safe_direction()
    print(f"Safest direction to move: {safe_dir}")

    # Test 5: Continuous reading
    print("\n" + "=" * 60)
    print("Test 5: Continuous reading (5 seconds)")
    sensors.start_continuous_reading(interval=0.2)

    for i in range(10):
        time.sleep(0.5)
        print(f"\r{sensors.distances}", end='')

    sensors.stop_continuous_reading()

    print("\n\n" + "=" * 60)
    print("Test complete!")
