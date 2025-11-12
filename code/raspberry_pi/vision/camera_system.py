"""
Camera and Vision System
Handles camera capture, object detection, and face recognition
"""

import cv2
import numpy as np
import time
import threading
from collections import deque

class CameraSystem:
    """
    Manages camera and basic vision processing
    Supports USB webcam and Raspberry Pi camera
    """

    def __init__(self, camera_id=0, resolution=(640, 480), fps=30):
        """
        Initialize camera system

        Args:
            camera_id: Camera device ID (0 for default)
            resolution: (width, height) tuple
            fps: Desired frames per second
        """
        self.camera_id = camera_id
        self.resolution = resolution
        self.fps = fps

        # Camera capture object
        self.cap = None
        self.current_frame = None
        self.frame_count = 0

        # Threading for continuous capture
        self.capture_thread = None
        self.running = False
        self.lock = threading.Lock()

        # Performance tracking
        self.fps_actual = 0
        self.frame_times = deque(maxlen=30)

        # Initialize camera
        self._initialize_camera()

    def _initialize_camera(self):
        """Initialize camera capture"""
        try:
            self.cap = cv2.VideoCapture(self.camera_id)

            if not self.cap.isOpened():
                print(f"Warning: Could not open camera {self.camera_id}")
                return False

            # Set resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            self.cap.set(cv2.CAP_PROP_FPS, self.fps)

            # Verify settings
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            actual_fps = int(self.cap.get(cv2.CAP_PROP_FPS))

            print(f"Camera initialized: {actual_width}x{actual_height} @ {actual_fps}fps")
            return True

        except Exception as e:
            print(f"Error initializing camera: {e}")
            return False

    def start_capture(self):
        """Start continuous frame capture in background thread"""
        if self.running:
            print("Capture already running")
            return

        self.running = True
        self.capture_thread = threading.Thread(target=self._capture_loop)
        self.capture_thread.daemon = True
        self.capture_thread.start()
        print("Started continuous capture")

    def stop_capture(self):
        """Stop continuous capture"""
        self.running = False
        if self.capture_thread:
            self.capture_thread.join(timeout=2)
        print("Stopped capture")

    def _capture_loop(self):
        """Background loop for continuous frame capture"""
        while self.running:
            frame_start = time.time()

            ret, frame = self.cap.read()
            if ret:
                with self.lock:
                    self.current_frame = frame.copy()
                    self.frame_count += 1

                # Calculate FPS
                frame_time = time.time() - frame_start
                self.frame_times.append(frame_time)
                if len(self.frame_times) > 0:
                    self.fps_actual = 1.0 / (sum(self.frame_times) / len(self.frame_times))

            time.sleep(1.0 / self.fps)  # Frame rate limiting

    def get_frame(self):
        """
        Get latest captured frame

        Returns:
            numpy.ndarray: Current frame or None
        """
        with self.lock:
            if self.current_frame is not None:
                return self.current_frame.copy()
        return None

    def capture_single_frame(self):
        """
        Capture a single frame (non-continuous mode)

        Returns:
            numpy.ndarray: Captured frame or None
        """
        if not self.cap or not self.cap.isOpened():
            return None

        ret, frame = self.cap.read()
        if ret:
            self.frame_count += 1
            return frame
        return None

    def save_frame(self, filename, frame=None):
        """
        Save frame to file

        Args:
            filename: Output filename
            frame: Frame to save (None for current frame)
        """
        if frame is None:
            frame = self.get_frame()

        if frame is not None:
            cv2.imwrite(filename, frame)
            print(f"Frame saved to {filename}")
        else:
            print("No frame to save")

    def get_fps(self):
        """Get actual FPS"""
        return self.fps_actual

    def release(self):
        """Release camera resources"""
        self.stop_capture()
        if self.cap:
            self.cap.release()
        print("Camera released")

    def __del__(self):
        """Cleanup"""
        self.release()


class ObjectDetector:
    """
    Object detection using pre-trained models
    Supports YOLO, Haar Cascades, etc.
    """

    def __init__(self, method='haar_cascade', confidence_threshold=0.5):
        """
        Initialize object detector

        Args:
            method: Detection method ('haar_cascade', 'yolo', 'hog')
            confidence_threshold: Minimum confidence for detection
        """
        self.method = method
        self.confidence_threshold = confidence_threshold
        self.detector = None

        if method == 'haar_cascade':
            self._init_haar_cascade()
        elif method == 'hog':
            self._init_hog_detector()
        # YOLO initialization would require model files

    def _init_haar_cascade(self):
        """Initialize Haar Cascade detector for faces"""
        try:
            # Load pre-trained face detector
            self.detector = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            print("Haar Cascade face detector initialized")
        except Exception as e:
            print(f"Error loading Haar Cascade: {e}")

    def _init_hog_detector(self):
        """Initialize HOG detector for people"""
        try:
            self.detector = cv2.HOGDescriptor()
            self.detector.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
            print("HOG people detector initialized")
        except Exception as e:
            print(f"Error loading HOG detector: {e}")

    def detect(self, frame):
        """
        Detect objects in frame

        Args:
            frame: Input frame (numpy array)

        Returns:
            list: List of detected objects [(x, y, w, h), ...]
        """
        if self.detector is None:
            return []

        if self.method == 'haar_cascade':
            return self._detect_haar(frame)
        elif self.method == 'hog':
            return self._detect_hog(frame)

        return []

    def _detect_haar(self, frame):
        """Detect using Haar Cascade"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        objects = self.detector.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        return objects.tolist() if len(objects) > 0 else []

    def _detect_hog(self, frame):
        """Detect using HOG"""
        objects, weights = self.detector.detectMultiScale(
            frame,
            winStride=(8, 8),
            padding=(4, 4),
            scale=1.05
        )
        # Filter by confidence
        filtered = []
        for i, (x, y, w, h) in enumerate(objects):
            if weights[i] > self.confidence_threshold:
                filtered.append([x, y, w, h])
        return filtered

    def draw_detections(self, frame, detections, color=(0, 255, 0), thickness=2):
        """
        Draw bounding boxes on frame

        Args:
            frame: Input frame
            detections: List of detections [(x, y, w, h), ...]
            color: Box color (B, G, R)
            thickness: Box line thickness

        Returns:
            numpy.ndarray: Frame with drawn boxes
        """
        output = frame.copy()

        for (x, y, w, h) in detections:
            cv2.rectangle(output, (x, y), (x + w, y + h), color, thickness)
            # Add label
            cv2.putText(output, f"{self.method}", (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        return output


class MotionDetector:
    """
    Detect motion in video feed
    Uses background subtraction
    """

    def __init__(self, threshold=25, min_area=500):
        """
        Initialize motion detector

        Args:
            threshold: Motion detection threshold
            min_area: Minimum area to consider as motion
        """
        self.threshold = threshold
        self.min_area = min_area
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2(
            history=500,
            varThreshold=16,
            detectShadows=True
        )

    def detect_motion(self, frame):
        """
        Detect motion in frame

        Args:
            frame: Input frame

        Returns:
            tuple: (motion_detected: bool, motion_mask, contours)
        """
        # Apply background subtraction
        fg_mask = self.bg_subtractor.apply(frame)

        # Threshold and clean up
        _, thresh = cv2.threshold(fg_mask, self.threshold, 255, cv2.THRESH_BINARY)

        # Morphological operations to remove noise
        kernel = np.ones((3, 3), np.uint8)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_OPEN, kernel)
        thresh = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)

        # Find contours
        contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Filter contours by area
        motion_contours = [c for c in contours if cv2.contourArea(c) > self.min_area]

        motion_detected = len(motion_contours) > 0

        return (motion_detected, thresh, motion_contours)

    def draw_motion(self, frame, contours, color=(0, 0, 255)):
        """Draw motion areas on frame"""
        output = frame.copy()

        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            cv2.rectangle(output, (x, y), (x + w, y + h), color, 2)
            cv2.putText(output, "MOTION", (x, y - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

        return output


# ============================================================================
# TEST CODE
# ============================================================================
if __name__ == "__main__":
    print("Camera and Vision System Test")
    print("=" * 60)

    # Initialize camera
    camera = CameraSystem(camera_id=0, resolution=(640, 480), fps=30)
    camera.start_capture()

    # Initialize object detector
    detector = ObjectDetector(method='haar_cascade')

    # Initialize motion detector
    motion_detector = MotionDetector()

    print("\nPress 'q' to quit")
    print("Press 's' to save frame")
    print("Press '1' for object detection")
    print("Press '2' for motion detection")

    mode = 'normal'

    try:
        while True:
            frame = camera.get_frame()

            if frame is None:
                time.sleep(0.1)
                continue

            display_frame = frame.copy()

            # Process based on mode
            if mode == 'detect':
                detections = detector.detect(frame)
                display_frame = detector.draw_detections(frame, detections)
                cv2.putText(display_frame, f"Detected: {len(detections)}",
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            elif mode == 'motion':
                motion_detected, motion_mask, contours = motion_detector.detect_motion(frame)
                display_frame = motion_detector.draw_motion(frame, contours)
                status = "MOTION DETECTED" if motion_detected else "NO MOTION"
                color = (0, 0, 255) if motion_detected else (0, 255, 0)
                cv2.putText(display_frame, status, (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

            # Show FPS
            fps = camera.get_fps()
            cv2.putText(display_frame, f"FPS: {fps:.1f}", (10, display_frame.shape[0] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            # Display
            cv2.imshow('Robot Vision', display_frame)

            # Handle keyboard
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                filename = f"frame_{int(time.time())}.jpg"
                camera.save_frame(filename, frame)
            elif key == ord('1'):
                mode = 'detect'
                print("Mode: Object Detection")
            elif key == ord('2'):
                mode = 'motion'
                print("Mode: Motion Detection")
            elif key == ord('0'):
                mode = 'normal'
                print("Mode: Normal")

    except KeyboardInterrupt:
        print("\nStopped by user")

    finally:
        camera.release()
        cv2.destroyAllWindows()

    print("\n" + "=" * 60)
    print("Test complete!")
