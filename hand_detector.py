import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import math
import numpy as np

class HandDetector:
    def __init__(self, mode=False, maxHands=1, detectionCon=0.7, trackCon=0.5):
        # Note: 'mode' and 'trackCon' are less directly map-able in the new API simplify
        self.maxHands = maxHands
        self.detectionCon = detectionCon
        
        # Load the model
        model_path = 'hand_landmarker.task'
        
        base_options = python.BaseOptions(model_asset_path=model_path)
        # Using IMAGE mode for simplicity. 
        # For higher FPS, VIDEO mode is better but requires timestamps.
        self.running_mode = vision.RunningMode.IMAGE
        
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=self.maxHands,
            min_hand_detection_confidence=self.detectionCon,
            min_hand_presence_confidence=self.detectionCon,
            running_mode=self.running_mode)
            
        self.detector = vision.HandLandmarker.create_from_options(options)
        
        self.tipIds = [4, 8, 12, 16, 20]
        self.lmList = []
        self.results = None

    def findHands(self, img, draw=True):
        # Convert to MediaPipe Image
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=imgRGB)
        
        # Detect
        self.results = self.detector.detect(mp_image)
        
        if self.results.hand_landmarks:
            if draw:
                # We need to manually draw since mpDraw might also be missing or different
                # But let's try to use drawing_utils if available, otherwise manual
                for hand_landmarks in self.results.hand_landmarks:
                    # hand_landmarks is a list of NormalizedLandmark
                    # Draw connections
                    h, w, c = img.shape
                    
                    # Define connections (Standard MediaPipe Hand Connections)
                    connections = vision.HandLandmarksConnections.HAND_CONNECTIONS
                    
                    # Draw lines
                    for connection in connections:
                         start_idx = connection.start
                         end_idx = connection.end
                         
                         x1 = int(hand_landmarks[start_idx].x * w)
                         y1 = int(hand_landmarks[start_idx].y * h)
                         x2 = int(hand_landmarks[end_idx].x * w)
                         y2 = int(hand_landmarks[end_idx].y * h)
                         
                         cv2.line(img, (x1, y1), (x2, y2), (255, 255, 255), 2)

                    # Draw points
                    for lm in hand_landmarks:
                        cx, cy = int(lm.x * w), int(lm.y * h)
                        cv2.circle(img, (cx, cy), 5, (0, 0, 255), cv2.FILLED)
                        
        return img

    def findPosition(self, img, handNo=0, draw=True):
        self.lmList = []
        if self.results and self.results.hand_landmarks:
             if len(self.results.hand_landmarks) > handNo:
                myHand = self.results.hand_landmarks[handNo]
                h, w, c = img.shape
                for id, lm in enumerate(myHand):
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    self.lmList.append([id, cx, cy])
                    if draw:
                        if id == 8:
                            cv2.circle(img, (cx, cy), 15, (255, 0, 255), cv2.FILLED)
        return self.lmList

    def fingersUp(self):
        fingers = []
        if len(self.lmList) == 0:
            return []

        # Thumb
        # Assuming Right Hand logic (tip x < ip x)
        if self.lmList[self.tipIds[0]][1] < self.lmList[self.tipIds[0] - 1][1]:
            fingers.append(1)
        else:
            fingers.append(0)

        # 4 Fingers
        for id in range(1, 5):
            if self.lmList[self.tipIds[id]][2] < self.lmList[self.tipIds[id] - 2][2]:
                fingers.append(1)
            else:
                fingers.append(0)
        return fingers

    def getDistance(self, p1, p2, img, draw=True, r=15, t=3):
        x1, y1 = self.lmList[p1][1], self.lmList[p1][2]
        x2, y2 = self.lmList[p2][1], self.lmList[p2][2]
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        length = math.hypot(x2 - x1, y2 - y1)

        if draw:
            cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), t)
            cv2.circle(img, (x1, y1), r, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (x2, y2), r, (255, 0, 255), cv2.FILLED)
            cv2.circle(img, (cx, cy), r, (0, 0, 255), cv2.FILLED)

        return length, img, [x1, y1, x2, y2, cx, cy]
