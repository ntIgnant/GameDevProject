# Global configuration variables for the game

# When this flag is TRUE, it is dev mode
# show all restricted areas and set the secondary enemies to each level to 0 (FOR DEVELOPEMENT)
GLOBAL_DEV_MODE = False # False as default (for user)

# Resolution
RESOLUTIONS = {
    "HD": (1280, 720),
    "FHD": (1920, 1080)
}

CURRENT_RESOLUTION = "HD" # Default Resolution
CURRENT_SCREEN_SIZE = RESOLUTIONS[CURRENT_RESOLUTION]
WIDTH, HEIGHT = CURRENT_SCREEN_SIZE # Resolution aplied in game

def set_resolution(name):
    global CURRENT_RESOLUTION, CURRENT_SCREEN_SIZE, WIDTH, HEIGHT

    CURRENT_RESOLUTION = name
    CURRENT_SCREEN_SIZE = RESOLUTIONS[CURRENT_RESOLUTION]
    WIDTH, HEIGHT = CURRENT_SCREEN_SIZE

# FPS
FPS_OPTIONS = {"30": 30, "60": 60, "120": 120}
CURRENT_FPS = "60" # Default value for the FPS
FPS = FPS_OPTIONS[CURRENT_FPS] # Value aplied in game

def set_fps(name):
    global CURRENT_FPS, FPS

    CURRENT_FPS = name
    FPS = FPS_OPTIONS[CURRENT_FPS]


# Game Progress (loaded from / saved to the JSON save file, see Game/save_data.py)
TOTAL_LEVELS = 4
LEVELS_COMPLETED = [] # Initially as empty list (new game)
