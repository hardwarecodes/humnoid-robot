"""
Gait Generator for Humanoid Robot
Generates walking trajectories for static and dynamic walking
"""

import numpy as np
import math
import time

class GaitGenerator:
    """
    Generate walking gait patterns for humanoid robot
    Supports static walking (slow, stable) and dynamic walking (faster)
    """

    def __init__(self, config):
        """
        Initialize gait generator

        Args:
            config: Configuration dictionary with walking parameters
        """
        # Load configuration
        self.step_height = config.get('step_height', 0.03)  # meters
        self.step_length = config.get('step_length', 0.10)  # meters
        self.step_duration = config.get('step_duration', 2.0)  # seconds
        self.lateral_sway = config.get('lateral_sway', 0.04)  # meters
        self.double_support_ratio = config.get('double_support_ratio', 0.2)

        # Leg geometry
        self.thigh_length = config.get('thigh_length', 0.20)
        self.shin_length = config.get('shin_length', 0.20)
        self.hip_width = config.get('hip_width', 0.12)

        # Current state
        self.phase = 0.0  # Walking phase (0 to 1)
        self.current_foot = 'left'  # Which foot is swinging
        self.step_count = 0
        self.is_walking = False

        # Trajectories
        self.left_foot_position = np.array([0.0, self.hip_width/2, 0.0])
        self.right_foot_position = np.array([0.0, -self.hip_width/2, 0.0])
        self.com_position = np.array([0.0, 0.0, 0.45])  # Center of mass

    def start_walking(self, direction='forward'):
        """
        Start walking

        Args:
            direction: 'forward', 'backward', 'left', 'right'
        """
        self.is_walking = True
        self.phase = 0.0
        self.step_count = 0
        self.current_foot = 'left'
        print(f"Starting walking {direction}")

    def stop_walking(self):
        """Stop walking and return to standing position"""
        self.is_walking = False
        print("Stopping walking")

    def update(self, dt):
        """
        Update walking trajectory

        Args:
            dt: Time step in seconds

        Returns:
            dict: Foot positions and COM position
        """
        if not self.is_walking:
            return self.get_standing_position()

        # Update phase
        self.phase += dt / self.step_duration

        # Check if step is complete
        if self.phase >= 1.0:
            self.phase = 0.0
            self.step_count += 1
            # Switch foot
            self.current_foot = 'right' if self.current_foot == 'left' else 'left'

        # Generate trajectories
        return self._generate_static_walking_trajectory()

    def _generate_static_walking_trajectory(self):
        """
        Generate static walking trajectory (slow, always stable)

        Returns:
            dict: Positions for feet and COM
        """
        phase = self.phase

        # Determine support phase
        if phase < self.double_support_ratio:
            # Double support phase at beginning
            support_phase = 'double'
        elif phase > 1.0 - self.double_support_ratio:
            # Double support phase at end
            support_phase = 'double'
        else:
            # Single support phase
            support_phase = 'single'

        # Calculate swing foot trajectory
        if support_phase == 'single':
            # Normalize phase for swing (0 to 1)
            swing_phase = (phase - self.double_support_ratio) / (1.0 - 2 * self.double_support_ratio)

            # Swing foot follows a trajectory
            if self.current_foot == 'left':
                # Left foot swings
                self.left_foot_position = self._swing_foot_trajectory(swing_phase, 'left')
                # Right foot stays on ground
                # (already at previous position)
            else:
                # Right foot swings
                self.right_foot_position = self._swing_foot_trajectory(swing_phase, 'right')
                # Left foot stays on ground

        # Calculate COM trajectory (shifts to support foot)
        self.com_position = self._com_trajectory(phase)

        return {
            'left_foot': self.left_foot_position.copy(),
            'right_foot': self.right_foot_position.copy(),
            'com': self.com_position.copy(),
            'phase': phase,
            'support': support_phase,
            'swing_foot': self.current_foot
        }

    def _swing_foot_trajectory(self, phase, foot):
        """
        Calculate swing foot trajectory

        Args:
            phase: Normalized swing phase (0 to 1)
            foot: 'left' or 'right'

        Returns:
            np.array: [x, y, z] position
        """
        # Start position (previous step)
        if foot == 'left':
            start_pos = np.array([0.0, self.hip_width/2, 0.0])
            y_offset = self.hip_width/2
        else:
            start_pos = np.array([0.0, -self.hip_width/2, 0.0])
            y_offset = -self.hip_width/2

        # End position (next step)
        end_pos = np.array([self.step_length, y_offset, 0.0])

        # Linear interpolation for x and y
        x = start_pos[0] + phase * (end_pos[0] - start_pos[0])
        y = y_offset

        # Parabolic trajectory for z (height)
        # Maximum height at phase = 0.5
        z = 4 * self.step_height * phase * (1 - phase)

        return np.array([x, y, z])

    def _com_trajectory(self, phase):
        """
        Calculate center of mass trajectory

        Args:
            phase: Walking phase (0 to 1)

        Returns:
            np.array: [x, y, z] position
        """
        # COM moves forward linearly
        x = self.step_length * (self.step_count + phase)

        # COM shifts laterally to support foot
        # Smooth sinusoidal shift
        if self.current_foot == 'left':
            # Left foot swinging, weight on right
            y = -self.lateral_sway * math.cos(phase * math.pi)
        else:
            # Right foot swinging, weight on left
            y = self.lateral_sway * math.cos(phase * math.pi)

        # COM height (slight vertical oscillation)
        z = 0.45 - 0.01 * math.sin(phase * 2 * math.pi)

        return np.array([x, y, z])

    def get_standing_position(self):
        """
        Get standing position (both feet on ground)

        Returns:
            dict: Standing positions
        """
        return {
            'left_foot': np.array([0.0, self.hip_width/2, 0.0]),
            'right_foot': np.array([0.0, -self.hip_width/2, 0.0]),
            'com': np.array([0.0, 0.0, 0.45]),
            'phase': 0.0,
            'support': 'double',
            'swing_foot': None
        }

    def get_joint_angles(self, foot_positions):
        """
        Convert foot positions to joint angles using inverse kinematics

        Args:
            foot_positions: Dict with left_foot, right_foot, com positions

        Returns:
            dict: Joint angles in degrees
        """
        left_foot = foot_positions['left_foot']
        right_foot = foot_positions['right_foot']
        com = foot_positions['com']

        # Calculate left leg joint angles
        left_angles = self._inverse_kinematics(
            target_position=left_foot,
            hip_position=np.array([com[0], self.hip_width/2, com[2]]),
            side='left'
        )

        # Calculate right leg joint angles
        right_angles = self._inverse_kinematics(
            target_position=right_foot,
            hip_position=np.array([com[0], -self.hip_width/2, com[2]]),
            side='right'
        )

        return {
            **left_angles,
            **right_angles
        }

    def _inverse_kinematics(self, target_position, hip_position, side='left'):
        """
        Calculate inverse kinematics for one leg

        Args:
            target_position: Target foot position [x, y, z]
            hip_position: Hip position [x, y, z]
            side: 'left' or 'right'

        Returns:
            dict: Joint angles for one leg
        """
        # Vector from hip to foot
        dx = target_position[0] - hip_position[0]
        dy = target_position[1] - hip_position[1]
        dz = target_position[2] - hip_position[2]

        # Leg length
        leg_extension = math.sqrt(dx**2 + dy**2 + dz**2)

        # Check if reachable
        max_reach = self.thigh_length + self.shin_length
        if leg_extension > max_reach * 0.99:
            leg_extension = max_reach * 0.99  # Limit to 99% to avoid singularity

        # Hip yaw (rotation)
        hip_yaw = math.degrees(math.atan2(dy, dx))

        # Knee angle using law of cosines
        cos_knee = (self.thigh_length**2 + self.shin_length**2 - leg_extension**2) / \
                   (2 * self.thigh_length * self.shin_length)
        cos_knee = max(-1, min(1, cos_knee))  # Clamp to valid range
        knee_angle = 180 - math.degrees(math.acos(cos_knee))

        # Hip pitch
        alpha = math.acos((self.thigh_length**2 + leg_extension**2 - self.shin_length**2) / \
                          (2 * self.thigh_length * leg_extension))
        beta = math.atan2(-dz, math.sqrt(dx**2 + dy**2))
        hip_pitch = math.degrees(alpha + beta)

        # Hip roll (for lateral balance, simplified)
        hip_roll = math.degrees(math.atan2(dy, -dz))

        # Ankle angles (to keep foot flat)
        ankle_pitch = hip_pitch - knee_angle
        ankle_roll = -hip_roll

        prefix = side
        return {
            f'{prefix}_hip_yaw': hip_yaw,
            f'{prefix}_hip_pitch': hip_pitch,
            f'{prefix}_hip_roll': hip_roll,
            f'{prefix}_knee': knee_angle,
            f'{prefix}_ankle_pitch': ankle_pitch,
            f'{prefix}_ankle_roll': ankle_roll
        }

    def turn(self, angle_degrees, direction='left'):
        """
        Add turning to walking

        Args:
            angle_degrees: Total turn angle in degrees
            direction: 'left' or 'right'
        """
        # TODO: Implement turning by modifying foot trajectories
        pass

    def __str__(self):
        """String representation"""
        status = "WALKING" if self.is_walking else "STOPPED"
        return (f"Gait: {status} | Phase: {self.phase:.2f} | "
                f"Step: {self.step_count} | Swing: {self.current_foot}")


class DynamicGait(GaitGenerator):
    """
    Dynamic walking gait (faster, controlled falling forward)
    Inherits from GaitGenerator and overrides trajectory generation
    """

    def __init__(self, config):
        super().__init__(config)
        # Dynamic walking parameters (faster)
        self.step_duration = 1.0  # Faster steps
        self.step_length = 0.15   # Longer steps
        self.double_support_ratio = 0.1  # Less double support time

    def _generate_dynamic_walking_trajectory(self):
        """
        Generate dynamic walking trajectory (faster, less stable)

        Returns:
            dict: Positions for feet and COM
        """
        # Similar to static but with different timing and COM trajectory
        # COM is allowed to be outside support polygon briefly
        # Requires good balance control and faster reactions
        phase = self.phase

        # Swing foot trajectory (same as static but faster)
        if phase > self.double_support_ratio and phase < 1.0 - self.double_support_ratio:
            swing_phase = (phase - self.double_support_ratio) / (1.0 - 2 * self.double_support_ratio)

            if self.current_foot == 'left':
                self.left_foot_position = self._swing_foot_trajectory(swing_phase, 'left')
            else:
                self.right_foot_position = self._swing_foot_trajectory(swing_phase, 'right')

        # COM trajectory with forward momentum
        self.com_position = self._dynamic_com_trajectory(phase)

        return {
            'left_foot': self.left_foot_position.copy(),
            'right_foot': self.right_foot_position.copy(),
            'com': self.com_position.copy(),
            'phase': phase,
            'support': 'single' if phase > 0.1 and phase < 0.9 else 'double',
            'swing_foot': self.current_foot
        }

    def _dynamic_com_trajectory(self, phase):
        """
        Dynamic COM trajectory with forward lean

        Args:
            phase: Walking phase (0 to 1)

        Returns:
            np.array: [x, y, z] position
        """
        # COM ahead of support foot (forward lean)
        x = self.step_length * (self.step_count + phase + 0.1)  # +0.1 for forward lean

        # Lateral shift (similar to static)
        if self.current_foot == 'left':
            y = -self.lateral_sway * math.cos(phase * math.pi)
        else:
            y = self.lateral_sway * math.cos(phase * math.pi)

        # Height oscillation
        z = 0.45 - 0.02 * math.sin(phase * 2 * math.pi)  # Larger oscillation

        return np.array([x, y, z])


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("Gait Generator Test")
    print("=" * 70)

    # Configuration
    config = {
        'step_height': 0.03,
        'step_length': 0.10,
        'step_duration': 2.0,
        'lateral_sway': 0.04,
        'double_support_ratio': 0.2,
        'thigh_length': 0.20,
        'shin_length': 0.20,
        'hip_width': 0.12,
    }

    # Create gait generator
    gait = GaitGenerator(config)

    # Test static walking
    print("\nTest: Static Walking")
    print("-" * 70)

    gait.start_walking('forward')

    dt = 0.1  # 100ms timestep
    for i in range(40):  # Simulate 4 seconds (2 steps)
        trajectory = gait.update(dt)

        if i % 5 == 0:  # Print every 0.5 seconds
            print(f"Time: {i*dt:4.1f}s | Phase: {trajectory['phase']:.2f} | "
                  f"Support: {trajectory['support']:6s} | "
                  f"Swing: {trajectory['swing_foot']:5s} | "
                  f"L_foot_z: {trajectory['left_foot'][2]:.3f}m | "
                  f"R_foot_z: {trajectory['right_foot'][2]:.3f}m")

        # Get joint angles
        if i == 10:
            joint_angles = gait.get_joint_angles(trajectory)
            print(f"\nJoint angles at t={i*dt}s:")
            for joint, angle in sorted(joint_angles.items()):
                print(f"  {joint:20s}: {angle:7.2f}°")

    gait.stop_walking()

    print("\n" + "=" * 70)
    print("Test complete!")
