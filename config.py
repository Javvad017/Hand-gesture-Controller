# System Configuration

# Camera
CAM_WIDTH = 1280
CAM_HEIGHT = 720
FPS = 30

# Hand Tracking
MAX_HANDS = 2
DETECTION_CONFIDENCE = 0.7
TRACKING_CONFIDENCE = 0.5
MODEL_PATH = 'hand_landmarker.task'

# Stabilization (OneEuroFilter / Kalman)
SMOOTHING_FACTOR = 0.5     # Lower = Smoother but higher latency
MIN_CUTOFF = 0.5           # Min cutoff frequency (Hz) - Higher = Less lag for slow movements
BETA = 1.5                 # High speed lag reduction - Higher = Responsive (closely follows fast hand)

# Interaction
CLICK_THRESHOLD = 30       # Distance between fingers for click
PINCH_THRESHOLD = 40       # Distance for pinch
SCROLL_SPEED = 50
FRAME_REDUCTION = 100      # Padding from edges (Lower = Larger Active Area = Lower Sensitivity)

# Visuals (Colors in BGR)
COLOR_NEON_CYAN = (255, 255, 0)
COLOR_NEON_MAGENTA = (255, 0, 255)
COLOR_NEON_GREEN = (0, 255, 0)
COLOR_TEXT = (255, 255, 255)
FONT_SIZE = 1
HUD_PADDING = 20
