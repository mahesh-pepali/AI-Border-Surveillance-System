"""
Vehicle Detector
Extends YOLO detection to identify and track vehicles for border surveillance
Detects: cars, trucks, motorcycles, buses, boats, and other vehicles
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
import cv2

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False


class VehicleDetector:
    """
    YOLOv8-based vehicle detector for border surveillance
    
    Detects multiple vehicle types relevant to border monitoring:
    - Cars, trucks, buses (land vehicles)
    - Motorcycles, bicycles (small vehicles)
    - Boats (if visible in frame - water borders)
    - Airplanes (if visible - rare but possible)
    """
    
    # COCO class IDs for vehicles
    VEHICLE_CLASSES = {
        1: 'bicycle',
        2: 'car',
        3: 'motorcycle',
        5: 'bus',
        7: 'truck',
        8: 'boat',
        4: 'airplane',
        6: 'train'
    }
    
    # Severity mapping for different vehicle types
    VEHICLE_THREAT_LEVELS = {
        'truck': 'high',       # Could carry contraband/people
        'bus': 'high',         # Could carry many people
        'boat': 'critical',    # Water border crossing
        'airplane': 'critical', # Aerial border violation
        'car': 'medium',
        'motorcycle': 'medium',
        'bicycle': 'low',
        'train': 'low'
    }
    
    # Colors for different vehicle types (BGR)
    VEHICLE_COLORS = {
        'car': (255, 165, 0),       # Orange
        'truck': (0, 0, 255),       # Red
        'bus': (0, 0, 200),         # Dark Red
        'motorcycle': (255, 255, 0), # Cyan
        'bicycle': (0, 255, 255),   # Yellow
        'boat': (255, 0, 0),        # Blue
        'airplane': (255, 0, 255),  # Magenta
        'train': (128, 128, 128)    # Gray
    }
    
    def __init__(
        self,
        model_path: str = 'yolov8n.pt',
        confidence_threshold: float = 0.4,
        device: str = 'auto',
        detect_persons: bool = True
    ):
        """
        Initialize vehicle detector
        
        Args:
            model_path: Path to YOLOv8 model
            confidence_threshold: Minimum confidence for detection
            device: Inference device
            detect_persons: Also detect persons along with vehicles
        """
        if not YOLO_AVAILABLE:
            raise ImportError("ultralytics package required. Install: pip install ultralytics")
        
        self.confidence_threshold = confidence_threshold
        self.detect_persons = detect_persons
        
        # Build class list
        self.classes = list(self.VEHICLE_CLASSES.keys())
        if detect_persons:
            self.classes.append(0)  # Add person class
        
        # Load model
        print(f"Loading YOLOv8 for vehicle detection: {model_path}")
        self.model = YOLO(model_path)
        
        if device != 'auto':
            self.model.to(device)
        
        # Statistics
        self.detection_counts = {name: 0 for name in self.VEHICLE_CLASSES.values()}
        if detect_persons:
            self.detection_counts['person'] = 0
        
        print(f"✓ Vehicle detector initialized. Detecting: {list(self.VEHICLE_CLASSES.values())}")
    
    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect vehicles (and optionally persons) in frame
        
        Args:
            frame: BGR image
            
        Returns:
            List of detections with vehicle-specific info
        """
        detections = []
        
        # Run inference
        results = self.model(
            frame,
            conf=self.confidence_threshold,
            classes=self.classes,
            verbose=False
        )
        
        for result in results:
            boxes = result.boxes
            
            if boxes is None:
                continue
            
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = float(box.conf[0].cpu().numpy())
                class_id = int(box.cls[0].cpu().numpy())
                
                # Determine class name
                if class_id == 0:
                    class_name = 'person'
                else:
                    class_name = self.VEHICLE_CLASSES.get(class_id, f'class_{class_id}')
                
                # Calculate center and dimensions
                cx = int((x1 + x2) / 2)
                cy = int((y1 + y2) / 2)
                width = int(x2 - x1)
                height = int(y2 - y1)
                
                # Determine threat level
                threat_level = self.VEHICLE_THREAT_LEVELS.get(class_name, 'low')
                
                # Estimate vehicle size category
                area = width * height
                if area > 50000:
                    size_category = 'large'
                elif area > 20000:
                    size_category = 'medium'
                else:
                    size_category = 'small'
                
                detection = {
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'confidence': confidence,
                    'class_id': class_id,
                    'class_name': class_name,
                    'center': (cx, cy),
                    'width': width,
                    'height': height,
                    'is_vehicle': class_id != 0,
                    'threat_level': threat_level,
                    'size_category': size_category
                }
                
                detections.append(detection)
                
                # Update stats
                if class_name in self.detection_counts:
                    self.detection_counts[class_name] += 1
        
        return detections
    
    def detect_vehicles_only(self, frame: np.ndarray) -> List[Dict]:
        """Detect only vehicles, no persons"""
        all_detections = self.detect(frame)
        return [d for d in all_detections if d['is_vehicle']]
    
    def detect_persons_only(self, frame: np.ndarray) -> List[Dict]:
        """Detect only persons, no vehicles"""
        all_detections = self.detect(frame)
        return [d for d in all_detections if not d['is_vehicle']]
    
    def draw_detections(
        self,
        frame: np.ndarray,
        detections: List[Dict],
        show_labels: bool = True,
        show_threat: bool = True,
        thickness: int = 2
    ) -> np.ndarray:
        """
        Draw vehicle detections with color-coded boxes
        
        Args:
            frame: BGR image
            detections: List of detection dicts
            show_labels: Show class labels
            show_threat: Show threat level indicator
            thickness: Box thickness
            
        Returns:
            Frame with drawn detections
        """
        frame_copy = frame.copy()
        
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            class_name = det['class_name']
            confidence = det['confidence']
            threat_level = det.get('threat_level', 'low')
            
            # Get color for this class
            if class_name == 'person':
                color = (0, 255, 0)  # Green for persons
            else:
                color = self.VEHICLE_COLORS.get(class_name, (255, 255, 255))
            
            # Draw bounding box
            cv2.rectangle(frame_copy, (x1, y1), (x2, y2), color, thickness)
            
            # Draw corner accents for vehicles
            if det['is_vehicle']:
                corner_length = 15
                # Top-left
                cv2.line(frame_copy, (x1, y1), (x1 + corner_length, y1), color, thickness + 1)
                cv2.line(frame_copy, (x1, y1), (x1, y1 + corner_length), color, thickness + 1)
                # Top-right
                cv2.line(frame_copy, (x2, y1), (x2 - corner_length, y1), color, thickness + 1)
                cv2.line(frame_copy, (x2, y1), (x2, y1 + corner_length), color, thickness + 1)
                # Bottom-left
                cv2.line(frame_copy, (x1, y2), (x1 + corner_length, y2), color, thickness + 1)
                cv2.line(frame_copy, (x1, y2), (x1, y2 - corner_length), color, thickness + 1)
                # Bottom-right
                cv2.line(frame_copy, (x2, y2), (x2 - corner_length, y2), color, thickness + 1)
                cv2.line(frame_copy, (x2, y2), (x2, y2 - corner_length), color, thickness + 1)
            
            # Build label
            if show_labels:
                label_parts = [class_name.upper()]
                label_parts.append(f"{confidence:.0%}")
                
                if show_threat and det['is_vehicle']:
                    label_parts.append(f"[{threat_level.upper()}]")
                
                label = ' '.join(label_parts)
                
                # Text background
                (text_w, text_h), baseline = cv2.getTextSize(
                    label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1
                )
                
                cv2.rectangle(
                    frame_copy,
                    (x1, y1 - text_h - 10),
                    (x1 + text_w + 10, y1),
                    color,
                    -1
                )
                
                # Text
                cv2.putText(
                    frame_copy,
                    label,
                    (x1 + 5, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 0, 0),
                    1
                )
            
            # Draw center point
            cv2.circle(frame_copy, det['center'], 4, color, -1)
        
        return frame_copy
    
    def draw_vehicle_summary(
        self,
        frame: np.ndarray,
        detections: List[Dict],
        position: str = 'top_right'
    ) -> np.ndarray:
        """
        Draw summary panel showing vehicle counts
        
        Args:
            frame: BGR image
            detections: Current detections
            position: Panel position ('top_right', 'top_left', 'bottom_right', 'bottom_left')
            
        Returns:
            Frame with summary panel
        """
        frame_copy = frame.copy()
        h, w = frame_copy.shape[:2]
        
        # Count by type
        counts = {}
        for det in detections:
            cls = det['class_name']
            counts[cls] = counts.get(cls, 0) + 1
        
        # Panel dimensions
        panel_width = 180
        panel_height = 30 + len(counts) * 25
        padding = 10
        
        # Position
        if position == 'top_right':
            px, py = w - panel_width - padding, padding
        elif position == 'top_left':
            px, py = padding, padding
        elif position == 'bottom_right':
            px, py = w - panel_width - padding, h - panel_height - padding
        else:
            px, py = padding, h - panel_height - padding
        
        # Draw panel background
        overlay = frame_copy.copy()
        cv2.rectangle(overlay, (px, py), (px + panel_width, py + panel_height), (30, 30, 30), -1)
        cv2.addWeighted(overlay, 0.8, frame_copy, 0.2, 0, frame_copy)
        
        # Title
        cv2.putText(frame_copy, "DETECTIONS", (px + 10, py + 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # List counts
        y_offset = 45
        for cls, count in sorted(counts.items()):
            color = self.VEHICLE_COLORS.get(cls, (255, 255, 255))
            if cls == 'person':
                color = (0, 255, 0)
            
            cv2.rectangle(frame_copy, (px + 10, py + y_offset - 12), 
                         (px + 22, py + y_offset), color, -1)
            cv2.putText(frame_copy, f"{cls}: {count}", (px + 30, py + y_offset),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)
            y_offset += 25
        
        return frame_copy
    
    def get_statistics(self) -> Dict:
        """Get detection statistics"""
        return {
            'total_detections': sum(self.detection_counts.values()),
            'by_class': self.detection_counts.copy(),
            'vehicle_types_detected': [k for k, v in self.detection_counts.items() 
                                       if v > 0 and k != 'person']
        }
    
    def reset_statistics(self):
        """Reset detection counters"""
        for key in self.detection_counts:
            self.detection_counts[key] = 0


class BorderVehicleMonitor:
    """
    High-level vehicle monitoring for border surveillance
    Combines detection with suspicious activity analysis
    """
    
    def __init__(self, detector: VehicleDetector = None):
        """
        Initialize border vehicle monitor
        
        Args:
            detector: VehicleDetector instance (creates one if None)
        """
        self.detector = detector or VehicleDetector()
        self.vehicle_history = {}  # Track vehicles over time
        self.suspicious_vehicles = set()
        self.alerts = []
    
    def analyze_frame(self, frame: np.ndarray) -> Dict:
        """
        Analyze frame for suspicious vehicle activity
        
        Returns analysis with:
        - detections: All vehicle/person detections
        - suspicious: List of suspicious activities
        - alerts: New alerts generated
        """
        detections = self.detector.detect(frame)
        
        suspicious = []
        new_alerts = []
        
        for det in detections:
            if not det['is_vehicle']:
                continue
            
            # Check for high-threat vehicles
            if det['threat_level'] in ['critical', 'high']:
                suspicious.append({
                    'type': 'high_threat_vehicle',
                    'vehicle_type': det['class_name'],
                    'confidence': det['confidence'],
                    'description': f"High-threat vehicle detected: {det['class_name'].upper()}"
                })
                
                # Generate alert for critical threats
                if det['threat_level'] == 'critical':
                    new_alerts.append({
                        'type': 'vehicle_alert',
                        'severity': 'critical',
                        'vehicle_type': det['class_name'],
                        'confidence': det['confidence'],
                        'bbox': det['bbox'],
                        'description': f"CRITICAL: {det['class_name'].upper()} detected at border"
                    })
        
        self.alerts.extend(new_alerts)
        
        return {
            'detections': detections,
            'suspicious': suspicious,
            'alerts': new_alerts,
            'vehicle_count': len([d for d in detections if d['is_vehicle']]),
            'person_count': len([d for d in detections if not d['is_vehicle']])
        }


# Export classes
__all__ = ['VehicleDetector', 'BorderVehicleMonitor', 'YOLO_AVAILABLE']
