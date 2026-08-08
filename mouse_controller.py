import pyautogui
import time
import numpy as np

class MouseController:
    def __init__(self, smoothing=5, speed_limit_dist=100):
        # Safety: Fail-safe (moving mouse to corner throws exception)
        pyautogui.FAILSAFE = True
        pyautogui.PAUSE = 0  # Minimal pause for faster response

        self.screen_w, self.screen_h = pyautogui.size()
        self.smoothing = smoothing
        self.plocX, self.plocY = 0, 0
        self.clocX, self.clocY = 0, 0
        
        # Debounce for clicks
        self.last_click_time = 0
        self.click_debounce = 0.5 # Seconds
        
        # Speed Limiter (Max pixels per frame)
        self.speed_limit = speed_limit_dist

    def move_to(self, x, y):
        """
        Move mouse with smoothing and speed limiting.
        x, y: Target screen coordinates
        """
        # Ensure coordinates are within screen bounds
        x = np.clip(x, 0, self.screen_w - 1)
        y = np.clip(y, 0, self.screen_h - 1)

        # Smoothing: Interpolate current location towards target
        self.clocX = self.plocX + (x - self.plocX) / self.smoothing
        self.clocY = self.plocY + (y - self.plocY) / self.smoothing

        # Speed Safety Check: Calculate distance to move
        dist = np.hypot(self.clocX - self.plocX, self.clocY - self.plocY)
        if dist > self.speed_limit:
            # If moving too fast, limit the movement
            scale = self.speed_limit / dist
            self.clocX = self.plocX + (self.clocX - self.plocX) * scale
            self.clocY = self.plocY + (self.clocY - self.plocY) * scale

        try:
            pyautogui.moveTo(self.clocX, self.clocY)
            self.plocX, self.plocY = self.clocX, self.clocY
        except pyautogui.FailSafeException:
            print("FailSafe Triggered from MouseController!")
            pass

    def left_click(self):
        """
        Perform a left click with debounce safety.
        """
        curr_time = time.time()
        if curr_time - self.last_click_time > self.click_debounce:
            pyautogui.click()
            self.last_click_time = curr_time
            return True
        return False

    def scroll(self, clicks):
        """
        Scroll the screen.
        clicks: +ve for UP, -ve for DOWN.
        """
        pyautogui.scroll(clicks)
