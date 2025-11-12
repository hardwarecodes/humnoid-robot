"""
Zero Moment Point (ZMP) Calculator
Critical for walking stability and balance verification
"""

import numpy as np
import math

class ZMPCalculator:
    """
    Calculate Zero Moment Point for humanoid robot walking
    ZMP must stay inside support polygon for stable walking
    """

    def __init__(self, foot_length=0.20, foot_width=0.15):
        """
        Initialize ZMP calculator

        Args:
            foot_length: Length of foot in meters
            foot_width: Width of foot in meters
        """
        self.foot_length = foot_length
        self.foot_width = foot_width

        # Force sensor positions (relative to foot center)
        self.sensor_positions = {
            'toe_left':   np.array([foot_length/3,  foot_width/4]),
            'toe_right':  np.array([foot_length/3, -foot_width/4]),
            'heel_left':  np.array([-foot_length/3,  foot_width/4]),
            'heel_right': np.array([-foot_length/3, -foot_width/4]),
        }

        # Current ZMP position
        self.zmp_x = 0.0
        self.zmp_y = 0.0

        # Support polygon
        self.support_polygon = []

    def calculate_zmp_from_forces(self, forces):
        """
        Calculate ZMP from force sensor readings

        Args:
            forces: Dictionary of force sensor readings
                   {'toe_left': value, 'toe_right': value, 'heel_left': value, 'heel_right': value}

        Returns:
            tuple: (zmp_x, zmp_y) in meters from foot center
        """
        total_force = 0.0
        weighted_x = 0.0
        weighted_y = 0.0

        for sensor_name, force_value in forces.items():
            if sensor_name in self.sensor_positions:
                total_force += force_value
                pos = self.sensor_positions[sensor_name]
                weighted_x += force_value * pos[0]
                weighted_y += force_value * pos[1]

        if total_force > 0:
            self.zmp_x = weighted_x / total_force
            self.zmp_y = weighted_y / total_force
        else:
            self.zmp_x = 0.0
            self.zmp_y = 0.0

        return (self.zmp_x, self.zmp_y)

    def calculate_zmp_from_dynamics(self, com_position, com_velocity, com_acceleration, height):
        """
        Calculate ZMP from center of mass dynamics

        Formula: ZMP_x = COM_x - (COM_height / g) * COM_acceleration_x

        Args:
            com_position: (x, y) position of center of mass in meters
            com_velocity: (vx, vy) velocity of center of mass in m/s
            com_acceleration: (ax, ay) acceleration in m/s²
            height: Height of COM from ground in meters

        Returns:
            tuple: (zmp_x, zmp_y) in meters
        """
        g = 9.81  # Gravity in m/s²

        zmp_x = com_position[0] - (height / g) * com_acceleration[0]
        zmp_y = com_position[1] - (height / g) * com_acceleration[1]

        self.zmp_x = zmp_x
        self.zmp_y = zmp_y

        return (zmp_x, zmp_y)

    def set_support_polygon(self, stance='both'):
        """
        Define support polygon based on stance

        Args:
            stance: 'left', 'right', or 'both'
        """
        if stance == 'both':
            # Double support - both feet on ground
            # Assuming feet are hip_width apart
            hip_width = 0.12
            self.support_polygon = [
                np.array([-self.foot_length/2, -hip_width/2 - self.foot_width/2]),  # Left foot rear-left
                np.array([self.foot_length/2,  -hip_width/2 - self.foot_width/2]),  # Left foot front-left
                np.array([self.foot_length/2,  -hip_width/2 + self.foot_width/2]),  # Left foot front-right
                np.array([self.foot_length/2,   hip_width/2 + self.foot_width/2]),  # Right foot front-right
                np.array([self.foot_length/2,   hip_width/2 - self.foot_width/2]),  # Right foot front-left
                np.array([-self.foot_length/2,  hip_width/2 - self.foot_width/2]),  # Right foot rear-left
                np.array([-self.foot_length/2,  hip_width/2 + self.foot_width/2]),  # Right foot rear-right
                np.array([-self.foot_length/2, -hip_width/2 + self.foot_width/2]),  # Left foot rear-right
            ]
        elif stance == 'left':
            # Single support - left foot only
            self.support_polygon = [
                np.array([-self.foot_length/2, -self.foot_width/2]),
                np.array([self.foot_length/2,  -self.foot_width/2]),
                np.array([self.foot_length/2,   self.foot_width/2]),
                np.array([-self.foot_length/2,  self.foot_width/2]),
            ]
        elif stance == 'right':
            # Single support - right foot only
            self.support_polygon = [
                np.array([-self.foot_length/2, -self.foot_width/2]),
                np.array([self.foot_length/2,  -self.foot_width/2]),
                np.array([self.foot_length/2,   self.foot_width/2]),
                np.array([-self.foot_length/2,  self.foot_width/2]),
            ]

    def is_stable(self, margin=0.02):
        """
        Check if ZMP is inside support polygon with safety margin

        Args:
            margin: Safety margin in meters from polygon edge

        Returns:
            bool: True if stable, False if unstable
        """
        if not self.support_polygon:
            return False

        # Create ZMP point
        zmp_point = np.array([self.zmp_x, self.zmp_y])

        # Check if point is inside polygon using ray casting algorithm
        inside = self._point_in_polygon(zmp_point, self.support_polygon)

        if not inside:
            return False

        # Check margin - ZMP should not be too close to edge
        min_distance = self._distance_to_polygon_edge(zmp_point, self.support_polygon)
        return min_distance > margin

    def _point_in_polygon(self, point, polygon):
        """
        Check if point is inside polygon using ray casting

        Args:
            point: np.array [x, y]
            polygon: List of np.array vertices

        Returns:
            bool: True if inside
        """
        x, y = point
        n = len(polygon)
        inside = False

        p1x, p1y = polygon[0]
        for i in range(1, n + 1):
            p2x, p2y = polygon[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y

        return inside

    def _distance_to_polygon_edge(self, point, polygon):
        """
        Calculate minimum distance from point to polygon edge

        Args:
            point: np.array [x, y]
            polygon: List of np.array vertices

        Returns:
            float: Minimum distance in meters
        """
        min_dist = float('inf')
        n = len(polygon)

        for i in range(n):
            p1 = polygon[i]
            p2 = polygon[(i + 1) % n]

            # Distance from point to line segment
            dist = self._point_to_segment_distance(point, p1, p2)
            min_dist = min(min_dist, dist)

        return min_dist

    def _point_to_segment_distance(self, point, seg_start, seg_end):
        """
        Calculate distance from point to line segment

        Args:
            point: np.array [x, y]
            seg_start: np.array [x, y]
            seg_end: np.array [x, y]

        Returns:
            float: Distance in meters
        """
        # Vector from segment start to end
        seg_vec = seg_end - seg_start
        seg_length_sq = np.dot(seg_vec, seg_vec)

        if seg_length_sq == 0:
            # Segment is actually a point
            return np.linalg.norm(point - seg_start)

        # Project point onto line
        t = max(0, min(1, np.dot(point - seg_start, seg_vec) / seg_length_sq))
        projection = seg_start + t * seg_vec

        return np.linalg.norm(point - projection)

    def get_stability_margin(self):
        """
        Get current stability margin

        Returns:
            float: Distance from ZMP to nearest edge in meters (negative if outside)
        """
        if not self.support_polygon:
            return 0.0

        zmp_point = np.array([self.zmp_x, self.zmp_y])

        if self._point_in_polygon(zmp_point, self.support_polygon):
            return self._distance_to_polygon_edge(zmp_point, self.support_polygon)
        else:
            return -self._distance_to_polygon_edge(zmp_point, self.support_polygon)

    def get_zmp_position(self):
        """
        Get current ZMP position

        Returns:
            tuple: (x, y) in meters
        """
        return (self.zmp_x, self.zmp_y)

    def __str__(self):
        """String representation"""
        stable = "STABLE" if self.is_stable() else "UNSTABLE"
        margin = self.get_stability_margin()
        return f"ZMP: ({self.zmp_x:.3f}, {self.zmp_y:.3f})m | {stable} | Margin: {margin:.3f}m"


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("ZMP Calculator Test")
    print("=" * 60)

    # Initialize ZMP calculator
    zmp = ZMPCalculator(foot_length=0.20, foot_width=0.15)

    # Test 1: Calculate ZMP from force sensors
    print("\nTest 1: ZMP from Force Sensors")
    print("-" * 60)

    # Simulate force sensor readings (in Newtons or arbitrary units)
    test_cases = [
        {
            'name': 'Balanced standing',
            'forces': {'toe_left': 25, 'toe_right': 25, 'heel_left': 25, 'heel_right': 25}
        },
        {
            'name': 'Leaning forward',
            'forces': {'toe_left': 40, 'toe_right': 40, 'heel_left': 10, 'heel_right': 10}
        },
        {
            'name': 'Leaning backward',
            'forces': {'toe_left': 10, 'toe_right': 10, 'heel_left': 40, 'heel_right': 40}
        },
        {
            'name': 'Leaning left',
            'forces': {'toe_left': 40, 'toe_right': 10, 'heel_left': 40, 'heel_right': 10}
        },
    ]

    for test in test_cases:
        zmp_pos = zmp.calculate_zmp_from_forces(test['forces'])
        zmp.set_support_polygon('both')
        print(f"{test['name']:20s}: ZMP = ({zmp_pos[0]:6.3f}, {zmp_pos[1]:6.3f})m | "
              f"Stable: {zmp.is_stable()}")

    # Test 2: Calculate ZMP from dynamics
    print("\n" + "=" * 60)
    print("Test 2: ZMP from Center of Mass Dynamics")
    print("-" * 60)

    # Simulate COM movement
    com_height = 0.45  # meters
    dynamics_tests = [
        {
            'name': 'Stationary',
            'position': (0.0, 0.0),
            'velocity': (0.0, 0.0),
            'acceleration': (0.0, 0.0)
        },
        {
            'name': 'Walking forward',
            'position': (0.05, 0.0),
            'velocity': (0.2, 0.0),
            'acceleration': (0.5, 0.0)
        },
        {
            'name': 'Turning left',
            'position': (0.0, 0.02),
            'velocity': (0.1, 0.1),
            'acceleration': (0.2, 0.3)
        },
    ]

    for test in dynamics_tests:
        zmp_pos = zmp.calculate_zmp_from_dynamics(
            com_position=test['position'],
            com_velocity=test['velocity'],
            com_acceleration=test['acceleration'],
            height=com_height
        )
        zmp.set_support_polygon('both')
        margin = zmp.get_stability_margin()
        print(f"{test['name']:20s}: ZMP = ({zmp_pos[0]:6.3f}, {zmp_pos[1]:6.3f})m | "
              f"Margin: {margin:6.3f}m | Stable: {zmp.is_stable()}")

    # Test 3: Single support stability
    print("\n" + "=" * 60)
    print("Test 3: Single Support Stance")
    print("-" * 60)

    zmp.calculate_zmp_from_forces({'toe_left': 25, 'toe_right': 25, 'heel_left': 25, 'heel_right': 25})

    for stance in ['left', 'right', 'both']:
        zmp.set_support_polygon(stance)
        print(f"Stance: {stance:6s} | {zmp}")

    print("\n" + "=" * 60)
    print("Test complete!")
