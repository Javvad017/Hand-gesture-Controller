import cv2
import numpy as np
import time
from config import *
from src.gesture_engine import GestureState

class HUDRenderer:
    def __init__(self):
        self.trail_history = {} # id -> list of points
        self.max_trail_len = 20
        self.start_time = time.time()

    def draw_sci_fi_hud(self, img, hands_data, state, action_data):
        h, w, c = img.shape
        overlay = img.copy()
        
        # 1. Dashboard (Top Left)
        self.draw_dashboard(img, state)
        
        # 2. Hand Visuals
        for hand in hands_data:
            lm_list = hand['lm_list']
            
            # Draw Connections (Neon Style)
            self.draw_skeleton(img, lm_list)
            
            # Tips
            for id in [4, 8, 12, 16, 20]:
                cx, cy = lm_list[id][1], lm_list[id][2]
                
                # Active Rings on Index/Thumb/Middle based on state
                color = COLOR_NEON_CYAN
                radius = 8
                
                # Dynamic highlighting
                if state == GestureState.CLICKING and (id == 8 or id == 12):
                    color = COLOR_NEON_GREEN
                    radius = 12
                    cv2.circle(img, (cx, cy), radius + 5, (255, 255, 255), 1) # Ring
                
                if state == GestureState.LOCKED:
                     color = (0, 0, 255) # Red for Locked
                
                cv2.circle(img, (cx, cy), radius, color, cv2.FILLED)
                
                # Trails for Index Finger (Id 8)
                if id == 8:
                    self.update_trail(hand['id'], cx, cy)
                    self.draw_trail(img, hand['id'])

        # 3. Target Reticle (Cursor Position)
        if state in [GestureState.TRACKING, GestureState.CLICKING, GestureState.DRAGGING]:
            if 'x' in action_data:
                # We need to visualize where the *virtual* mouse is, 
                # but typically we only know the hand position here.
                # Let's draw a target lock on the index finger.
                idx_x, idx_y = action_data['x'], action_data['y']
                
                # Crosshair
                cv2.line(img, (int(idx_x)-20, int(idx_y)), (int(idx_x)+20, int(idx_y)), COLOR_NEON_MAGENTA, 2)
                cv2.line(img, (int(idx_x), int(idx_y)-20), (int(idx_x), int(idx_y)+20), COLOR_NEON_MAGENTA, 2)
                cv2.circle(img, (int(idx_x), int(idx_y)), 30, COLOR_NEON_MAGENTA, 2)

        # 4. Scroll Indicator
        if state == GestureState.SCROLLING:
            val = action_data.get('scroll_dy', 0)
            text = "SCROLL UP" if val > 0 else "SCROLL DOWN" if val < 0 else "HOLD CENTER"
            cv2.putText(img, text, (w//2 - 100, h//2), cv2.FONT_HERSHEY_SIMPLEX, 1.5, COLOR_NEON_CYAN, 3)

        # Blend Overlay (Alpha blending for glow effect is expensive in CPU, 
        # so we simulated "Glow" by drawing thick then thin lines or using simple alpha add)
        # Using addWeighted for simple transparency if needed, but direct drawing is faster.
        pass

    def draw_dashboard(self, img, state):
        # Time
        elapsed = int(time.time() - self.start_time)
        mins, secs = divmod(elapsed, 60)
        time_str = f"{mins:02}:{secs:02}"
        
        cv2.putText(img, f"SYS::ONLINE {time_str}", (20, 40), cv2.FONT_HERSHEY_PLAIN, 1.5, COLOR_NEON_CYAN, 1)
        
        # State Monitor
        state_text = f"MODE: {state.name}"
        color = COLOR_NEON_GREEN if state != GestureState.LOCKED else (0, 0, 255)
        cv2.putText(img, state_text, (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

    def draw_skeleton(self, img, lm_list):
        connections = [[0,1],[1,2],[2,3],[3,4],
                       [0,5],[5,6],[6,7],[7,8],
                       [0,9],[9,10],[10,11],[11,12],
                       [0,13],[13,14],[14,15],[15,16],
                       [0,17],[17,18],[18,19],[19,20]]
        
        for p1, p2 in connections:
            x1, y1 = lm_list[p1][1], lm_list[p1][2]
            x2, y2 = lm_list[p2][1], lm_list[p2][2]
            cv2.line(img, (x1, y1), (x2, y2), (255, 255, 255), 1)

    def update_trail(self, id, x, y):
        if id not in self.trail_history:
            self.trail_history[id] = []
        self.trail_history[id].append((x, y))
        if len(self.trail_history[id]) > self.max_trail_len:
            self.trail_history[id].pop(0)

    def draw_trail(self, img, id):
        pts = self.trail_history.get(id, [])
        if len(pts) < 2: return
        
        for i in range(1, len(pts)):
            thickness = int(np.sqrt(i/len(pts)) * 5)
            cv2.line(img, pts[i-1], pts[i], COLOR_NEON_CYAN, thickness)
