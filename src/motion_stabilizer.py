import time
import math

class OneEuroFilter:
    def __init__(self, t0, x0, dx0=0.0, min_cutoff=1.0, beta=0.0, d_cutoff=1.0):
        """
        OneEuroFilter for smoothing jittery signals.
        """
        self.t_prev = t0
        self.x_prev = x0
        self.dx_prev = dx0
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.d_cutoff = d_cutoff

    def smoothing_factor(self, t_e, cutoff):
        r = 2 * math.pi * cutoff * t_e
        return r / (r + 1)

    def exponential_smoothing(self, a, x, x_prev):
        return a * x + (1 - a) * x_prev

    def filter(self, t, x):
        t_e = t - self.t_prev
        
        # Avoid division by zero
        if t_e <= 0:
            return self.x_prev

        # Estimate the filtered derivative of the signal
        a_d = self.smoothing_factor(t_e, self.d_cutoff)
        dx = (x - self.x_prev) / t_e
        dx_hat = self.exponential_smoothing(a_d, dx, self.dx_prev)

        # The cutoff frequency is modified by the derivative
        cutoff = self.min_cutoff + self.beta * abs(dx_hat)
        
        # Filter the signal
        a = self.smoothing_factor(t_e, cutoff)
        x_hat = self.exponential_smoothing(a, x, self.x_prev)

        self.x_prev = x_hat
        self.dx_prev = dx_hat
        self.t_prev = t
        
        return x_hat

class MotionStabilizer:
    def __init__(self, min_cutoff=0.1, beta=1.0):
        self.filters = {} # Map id -> (filter_x, filter_y)
        self.min_cutoff = min_cutoff
        self.beta = beta
        self.start_time = time.time()

    def update(self, point_id, x, y):
        """
        Update the filter for a specific point (e.g. Hand 0 Index Tip).
        Returns filtered (x, y).
        """
        t = time.time() - self.start_time
        
        if point_id not in self.filters:
            # Initialize filters for X and Y
            f_x = OneEuroFilter(t, x, min_cutoff=self.min_cutoff, beta=self.beta)
            f_y = OneEuroFilter(t, y, min_cutoff=self.min_cutoff, beta=self.beta)
            self.filters[point_id] = (f_x, f_y)
            return x, y
        else:
            f_x, f_y = self.filters[point_id]
            x_smooth = f_x.filter(t, x)
            y_smooth = f_y.filter(t, y)
            return x_smooth, y_smooth
