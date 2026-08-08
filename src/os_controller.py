import pyautogui
import numpy as np
from config import *

class OSController:
    def __init__(self):
        pyautogui.FAILSAFE = False
        pyautogui.PAUSE = 0
        self.screen_w, self.screen_h = pyautogui.size()

    def move_mouse(self, x_cam, y_cam):
        """
        Map camera coordinates to screen coordinates and move mouse.
        x_cam, y_cam: Coordinates in camera frame (0 to CAM_WIDTH, 0 to CAM_HEIGHT)
        """
        # Linear Interpolation Mapping
        # In main.py we will likely feed Normalized Coordinates to handle Frame Reduction
        
        # Ensure bounds
        screen_x = np.clip(x_cam, 0, self.screen_w)
        screen_y = np.clip(y_cam, 0, self.screen_h)
        
        pyautogui.moveTo(screen_x, screen_y)

    def mouse_down(self):
        pyautogui.mouseDown()
        
    def mouse_up(self):
        pyautogui.mouseUp()
        
    def click(self):
        pyautogui.click()
        
    def scroll(self, amount):
        pyautogui.scroll(amount)
