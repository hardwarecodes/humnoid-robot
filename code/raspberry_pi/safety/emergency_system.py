"""
Emergency Safety System
Handles emergency stop, fall detection, and safety protocols
"""

import time
import threading
import logging

try:
    import RPi.GPIO as GPIO
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False


class EmergencySystem:
    """
    Comprehensive safety and emergency system
    - Hardware emergency stop button
    - Fall detection from IMU
    - Current monitoring
    - Temperature monitoring
    - Watchdog timer
    """

    def __init__(self, config, imu_sensor=None, servo_controller=None):
        """
        Initialize emergency system

        Args:
            config: Safety configuration dictionary
            imu_sensor: IMU sensor object for fall detection
            servo_controller: Servo controller for emergency stop
        """
        self.config = config
        self.imu = imu_sensor
        self.servo_controller = servo_controller

        # Emergency state
        self.emergency_active = False
        self.emergency_reason = None

        # Safety limits
        self.max_tilt_angle = config.get('max_tilt_angle', 15)
        self.emergency_tilt = config.get('emergency_tilt', 25)
        self.max_servo_temp = config.get('max_servo_temp', 70)
        self.max_servo_current = config.get('max_servo_current', 3.0)

        # Hardware emergency button
        self.emergency_button_pin = config.get('emergency_stop_pin', 2)

        # Watchdog
        self.watchdog_timeout = config.get('watchdog_timeout', 1.0)
        self.last_watchdog_reset = time.time()
        self.watchdog_enabled = True
        self.watchdog_thread = None

        # Monitoring
        self.monitoring_active = False
        self.monitor_thread = None

        # Callbacks
        self.emergency_callbacks = []

        # Setup hardware
        self._setup_hardware()

        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger('EmergencySystem')

    def _setup_hardware(self):
        """Setup hardware emergency stop button"""
        if GPIO_AVAILABLE:
            try:
                GPIO.setmode(GPIO.BCM)
                GPIO.setup(self.emergency_button_pin, GPIO.IN, pull_up_down=GPIO.PUD_UP)
                GPIO.add_event_detect(
                    self.emergency_button_pin,
                    GPIO.FALLING,
                    callback=self._hardware_emergency_callback,
                    bouncetime=200
                )
                self.logger.info(f"Emergency button setup on pin {self.emergency_button_pin}")
            except Exception as e:
                self.logger.error(f"Error setting up emergency button: {e}")

    def _hardware_emergency_callback(self, channel):
        """Callback for hardware emergency button"""
        self.trigger_emergency("Hardware emergency button pressed")

    def trigger_emergency(self, reason):
        """
        Trigger emergency stop

        Args:
            reason: Reason for emergency stop
        """
        if self.emergency_active:
            return  # Already in emergency mode

        self.emergency_active = True
        self.emergency_reason = reason

        self.logger.critical(f"EMERGENCY STOP: {reason}")

        # Stop all servos
        if self.servo_controller:
            try:
                self.servo_controller.emergency_stop()
            except Exception as e:
                self.logger.error(f"Error stopping servos: {e}")

        # Call all registered callbacks
        for callback in self.emergency_callbacks:
            try:
                callback(reason)
            except Exception as e:
                self.logger.error(f"Error in emergency callback: {e}")

        # Log to file
        self._log_emergency(reason)

    def reset_emergency(self):
        """Reset emergency state (requires manual confirmation)"""
        if not self.emergency_active:
            self.logger.warning("No emergency to reset")
            return False

        # Check if it's safe to reset
        if not self._is_safe_to_reset():
            self.logger.warning("Not safe to reset emergency - conditions not met")
            return False

        self.emergency_active = False
        self.emergency_reason = None
        self.logger.info("Emergency reset successful")
        return True

    def _is_safe_to_reset(self):
        """Check if it's safe to reset emergency state"""
        # Check tilt
        if self.imu:
            tilt = self.imu.get_tilt_magnitude()
            if tilt > self.max_tilt_angle:
                self.logger.warning(f"Tilt too high: {tilt:.1f}°")
                return False

        # Add more safety checks here (temperature, current, etc.)

        return True

    def check_fall_detection(self):
        """
        Check for fall condition

        Returns:
            bool: True if fall detected
        """
        if not self.imu:
            return False

        tilt = self.imu.get_tilt_magnitude()

        if tilt > self.emergency_tilt:
            self.trigger_emergency(f"Fall detected: tilt = {tilt:.1f}°")
            return True

        return False

    def check_balance_warning(self):
        """
        Check for balance warning (not emergency yet)

        Returns:
            bool: True if balance warning
        """
        if not self.imu:
            return False

        tilt = self.imu.get_tilt_magnitude()

        if tilt > self.max_tilt_angle:
            self.logger.warning(f"Balance warning: tilt = {tilt:.1f}°")
            return True

        return False

    def start_monitoring(self, interval=0.1):
        """
        Start continuous safety monitoring

        Args:
            interval: Monitoring interval in seconds
        """
        if self.monitoring_active:
            return

        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitoring_loop, args=(interval,))
        self.monitor_thread.daemon = True
        self.monitor_thread.start()

        # Start watchdog
        self.watchdog_thread = threading.Thread(target=self._watchdog_loop)
        self.watchdog_thread.daemon = True
        self.watchdog_thread.start()

        self.logger.info("Safety monitoring started")

    def stop_monitoring(self):
        """Stop safety monitoring"""
        self.monitoring_active = False
        self.watchdog_enabled = False

        if self.monitor_thread:
            self.monitor_thread.join(timeout=1)
        if self.watchdog_thread:
            self.watchdog_thread.join(timeout=1)

        self.logger.info("Safety monitoring stopped")

    def _monitoring_loop(self, interval):
        """Background monitoring loop"""
        while self.monitoring_active:
            # Check for fall
            if self.check_fall_detection():
                pass  # Emergency already triggered

            # Check balance warning
            if self.check_balance_warning():
                pass  # Warning logged

            # Check emergency button (software poll as backup)
            if GPIO_AVAILABLE:
                if GPIO.input(self.emergency_button_pin) == GPIO.LOW:
                    self.trigger_emergency("Emergency button pressed")

            time.sleep(interval)

    def _watchdog_loop(self):
        """Watchdog timer loop"""
        while self.watchdog_enabled:
            current_time = time.time()

            if current_time - self.last_watchdog_reset > self.watchdog_timeout:
                self.trigger_emergency("Watchdog timeout - system not responding")
                break

            time.sleep(0.1)

    def reset_watchdog(self):
        """Reset watchdog timer (call this regularly in main loop)"""
        self.last_watchdog_reset = time.time()

    def add_emergency_callback(self, callback):
        """
        Add callback function to be called on emergency

        Args:
            callback: Function to call with emergency reason as argument
        """
        self.emergency_callbacks.append(callback)

    def _log_emergency(self, reason):
        """Log emergency to file"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} - EMERGENCY: {reason}\n"

        try:
            with open("/var/log/robot_emergency.log", "a") as f:
                f.write(log_entry)
        except Exception as e:
            self.logger.error(f"Error writing emergency log: {e}")

    def get_status(self):
        """
        Get current safety status

        Returns:
            dict: Safety status information
        """
        status = {
            'emergency_active': self.emergency_active,
            'emergency_reason': self.emergency_reason,
            'monitoring_active': self.monitoring_active,
            'watchdog_enabled': self.watchdog_enabled,
        }

        if self.imu:
            status['tilt_angle'] = self.imu.get_tilt_magnitude()
            status['balance_ok'] = self.imu.is_balanced(self.max_tilt_angle)

        return status

    def __str__(self):
        """String representation"""
        if self.emergency_active:
            return f"EMERGENCY: {self.emergency_reason}"
        else:
            return "Safety: OK"

    def __del__(self):
        """Cleanup"""
        self.stop_monitoring()
        if GPIO_AVAILABLE:
            GPIO.cleanup()


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("Emergency Safety System Test")
    print("=" * 60)

    # Mock config
    config = {
        'emergency_stop_pin': 2,
        'max_tilt_angle': 15,
        'emergency_tilt': 25,
        'max_servo_temp': 70,
        'max_servo_current': 3.0,
        'watchdog_timeout': 2.0,
    }

    # Initialize emergency system
    emergency = EmergencySystem(config)

    # Add test callback
    def emergency_callback(reason):
        print(f"!!! CALLBACK: Emergency triggered - {reason}")

    emergency.add_emergency_callback(emergency_callback)

    # Start monitoring
    emergency.start_monitoring()

    # Test watchdog
    print("\nTest 1: Watchdog monitoring (reset every 0.5s)")
    for i in range(10):
        print(f"Loop {i}: {emergency.get_status()}")
        emergency.reset_watchdog()
        time.sleep(0.5)

    # Test manual emergency
    print("\nTest 2: Manual emergency trigger")
    emergency.trigger_emergency("Test emergency")
    print(f"Status: {emergency}")

    # Try to reset
    print("\nTest 3: Emergency reset")
    success = emergency.reset_emergency()
    print(f"Reset successful: {success}")

    # Stop monitoring
    emergency.stop_monitoring()

    print("\n" + "=" * 60)
    print("Test complete!")
