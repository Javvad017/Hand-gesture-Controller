import cv2
import mediapipe as mp
import time
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from config import *

class HandTracker:
    def __init__(self):
        self.model_path = MODEL_PATH
        
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        # Using VIDEO mode for better tracking with timestamps
        self.running_mode = vision.RunningMode.VIDEO
        
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=MAX_HANDS,
            min_hand_detection_confidence=DETECTION_CONFIDENCE,
            min_hand_presence_confidence=TRACKING_CONFIDENCE,
            running_mode=self.running_mode)
            
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.results = None
        self.start_time = time.time()

    def find_hands(self, img):
        # Convert to RGB
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=imgRGB)
        
        # timestamp in ms
        timestamp_ms = int((time.time() - self.start_time) * 1000)
        
        # Detect (Async-like but synchronous in this wrapper for simplicity)
        self.results = self.detector.detect_for_video(mp_image, timestamp_ms)
        
        return self.results

    def get_landmarks(self, img):
        hands_data = []
        if self.results and self.results.hand_landmarks:
            h, w, c = img.shape
            for i, hand_landmarks in enumerate(self.results.hand_landmarks):
                # Normalized landmarks -> Pixel coordinates
                lm_list = []
                for id, lm in enumerate(hand_landmarks):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lm_list.append([id, cx, cy])
                
                # Get Handedness (Label)
                label = "Right"
                if self.results.handedness and len(self.results.handedness) > i:
                    # MediaPipe assumes mirrored image by default? 
                    # Often "Left" in MP = "Right" in mirrored view. 
                    # We will trust MP label but might need flip later.
                    label = self.results.handedness[i][0].category_name
                
                hands_data.append({'id': i, 'lm_list': lm_list, 'label': label})
        return hands_data
