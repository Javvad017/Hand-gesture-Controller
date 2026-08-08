import cv2
import time
import numpy as np

# Import Modular Logic

from config import *
from src.hand_tracker import HandTracker
from src.motion_stabilizer import MotionStabilizer
from src.gesture_engine import GestureEngine, GestureState
from src.hud_renderer import HUDRenderer
from src.os_controller import OSController

def main():
    # 1. Initialization
    cap = cv2.VideoCapture(0)
    cap.set(3, CAM_WIDTH)
    cap.set(4, CAM_HEIGHT)
    
    tracker = HandTracker()
    stabilizer = MotionStabilizer(min_cutoff=MIN_CUTOFF, beta=BETA)
    engine = GestureEngine()
    hud = HUDRenderer()
    os_ctrl = OSController()
    
    # Active Control Region (Virtual Box)
    frameR = FRAME_REDUCTION # Padding
    
    print("SCI-FI HAND CONTROL SYSTEM INITIALIZED.")
    print("Mode: ACTIVE")

    while True:
        # 1. Capture
        success, img = cap.read()
        if not success:
            print("Camera error")
            break
            
        img = cv2.flip(img, 1) # Mirror view
        
        # 2. Tracking
        tracker.find_hands(img)
        hands_data = tracker.get_landmarks(img)
        
        # 3. Processing
        state = GestureState.IDLE
        action_data = {}
        
        # We focus on the First Hand for Control (Right Hand usually)
        if hands_data:
            primary_hand = hands_data[0]
            
            # --- STABILIZATION ---
            # Stabilize Index Tip (ID 8) for Cursor Control
            raw_x, raw_y = primary_hand['lm_list'][8][1], primary_hand['lm_list'][8][2]
            smooth_x, smooth_y = stabilizer.update(8, raw_x, raw_y)
            
            # Update the hand data with smooth coordinates for the engine?
            # Actually, Engine uses relative distances, so raw is fine usually.
            # But for OS Control, we use Smooth X/Y.
            
            # --- GESTURE ENGINE ---
            state, raw_action = engine.process_hand(primary_hand, CAM_HEIGHT)
            
            # Merge Smooth Coordinates into Action Data for Moving states
            if state in [GestureState.TRACKING, GestureState.CLICKING, GestureState.DRAGGING]:
                # Coordinate Mapping: Frame -> Screen
                # Map range [frameR, CAM_WIDTH-frameR] -> [0, os_ctrl.screen_w]
                
                # Normalize
                x3 = np.interp(smooth_x, (frameR, CAM_WIDTH - frameR), (0, os_ctrl.screen_w))
                y3 = np.interp(smooth_y, (frameR, CAM_HEIGHT - frameR), (0, os_ctrl.screen_h))
                
                action_data = {'x': x3, 'y': y3}
            
            elif state == GestureState.SCROLLING:
                action_data = raw_action

            # --- OS CONTROL ---
            if state == GestureState.TRACKING:
                os_ctrl.mouse_up() # Ensure not dragging
                os_ctrl.move_mouse(action_data['x'], action_data['y'])
                
            elif state == GestureState.CLICKING:
                # In this engine, "CLICKING" is sustained pinch.
                # Use it for Drag and Drop essentially.
                os_ctrl.move_mouse(action_data['x'], action_data['y'])
                os_ctrl.mouse_down() 
                
            elif state == GestureState.SCROLLING:
                val = action_data.get('scroll_dy', 0)
                if val != 0:
                    os_ctrl.scroll(val)

            elif state == GestureState.IDLE:
                 os_ctrl.mouse_up()
                 
            elif state == GestureState.LOCKED:
                 pass # Do nothing
        
        else:
            # No hands
            state = GestureState.IDLE
            os_ctrl.mouse_up()

        # 4. Rendering
        # Draw Control Box
        # cv2.rectangle(img, (frameR, frameR), (CAM_WIDTH - frameR, CAM_HEIGHT - frameR), (255, 0, 255), 1)
        
        # Render HUD
        # pass 'action_data' which contains SCREEN coordinates for cursor visualization?
        # Ideally HUD shows cursor on CAMERA frame. 
        # But we calculated Screen Coords. 
        # Let's pass the Smooth Camera Coords for visualization of the "Target"
        hud_data = action_data.copy()
        if hands_data:
             # Add the camera-space smooth coordinates for drawing the reticle on the video feed
             # Re-using the smooth_x/y from earlier if they exist
             if 'smooth_x' in locals():
                 hud_data['x'] = smooth_x
                 hud_data['y'] = smooth_y
        
        hud.draw_sci_fi_hud(img, hands_data, state, hud_data)
        
        # 5. Display
        cv2.imshow("Tony Stark Interface v2.0", img)
        
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
