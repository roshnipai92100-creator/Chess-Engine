# RGB type alias
type RGB = tuple[int, int, int]

# FPS
FPS: int = 60

# Board dimensions
SQUARE_SIZE: int = 64 # Note: Also scales nearly everything else (you can tweak other things)
BOARD_SIZE: int = SQUARE_SIZE * 8

# Window dimensions
WINDOW_WIDTH: int = 12 * SQUARE_SIZE
WINDOW_HEIGHT: int = 8 * SQUARE_SIZE

# Sidebar size
SIDEBAR_SIZE: int = WINDOW_WIDTH - BOARD_SIZE

# Colors
LIGHT_SQUARE: RGB = (235, 236, 208)
DARK_SQUARE: RGB = (115, 149, 82)
LIGHT_HIGHLIGHTED_SQUARE: RGB = (235, 125, 106)
DARK_HIGHLIGHTED_SQUARE: RGB = (211, 108, 80)
ARROW_COLOR: RGB = (238, 168, 25)
SIDEBAR_BACKGROUND: RGB = (186, 202, 68)

# Arrow Customization
ARROW_SCALE: float = 0.9
SHAFT_WIDTH_SCALE: float = 0.28
HEAD_WIDTH_SCALE: float = 0.62
HEAD_LENGTH_SCALE: float = 0.42
START_MARGIN: float = 0.22
END_MARGIN: float = 0.051