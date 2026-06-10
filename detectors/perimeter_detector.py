"""
Perimeter Breach Detector
Detects when persons or vehicles cross defined boundary lines (fences, borders)
Specifically designed for border surveillance applications
"""

import numpy as np
from typing import Dict, List, Tuple, Optional
import cv2
from datetime import datetime
import time


class PerimeterBreachDetector:
    """
    Detects breaches across defined perimeter lines (borders, fences, boundaries)
    
    Unlike zone intrusion which checks if someone is INSIDE an area,
    this detector specifically monitors LINE CROSSINGS which is critical
    for border surveillance.
    
    Features:
    - Multiple perimeter line definitions
    - Direction-aware detection (crossing from left-to-right, right-to-left, any)
    - Track crossing history per person/vehicle
    - Configurable breach sensitivity
    - Support for both persons and vehicles
    """
    
    def __init__(
        self,
        perimeter_lines: List[Dict] = None,
        crossing_threshold: int = 15,
        cooldown_seconds: float = 30.0,
        min_travel_distance: int = 30
    ):
        """
        Initialize perimeter breach detector
        
        Args:
            perimeter_lines: List of perimeter line configurations
                Each line: {
                    'name': str,
                    'start': (x1, y1),
                    'end': (x2, y2),
                    'direction': 'any' | 'left_to_right' | 'right_to_left' | 'in' | 'out',
                    'severity': 'critical' | 'high' | 'medium' | 'low',
                    'enabled': bool
                }
            crossing_threshold: Pixels tolerance for line crossing detection
            cooldown_seconds: Minimum time between alerts for same object
            min_travel_distance: Minimum pixels an object must travel for valid breach
        """
        self.perimeter_lines = perimeter_lines or []
        self.crossing_threshold = crossing_threshold
        self.cooldown_seconds = cooldown_seconds
        self.min_travel_distance = min_travel_distance
        
        # Track object positions for crossing detection
        self.object_history = {}  # {object_id: {'prev_pos': (x,y), 'initial_pos': (x,y), 'crossed_lines': set()}}
        
        # Track recent breaches to prevent duplicate alerts
        self.recent_breaches = {}  # {f"{line_name}_{object_id}": timestamp}
        
        # Statistics
        self.total_breaches = 0
        self.breaches_by_line = {}
    
    def add_perimeter_line(
        self,
        name: str,
        start: Tuple[int, int],
        end: Tuple[int, int],
        direction: str = 'any',
        severity: str = 'critical',
        enabled: bool = True
    ):
        """
        Add a perimeter line to monitor
        
        Args:
            name: Unique name for this perimeter line
            start: Starting point (x1, y1)
            end: Ending point (x2, y2)
            direction: Crossing direction to detect
                - 'any': Any crossing
                - 'left_to_right': Only detect left-to-right crossings
                - 'right_to_left': Only detect right-to-left crossings
                - 'in': Entering (crossing towards center of frame)
                - 'out': Exiting (crossing away from center of frame)
            severity: Alert severity level
            enabled: Whether this line is active
        """
        self.perimeter_lines.append({
            'name': name,
            'start': start,
            'end': end,
            'direction': direction,
            'severity': severity,
            'enabled': enabled
        })
        self.breaches_by_line[name] = 0
    
    def clear_lines(self):
        """Clear all perimeter lines"""
        self.perimeter_lines.clear()
        self.object_history.clear()
        self.recent_breaches.clear()
        self.breaches_by_line.clear()
    
    def _line_side(self, point: Tuple[int, int], line_start: Tuple[int, int], line_end: Tuple[int, int]) -> float:
        """
        Determine which side of a line a point is on
        
        Returns:
            Positive value if point is on one side, negative if on other side
            Zero if point is on the line
        """
        return (line_end[0] - line_start[0]) * (point[1] - line_start[1]) - \
               (line_end[1] - line_start[1]) * (point[0] - line_start[0])
    
    def _check_line_crossing(
        self,
        prev_pos: Tuple[int, int],
        curr_pos: Tuple[int, int],
        line_start: Tuple[int, int],
        line_end: Tuple[int, int]
    ) -> Tuple[bool, str]:
        """
        Check if movement from prev_pos to curr_pos crosses the line
        
        Returns:
            Tuple of (crossed: bool, direction: str)
        """
        prev_side = self._line_side(prev_pos, line_start, line_end)
        curr_side = self._line_side(curr_pos, line_start, line_end)
        
        # Check if signs are different (crossed the line)
        if prev_side * curr_side < 0:
            # Determine direction
            if prev_side < 0:
                return True, 'left_to_right'
            else:
                return True, 'right_to_left'
        
        return False, ''
    
    def _is_direction_match(self, crossing_direction: str, required_direction: str) -> bool:
        """Check if the crossing direction matches the required direction"""
        if required_direction == 'any':
            return True
        if required_direction == crossing_direction:
            return True
        # Handle 'in'/'out' as aliases
        if required_direction == 'in' and crossing_direction == 'right_to_left':
            return True
        if required_direction == 'out' and crossing_direction == 'left_to_right':
            return True
        return False
    
    def detect(
        self,
        tracked_objects: Dict[int, Dict],
        frame_shape: Tuple[int, int] = None
    ) -> List[Dict]:
        """
        Detect perimeter breaches
        
        Args:
            tracked_objects: Dictionary of tracked objects (persons/vehicles)
                Each: {object_id: {'centroid': (x,y), 'bbox': [...], 'class_name': str, ...}}
            frame_shape: Optional (height, width) for relative positioning
            
        Returns:
            List of breach events
        """
        breaches = []
        current_time = time.time()
        current_ids = set(tracked_objects.keys())
        
        # Clean up old entries
        old_ids = set(self.object_history.keys()) - current_ids
        for old_id in old_ids:
            del self.object_history[old_id]
        
        # Clean up old breach cooldowns
        expired_breaches = [k for k, v in self.recent_breaches.items() 
                          if current_time - v > self.cooldown_seconds]
        for k in expired_breaches:
            del self.recent_breaches[k]
        
        for obj_id, info in tracked_objects.items():
            centroid = info['centroid']
            class_name = info.get('class_name', 'person')
            
            # Initialize history for new objects
            if obj_id not in self.object_history:
                self.object_history[obj_id] = {
                    'prev_pos': centroid,
                    'initial_pos': centroid,
                    'crossed_lines': set(),
                    'frame_count': 0
                }
                continue
            
            prev_pos = self.object_history[obj_id]['prev_pos']
            initial_pos = self.object_history[obj_id].get('initial_pos', prev_pos)
            self.object_history[obj_id]['frame_count'] = self.object_history[obj_id].get('frame_count', 0) + 1
            
            # Calculate total distance traveled from initial position
            dx_total = centroid[0] - initial_pos[0]
            dy_total = centroid[1] - initial_pos[1]
            total_distance = np.sqrt(dx_total**2 + dy_total**2)
            
            # Only check for crossing if object has traveled enough (reduces noise/jitter)
            if total_distance < self.min_travel_distance:
                self.object_history[obj_id]['prev_pos'] = centroid
                continue
            
            # Check each perimeter line
            for line in self.perimeter_lines:
                if not line.get('enabled', True):
                    continue
                
                line_name = line['name']
                line_start = line['start']
                line_end = line['end']
                required_direction = line.get('direction', 'any')
                
                # Check for crossing
                crossed, crossing_direction = self._check_line_crossing(
                    prev_pos, centroid, line_start, line_end
                )
                
                if crossed and self._is_direction_match(crossing_direction, required_direction):
                    breach_key = f"{line_name}_{obj_id}"
                    
                    # Check cooldown
                    if breach_key not in self.recent_breaches:
                        self.recent_breaches[breach_key] = current_time
                        self.total_breaches += 1
                        self.breaches_by_line[line_name] = self.breaches_by_line.get(line_name, 0) + 1
                        
                        # Reset initial position after breach is recorded
                        self.object_history[obj_id]['initial_pos'] = centroid
                        
                        breaches.append({
                            'type': 'perimeter_breach',
                            'line_name': line_name,
                            'object_id': obj_id,
                            'object_class': class_name,
                            'centroid': centroid,
                            'bbox': info.get('bbox', []),
                            'direction': crossing_direction,
                            'confidence': 1.0,
                            'severity': line.get('severity', 'critical'),
                            'description': f"PERIMETER BREACH: {class_name.title()} (ID:{obj_id}) crossed {line_name} ({crossing_direction.replace('_', ' ')})",
                            'timestamp': datetime.now().isoformat()
                        })
            
            # Update position history
            self.object_history[obj_id]['prev_pos'] = centroid
        
        return breaches
    
    def draw_perimeter_lines(
        self,
        frame: np.ndarray,
        line_color: Tuple[int, int, int] = (0, 0, 255),
        breach_color: Tuple[int, int, int] = (0, 0, 255),
        thickness: int = 3,
        show_labels: bool = True,
        show_direction: bool = True
    ) -> np.ndarray:
        """
        Draw perimeter lines on frame
        
        Args:
            frame: BGR image
            line_color: Color for normal lines
            breach_color: Color for lines with recent breaches
            thickness: Line thickness
            show_labels: Show line names
            show_direction: Show direction arrows
            
        Returns:
            Frame with drawn perimeter lines
        """
        frame_copy = frame.copy()
        current_time = time.time()
        
        for line in self.perimeter_lines:
            if not line.get('enabled', True):
                continue
            
            name = line['name']
            start = tuple(line['start'])
            end = tuple(line['end'])
            direction = line.get('direction', 'any')
            
            # Check if this line had recent breach
            has_recent_breach = any(
                k.startswith(f"{name}_") and current_time - v < 5.0
                for k, v in self.recent_breaches.items()
            )
            
            # Choose color based on breach status
            color = breach_color if has_recent_breach else line_color
            
            # Draw the main line
            cv2.line(frame_copy, start, end, color, thickness)
            
            # Draw dashed effect for border look
            self._draw_dashed_line(frame_copy, start, end, (255, 255, 255), 1, dash_length=10)
            
            # Draw direction arrow if applicable
            if show_direction and direction != 'any':
                mid_x = (start[0] + end[0]) // 2
                mid_y = (start[1] + end[1]) // 2
                
                # Calculate perpendicular direction
                dx = end[0] - start[0]
                dy = end[1] - start[1]
                length = np.sqrt(dx**2 + dy**2)
                if length > 0:
                    # Perpendicular unit vector
                    perp_x = -dy / length * 20
                    perp_y = dx / length * 20
                    
                    if direction in ['left_to_right', 'out']:
                        arrow_end = (int(mid_x + perp_x), int(mid_y + perp_y))
                    else:
                        arrow_end = (int(mid_x - perp_x), int(mid_y - perp_y))
                    
                    cv2.arrowedLine(frame_copy, (mid_x, mid_y), arrow_end, color, 2, tipLength=0.5)
            
            # Draw label
            if show_labels:
                label_x = min(start[0], end[0])
                label_y = min(start[1], end[1]) - 10
                
                # Background for text
                label = f"[BORDER] {name}"
                (text_w, text_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
                cv2.rectangle(frame_copy, (label_x - 2, label_y - text_h - 5), 
                            (label_x + text_w + 2, label_y + 2), (0, 0, 0), -1)
                
                cv2.putText(frame_copy, label, (label_x, label_y),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                
                # Show breach count
                breach_count = self.breaches_by_line.get(name, 0)
                if breach_count > 0:
                    count_label = f"Breaches: {breach_count}"
                    cv2.putText(frame_copy, count_label, (label_x, label_y + 15),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
        return frame_copy
    
    def _draw_dashed_line(
        self,
        frame: np.ndarray,
        start: Tuple[int, int],
        end: Tuple[int, int],
        color: Tuple[int, int, int],
        thickness: int,
        dash_length: int = 10
    ):
        """Draw a dashed line"""
        dx = end[0] - start[0]
        dy = end[1] - start[1]
        length = np.sqrt(dx**2 + dy**2)
        
        if length == 0:
            return
        
        num_dashes = int(length / (dash_length * 2))
        
        for i in range(num_dashes):
            t1 = (i * 2 * dash_length) / length
            t2 = ((i * 2 + 1) * dash_length) / length
            
            if t2 > 1:
                t2 = 1
            
            p1 = (int(start[0] + dx * t1), int(start[1] + dy * t1))
            p2 = (int(start[0] + dx * t2), int(start[1] + dy * t2))
            
            cv2.line(frame, p1, p2, color, thickness)
    
    def get_statistics(self) -> Dict:
        """Get breach statistics"""
        return {
            'total_breaches': self.total_breaches,
            'breaches_by_line': self.breaches_by_line.copy(),
            'active_lines': len([l for l in self.perimeter_lines if l.get('enabled', True)]),
            'tracked_objects': len(self.object_history)
        }
    
    def reset(self):
        """Reset detector state"""
        self.object_history.clear()
        self.recent_breaches.clear()
        self.total_breaches = 0
        self.breaches_by_line = {line['name']: 0 for line in self.perimeter_lines}


class FenceLineDetector(PerimeterBreachDetector):
    """
    Specialized detector for fence line monitoring
    Extends PerimeterBreachDetector with fence-specific features
    """
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fence_type = 'standard'  # 'standard', 'electric', 'razor_wire'
    
    def add_fence_line(
        self,
        name: str,
        points: List[Tuple[int, int]],
        fence_type: str = 'standard',
        severity: str = 'critical'
    ):
        """
        Add a multi-segment fence line
        
        Args:
            name: Fence name
            points: List of points defining the fence [(x1,y1), (x2,y2), ...]
            fence_type: Type of fence for visualization
            severity: Alert severity
        """
        for i in range(len(points) - 1):
            segment_name = f"{name}_segment_{i+1}"
            self.add_perimeter_line(
                name=segment_name,
                start=points[i],
                end=points[i+1],
                direction='any',
                severity=severity,
                enabled=True
            )
        
        self.fence_type = fence_type


# Export classes
__all__ = ['PerimeterBreachDetector', 'FenceLineDetector']
