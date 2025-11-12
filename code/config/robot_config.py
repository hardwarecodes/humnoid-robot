"""
Robot Configuration File
3-Feet Humanoid Robot - Complete Parameters
"""

# ============================================================================
# PHYSICAL DIMENSIONS
# ============================================================================
ROBOT_HEIGHT = 0.914  # meters (3 feet)
ROBOT_WEIGHT = 10.0   # kg
ARM_SPAN = 0.76       # meters
CHEST_WIDTH = 0.25    # meters

# ============================================================================
# JOINT CONFIGURATIONS (Degrees of Freedom)
# ============================================================================

# Each joint has: [servo_pin, min_angle, max_angle, center_angle, max_torque_kg_cm]

JOINTS = {
    # LEFT LEG (6 DOF)
    'left_hip_yaw':     {'pin': 0,  'min': -45, 'max': 45,  'center': 0,   'torque': 35},
    'left_hip_pitch':   {'pin': 1,  'min': -30, 'max': 90,  'center': 0,   'torque': 35},
    'left_hip_roll':    {'pin': 2,  'min': -20, 'max': 20,  'center': 0,   'torque': 20},
    'left_knee':        {'pin': 3,  'min': 0,   'max': 150, 'center': 0,   'torque': 35},
    'left_ankle_pitch': {'pin': 4,  'min': -30, 'max': 30,  'center': 0,   'torque': 20},
    'left_ankle_roll':  {'pin': 5,  'min': -15, 'max': 15,  'center': 0,   'torque': 15},

    # RIGHT LEG (6 DOF)
    'right_hip_yaw':     {'pin': 6,  'min': -45, 'max': 45,  'center': 0,   'torque': 35},
    'right_hip_pitch':   {'pin': 7,  'min': -30, 'max': 90,  'center': 0,   'torque': 35},
    'right_hip_roll':    {'pin': 8,  'min': -20, 'max': 20,  'center': 0,   'torque': 20},
    'right_knee':        {'pin': 9,  'min': 0,   'max': 150, 'center': 0,   'torque': 35},
    'right_ankle_pitch': {'pin': 10, 'min': -30, 'max': 30,  'center': 0,   'torque': 20},
    'right_ankle_roll':  {'pin': 11, 'min': -15, 'max': 15,  'center': 0,   'torque': 15},

    # WAIST (1 DOF)
    'waist_yaw': {'pin': 12, 'min': -90, 'max': 90, 'center': 0, 'torque': 25},

    # LEFT ARM (6 DOF)
    'left_shoulder_pitch': {'pin': 13, 'min': -90, 'max': 90,  'center': 0, 'torque': 20},
    'left_shoulder_roll':  {'pin': 14, 'min': -90, 'max': 90,  'center': 0, 'torque': 15},
    'left_shoulder_yaw':   {'pin': 15, 'min': -45, 'max': 45,  'center': 0, 'torque': 10},
    'left_elbow':          {'pin': 16, 'min': 0,   'max': 150, 'center': 0, 'torque': 15},
    'left_wrist_pitch':    {'pin': 17, 'min': -45, 'max': 45,  'center': 0, 'torque': 5},
    'left_wrist_roll':     {'pin': 18, 'min': -90, 'max': 90,  'center': 0, 'torque': 5},

    # RIGHT ARM (6 DOF)
    'right_shoulder_pitch': {'pin': 19, 'min': -90, 'max': 90,  'center': 0, 'torque': 20},
    'right_shoulder_roll':  {'pin': 20, 'min': -90, 'max': 90,  'center': 0, 'torque': 15},
    'right_shoulder_yaw':   {'pin': 21, 'min': -45, 'max': 45,  'center': 0, 'torque': 10},
    'right_elbow':          {'pin': 22, 'min': 0,   'max': 150, 'center': 0, 'torque': 15},
    'right_wrist_pitch':    {'pin': 23, 'min': -45, 'max': 45,  'center': 0, 'torque': 5},
    'right_wrist_roll':     {'pin': 24, 'min': -90, 'max': 90,  'center': 0, 'torque': 5},

    # HEAD/NECK (3 DOF)
    'neck_pan':  {'pin': 25, 'min': -90, 'max': 90, 'center': 0, 'torque': 10},
    'neck_tilt': {'pin': 26, 'min': -45, 'max': 45, 'center': 0, 'torque': 10},
    'neck_roll': {'pin': 27, 'min': -30, 'max': 30, 'center': 0, 'torque': 5},
}

# ============================================================================
# LEG GEOMETRY (for inverse kinematics)
# ============================================================================
LEG_GEOMETRY = {
    'hip_width': 0.12,      # meters (distance between hips)
    'thigh_length': 0.20,   # meters
    'shin_length': 0.20,    # meters
    'foot_length': 0.20,    # meters
    'foot_width': 0.15,     # meters
    'hip_height': 0.50,     # meters from ground
}

# ============================================================================
# BALANCE PARAMETERS
# ============================================================================
BALANCE = {
    # PID gains for balance control
    'pid_roll': {'kp': 1.5, 'ki': 0.2, 'kd': 0.1},
    'pid_pitch': {'kp': 1.5, 'ki': 0.2, 'kd': 0.1},

    # IMU configuration
    'imu_update_rate': 100,  # Hz
    'imu_filter_alpha': 0.98,  # Complementary filter

    # Balance thresholds
    'max_tilt_angle': 15,    # degrees
    'emergency_tilt': 25,    # degrees - trigger emergency stop

    # Center of Mass
    'com_height': 0.45,      # meters from ground
    'com_x_offset': 0.0,     # meters
    'com_y_offset': 0.0,     # meters
}

# ============================================================================
# WALKING PARAMETERS
# ============================================================================
WALKING = {
    # Gait parameters
    'step_height': 0.03,        # meters (3cm)
    'step_length': 0.10,        # meters (10cm)
    'step_duration': 2.0,       # seconds per step
    'lateral_sway': 0.04,       # meters (4cm side movement)

    # Walking speeds
    'speed_slow': 0.05,         # m/s
    'speed_normal': 0.15,       # m/s
    'speed_fast': 0.28,         # m/s (0.5-1 km/hr)

    # ZMP (Zero Moment Point) parameters
    'zmp_margin': 0.02,         # meters (safety margin from foot edge)
    'support_polygon_margin': 0.01,  # meters

    # Double support phase
    'double_support_ratio': 0.2,  # 20% of step cycle
}

# ============================================================================
# SENSOR CONFIGURATIONS
# ============================================================================
SENSORS = {
    # IMU (MPU9250)
    'imu': {
        'type': 'MPU9250',
        'i2c_address': 0x68,
        'sample_rate': 100,  # Hz
        'accel_range': 4,    # ±4g
        'gyro_range': 500,   # ±500°/s
    },

    # Force Sensors (FSR - Force Sensitive Resistors)
    'fsr': {
        'left_foot': {
            'toe_left':   {'pin': 'A0', 'threshold': 100},
            'toe_right':  {'pin': 'A1', 'threshold': 100},
            'heel_left':  {'pin': 'A2', 'threshold': 100},
            'heel_right': {'pin': 'A3', 'threshold': 100},
        },
        'right_foot': {
            'toe_left':   {'pin': 'A4', 'threshold': 100},
            'toe_right':  {'pin': 'A5', 'threshold': 100},
            'heel_left':  {'pin': 'A6', 'threshold': 100},
            'heel_right': {'pin': 'A7', 'threshold': 100},
        },
        'max_force_kg': 10,  # Maximum force per sensor
    },

    # Ultrasonic sensors (HC-SR04)
    'ultrasonic': {
        'front':  {'trig': 22, 'echo': 23, 'max_range': 4.0},
        'left':   {'trig': 24, 'echo': 25, 'max_range': 2.0},
        'right':  {'trig': 26, 'echo': 27, 'max_range': 2.0},
        'rear':   {'trig': 28, 'echo': 29, 'max_range': 2.0},
    },

    # Current sensors
    'current_sensors': {
        'left_leg':  {'pin': 'A8',  'max_current': 10.0},
        'right_leg': {'pin': 'A9',  'max_current': 10.0},
        'arms':      {'pin': 'A10', 'max_current': 5.0},
    },

    # Temperature sensors
    'temperature': {
        'left_knee':  {'pin': 'A11'},
        'right_knee': {'pin': 'A12'},
        'main_board': {'pin': 'A13'},
    },
}

# ============================================================================
# CAMERA/VISION CONFIGURATION
# ============================================================================
VISION = {
    'camera': {
        'resolution': (640, 480),
        'fps': 30,
        'device_id': 0,
    },
    'object_detection': {
        'model': 'yolov5s',  # Lightweight for Raspberry Pi
        'confidence_threshold': 0.5,
        'nms_threshold': 0.4,
    },
    'face_recognition': {
        'model': 'haar_cascade',
        'recognition_threshold': 0.6,
    },
}

# ============================================================================
# POWER SYSTEM
# ============================================================================
POWER = {
    'battery': {
        'voltage_nominal': 22.2,    # V (6S LiPo)
        'capacity': 10000,          # mAh
        'cells': 6,
        'voltage_min': 18.0,        # V (3.0V per cell)
        'voltage_max': 25.2,        # V (4.2V per cell)
    },
    'consumption': {
        'standing': 25,    # Watts
        'walking': 70,     # Watts
        'peak': 120,       # Watts
    },
    'low_battery_warning': 19.2,   # V (3.2V per cell)
    'critical_battery': 18.6,      # V (3.1V per cell)
}

# ============================================================================
# COMMUNICATION
# ============================================================================
COMMUNICATION = {
    'wifi': {
        'ssid': 'Humanoid_Robot_AP',
        'password': 'robot@12345',
        'port': 8080,
    },
    'bluetooth': {
        'name': 'Humanoid_Robot',
        'pin': '1234',
    },
    'encryption': {
        'enabled': True,
        'algorithm': 'AES-256',
    },
}

# ============================================================================
# SAFETY LIMITS
# ============================================================================
SAFETY = {
    'emergency_stop_pin': 2,  # Hardware emergency stop button

    # Servo limits
    'max_servo_temp': 70,      # °C
    'warning_servo_temp': 60,  # °C
    'max_servo_current': 3.0,  # A per servo

    # Movement limits
    'max_angular_velocity': 60,  # degrees/second
    'max_acceleration': 30,      # degrees/second²

    # Fall detection
    'fall_threshold_angle': 30,  # degrees
    'fall_detection_enabled': True,

    # Operational zones
    'keep_out_zones': [],  # Will be populated dynamically

    # Watchdog timer
    'watchdog_timeout': 1.0,  # seconds
}

# ============================================================================
# CONTROL MODES
# ============================================================================
MODES = {
    'MANUAL': 0,       # Remote control
    'AUTONOMOUS': 1,   # Self-navigating
    'PATROL': 2,       # Security patrol mode
    'RESEARCH': 3,     # Data collection mode
    'EDUCATION': 4,    # Safe teaching mode
    'EMERGENCY': 5,    # Emergency shutdown mode
}

# Default mode
DEFAULT_MODE = MODES['MANUAL']

# ============================================================================
# LOGGING
# ============================================================================
LOGGING = {
    'enabled': True,
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    'file': '/var/log/humanoid_robot.log',
    'max_file_size': 10 * 1024 * 1024,  # 10 MB
    'backup_count': 5,
}

# ============================================================================
# FILE PATHS
# ============================================================================
PATHS = {
    'data_dir': '/home/pi/robot_data/',
    'models_dir': '/home/pi/robot_models/',
    'calibration_file': '/home/pi/robot_calibration.json',
    'config_file': '/home/pi/robot_config.json',
}

# ============================================================================
# TIMING
# ============================================================================
TIMING = {
    'main_loop_rate': 50,      # Hz
    'balance_loop_rate': 100,  # Hz
    'sensor_read_rate': 100,   # Hz
    'vision_loop_rate': 10,    # Hz
}
