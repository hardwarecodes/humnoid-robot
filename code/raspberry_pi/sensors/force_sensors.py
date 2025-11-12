"""
Force Sensitive Resistor (FSR) Sensor Module
Reads force sensors on feet for balance and ZMP calculation
"""

import time
import numpy as np

try:
    import serial
    SERIAL_AVAILABLE = True
except ImportError:
    print("Warning: Serial library not available")
    SERIAL_AVAILABLE = False


class ForceSensorArray:
    """
    Manage force sensors on robot feet
    8 sensors total: 4 on left foot, 4 on right foot
    """

    def __init__(self, arduino_port='/dev/ttyACM0', baudrate=115200):
        """
        Initialize force sensor array

        Args:
            arduino_port: Serial port for Arduino connection
            baudrate: Serial communication speed
        """
        self.arduino = None

        # Sensor readings (in arbitrary units 0-1023)
        self.left_foot = {
            'toe_left': 0,
            'toe_right': 0,
            'heel_left': 0,
            'heel_right': 0
        }

        self.right_foot = {
            'toe_left': 0,
            'toe_right': 0,
            'heel_left': 0,
            'heel_right': 0
        }

        # Calibration values
        self.zero_values = {}
        self.max_values = {}

        # Contact thresholds
        self.contact_threshold = 50  # Minimum value to consider as contact

        # Initialize Arduino connection
        if SERIAL_AVAILABLE:
            try:
                self.arduino = serial.Serial(arduino_port, baudrate, timeout=0.1)
                time.sleep(2)  # Wait for Arduino reset
                print(f"Force sensors connected on {arduino_port}")
            except Exception as e:
                print(f"Warning: Could not connect to Arduino: {e}")
                self.arduino = None
        else:
            print("Force sensors running in simulation mode")

    def read_sensors(self):
        """
        Read all force sensors

        Returns:
            dict: Force sensor readings
        """
        if not self.arduino:
            # Simulation mode - return dummy data
            return self._get_simulation_data()

        try:
            # Request FSR data from Arduino
            self.arduino.write(b"FSR\n")
            time.sleep(0.01)

            # Read response
            if self.arduino.in_waiting > 0:
                line = self.arduino.readline().decode('utf-8').strip()

                if line.startswith("FSR:"):
                    values = line[4:].split(',')

                    if len(values) >= 8:
                        # Parse values
                        self.left_foot['toe_left'] = int(values[0])
                        self.left_foot['toe_right'] = int(values[1])
                        self.left_foot['heel_left'] = int(values[2])
                        self.left_foot['heel_right'] = int(values[3])
                        self.right_foot['toe_left'] = int(values[4])
                        self.right_foot['toe_right'] = int(values[5])
                        self.right_foot['heel_left'] = int(values[6])
                        self.right_foot['heel_right'] = int(values[7])

        except Exception as e:
            print(f"Error reading force sensors: {e}")

        return {
            'left': self.left_foot.copy(),
            'right': self.right_foot.copy()
        }

    def _get_simulation_data(self):
        """Generate simulation data for testing"""
        # Simulate standing with equal weight distribution
        base_value = 250

        return {
            'left': {
                'toe_left': base_value,
                'toe_right': base_value,
                'heel_left': base_value,
                'heel_right': base_value
            },
            'right': {
                'toe_left': base_value,
                'toe_right': base_value,
                'heel_left': base_value,
                'heel_right': base_value
            }
        }

    def calibrate_zero(self, samples=50):
        """
        Calibrate zero point (robot lifted off ground)

        Args:
            samples: Number of samples to average
        """
        print("Calibrating zero point... (lift robot off ground)")

        zero_sums = {
            'left': {'toe_left': 0, 'toe_right': 0, 'heel_left': 0, 'heel_right': 0},
            'right': {'toe_left': 0, 'toe_right': 0, 'heel_left': 0, 'heel_right': 0}
        }

        for _ in range(samples):
            data = self.read_sensors()

            for foot in ['left', 'right']:
                for sensor in data[foot]:
                    zero_sums[foot][sensor] += data[foot][sensor]

            time.sleep(0.02)

        # Calculate averages
        for foot in ['left', 'right']:
            for sensor in zero_sums[foot]:
                self.zero_values[f"{foot}_{sensor}"] = zero_sums[foot][sensor] / samples

        print("Zero calibration complete")
        print(f"Zero values: {self.zero_values}")

    def calibrate_max(self, samples=50):
        """
        Calibrate maximum force (robot standing normally)

        Args:
            samples: Number of samples to average
        """
        print("Calibrating maximum force... (robot standing)")

        max_sums = {
            'left': {'toe_left': 0, 'toe_right': 0, 'heel_left': 0, 'heel_right': 0},
            'right': {'toe_left': 0, 'toe_right': 0, 'heel_left': 0, 'heel_right': 0}
        }

        for _ in range(samples):
            data = self.read_sensors()

            for foot in ['left', 'right']:
                for sensor in data[foot]:
                    max_sums[foot][sensor] += data[foot][sensor]

            time.sleep(0.02)

        # Calculate averages
        for foot in ['left', 'right']:
            for sensor in max_sums[foot]:
                self.max_values[f"{foot}_{sensor}"] = max_sums[foot][sensor] / samples

        print("Maximum calibration complete")
        print(f"Max values: {self.max_values}")

    def get_normalized_forces(self):
        """
        Get force readings normalized to 0-1 range

        Returns:
            dict: Normalized force values
        """
        raw_data = self.read_sensors()
        normalized = {'left': {}, 'right': {}}

        for foot in ['left', 'right']:
            for sensor in raw_data[foot]:
                key = f"{foot}_{sensor}"

                # Get calibration values
                zero = self.zero_values.get(key, 0)
                max_val = self.max_values.get(key, 1023)

                # Normalize
                raw = raw_data[foot][sensor]
                norm = (raw - zero) / (max_val - zero) if (max_val - zero) > 0 else 0
                norm = max(0, min(1, norm))  # Clamp to 0-1

                normalized[foot][sensor] = norm

        return normalized

    def get_total_force(self, foot='both'):
        """
        Get total force on one or both feet

        Args:
            foot: 'left', 'right', or 'both'

        Returns:
            float or dict: Total force value(s)
        """
        data = self.read_sensors()

        if foot == 'both':
            left_total = sum(data['left'].values())
            right_total = sum(data['right'].values())
            return {'left': left_total, 'right': right_total, 'total': left_total + right_total}
        elif foot == 'left':
            return sum(data['left'].values())
        elif foot == 'right':
            return sum(data['right'].values())

    def is_foot_on_ground(self, foot):
        """
        Check if foot is on ground

        Args:
            foot: 'left' or 'right'

        Returns:
            bool: True if foot is on ground
        """
        total = self.get_total_force(foot)
        return total > self.contact_threshold * 4  # 4 sensors

    def get_weight_distribution(self):
        """
        Get weight distribution between feet

        Returns:
            dict: Weight percentages
        """
        forces = self.get_total_force('both')

        if forces['total'] == 0:
            return {'left': 0, 'right': 0}

        left_percent = (forces['left'] / forces['total']) * 100
        right_percent = (forces['right'] / forces['total']) * 100

        return {'left': left_percent, 'right': right_percent}

    def get_cop_position(self, foot):
        """
        Get Center of Pressure position on one foot

        Args:
            foot: 'left' or 'right'

        Returns:
            tuple: (x, y) COP position in meters from foot center
        """
        data = self.read_sensors()[foot]

        # Force values
        f_tl = data['toe_left']
        f_tr = data['toe_right']
        f_hl = data['heel_left']
        f_hr = data['heel_right']

        total_force = f_tl + f_tr + f_hl + f_hr

        if total_force == 0:
            return (0, 0)

        # Sensor positions (relative to foot center)
        # Assuming 20cm x 15cm foot
        pos_tl = np.array([0.067, 0.0375])   # Front-left
        pos_tr = np.array([0.067, -0.0375])  # Front-right
        pos_hl = np.array([-0.067, 0.0375])  # Rear-left
        pos_hr = np.array([-0.067, -0.0375]) # Rear-right

        # Calculate COP
        cop_x = (f_tl * pos_tl[0] + f_tr * pos_tr[0] + f_hl * pos_hl[0] + f_hr * pos_hr[0]) / total_force
        cop_y = (f_tl * pos_tl[1] + f_tr * pos_tr[1] + f_hl * pos_hl[1] + f_hr * pos_hr[1]) / total_force

        return (cop_x, cop_y)

    def __str__(self):
        """String representation"""
        forces = self.get_total_force('both')
        dist = self.get_weight_distribution()

        return (f"Force: L={forces['left']:4.0f} R={forces['right']:4.0f} "
                f"({dist['left']:.0f}% / {dist['right']:.0f}%)")


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("Force Sensor Array Test")
    print("=" * 60)

    # Initialize force sensors
    fsr = ForceSensorArray()

    # Test 1: Read raw sensors
    print("\nTest 1: Reading raw sensors")
    for i in range(10):
        data = fsr.read_sensors()
        print(f"Left foot:  {data['left']}")
        print(f"Right foot: {data['right']}")
        print(fsr)
        print()
        time.sleep(0.5)

    # Test 2: Weight distribution
    print("\nTest 2: Weight distribution")
    dist = fsr.get_weight_distribution()
    print(f"Left: {dist['left']:.1f}%, Right: {dist['right']:.1f}%")

    # Test 3: Center of Pressure
    print("\nTest 3: Center of Pressure")
    for foot in ['left', 'right']:
        cop = fsr.get_cop_position(foot)
        print(f"{foot.capitalize()} foot COP: ({cop[0]:.3f}, {cop[1]:.3f}) meters")

    # Test 4: Foot contact detection
    print("\nTest 4: Foot contact")
    print(f"Left foot on ground: {fsr.is_foot_on_ground('left')}")
    print(f"Right foot on ground: {fsr.is_foot_on_ground('right')}")

    print("\n" + "=" * 60)
    print("Test complete!")
