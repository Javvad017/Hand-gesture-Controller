import math
import time
from enum import Enum
from config import *

class GestureState(Enum):
    IDLE = 0
    TRACKING = 1
    CLICK_READY = 2
    CLICKING = 3
    DRAGGING = 4
    SCROLLING = 5
    LOCKED = 6

class GestureEngine:
    def __init__(self):
        self.state = GestureState.IDLE
        self.last_state_change = 0
        self.cooldown = 0.2
        self.scroll_mode_start_y = 0

    def calculate_distance(self, p1, p2):
        x1, y1 = p1[1], p1[2]
        x2, y2 = p2[1], p2[2]
        return math.hypot(x2 - x1, y2 - y1)

    def process_hand(self, hand_data, screen_h):
        """
        Analyze hand landmarks and return (State, ActionData)
        ActionData format: {'x': int, 'y': int, 'scroll_dy': int, ...}
        """
        lm_list = hand_data['lm_list']
        
        # Key Landmarks
        index_tip = lm_list[8]
        middle_tip = lm_list[12]
        thumb_tip = lm_list[4]
        wrist = lm_list[0]
        
        # Distances
        dist_idx_mid = self.calculate_distance(index_tip, middle_tip)
        dist_thumb_idx = self.calculate_distance(thumb_tip, index_tip)
        
        # Fingers Up Logic (Simplified)
        # Tip y < PIP y (Point 6 for index, 10 for middle)
        index_up = index_tip[2] < lm_list[6][2]
        middle_up = middle_tip[2] < lm_list[10][2]
        ring_up = lm_list[16][2] < lm_list[14][2]
        pinky_up = lm_list[20][2] < lm_list[18][2]
        
        # FIST Detection (Analysis of all fingers down)
        all_fingers_down = not (index_up or middle_up or ring_up or pinky_up)
        
        current_time = time.time()

        # STATE MACHINE TRANSITIONS
        
        # 1. LOCK / STOP (Fist)
        if all_fingers_down:
            if self.state != GestureState.LOCKED:
                self.state = GestureState.LOCKED
                self.last_state_change = current_time
            return self.state, {}

        # 2. UNLOCK (Palm Open - All fingers up)
        if self.state == GestureState.LOCKED:
            if index_up and middle_up and ring_up and pinky_up:
                self.state = GestureState.IDLE
            else:
                 return self.state, {}

        # 3. SCROLL MODE (Index + Middle UP and SEPARATED)
        # Check specific region of screen? Or just gesture?
        # Let's verify Separation > Threshold
        if index_up and middle_up and dist_idx_mid > PINCH_THRESHOLD: # Wide "V" sign
             self.state = GestureState.SCROLLING
             # Map Y position to Scroll Speed
             # Center = 0 speed. Top = Up. Bottom = Down.
             # Normalized Y (0 at top, 1 at bottom)
             y_norm = index_tip[2] / screen_h 
             scroll_dy = 0
             if y_norm < 0.3: scroll_dy = SCROLL_SPEED 
             elif y_norm > 0.7: scroll_dy = -SCROLL_SPEED
             
             return self.state, {'scroll_dy': scroll_dy}
        
        # 4. CLICK / DRAG (Index + Middle UP and CLOSED)
        elif index_up and middle_up and dist_idx_mid < CLICK_THRESHOLD:
            # If we were tracking, now we click/drag
            if self.state != GestureState.DRAGGING:
                 self.state = GestureState.CLICKING 
            
            # For this simple v2, let's say "Clicking" is just holding the click down (Drag)
            # Refinement: We could differentiate Click vs Drag, but "Mouse Down" covers both.
            return self.state, {'x': index_tip[1], 'y': index_tip[2]}

        # 5. TRACKING (Only Index UP)
        elif index_up and not middle_up:
            self.state = GestureState.TRACKING
            return self.state, {'x': index_tip[1], 'y': index_tip[2]}

        # Default to IDLE
        else:
            self.state = GestureState.IDLE
            return self.state, {}
