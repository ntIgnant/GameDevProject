# Persistent save data (settings + level progress) stored as a JSON file
# Replaces the old "NEEDS TO BE CHANGED TO CONFIG FILE LATER" note in settings.py
#
# The file location can be changed with the env variable ALIEN_OUTBREAK_SAVE_FILE
# e.g: ALIEN_OUTBREAK_SAVE_FILE=/some/folder/my_save.json python main.py
import json
import os

import Game.settings as settings # Resolution, FPS and level progress values
import Game.audio as audio # Volume and mute values

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DEFAULT_SAVE_PATH = os.path.join(BASE_DIR, "save_data.json") # Default location (root of the project)
SAVE_PATH_ENV = "ALIEN_OUTBREAK_SAVE_FILE"
SAVE_VERSION = 1 # Bump this if the structure of the file changes


# Returns the path of the save file (env variable has priority over the default one)
def get_save_path():
    path = os.environ.get(SAVE_PATH_ENV, "").strip()
    if path:
        return os.path.abspath(os.path.expanduser(path))
    return DEFAULT_SAVE_PATH


# Helper functions to validate each value read from the file
# If a value is invalid, the default (current) value is kept
def _read_volume(data, key, default):
    value = data.get(key, default)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    return float(max(0.0, min(1.0, value))) # Clamp between 0% and 100%


def _read_bool(data, key, default):
    value = data.get(key, default)
    return value if isinstance(value, bool) else default


def _read_levels(value):
    if not isinstance(value, list):
        return []

    # Only keep valid level numbers (no duplicates), e.g [1, 2]
    levels = []
    for level in value:
        if isinstance(level, int) and not isinstance(level, bool) and 1 <= level < settings.TOTAL_LEVELS:
            if level not in levels:
                levels.append(level)
    return sorted(levels)


# Reads the save file and applies its values to settings.py and audio.py
# Returns True if the file was loaded, False if defaults are used (missing or broken file)
def load():
    path = get_save_path()
    if not os.path.isfile(path):
        return False

    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as error:
        print(f"[save_data] Could not read save file '{path}': {error}. Using defaults.")
        return False

    if not isinstance(data, dict):
        print(f"[save_data] Save file '{path}' has an invalid format. Using defaults.")
        return False

    # Video settings
    video = data.get("video", {})
    if isinstance(video, dict):
        resolution = video.get("resolution")
        if isinstance(resolution, str) and resolution in settings.RESOLUTIONS:
            settings.set_resolution(resolution)

        fps = str(video.get("fps", ""))
        if fps in settings.FPS_OPTIONS:
            settings.set_fps(fps)

    # Audio settings
    audio_data = data.get("audio", {})
    if isinstance(audio_data, dict):
        audio.music_volume = _read_volume(audio_data, "music_volume", audio.music_volume)
        audio.sfx_volume = _read_volume(audio_data, "sfx_volume", audio.sfx_volume)
        audio.music_muted = _read_bool(audio_data, "music_muted", audio.music_muted)
        audio.sfx_muted = _read_bool(audio_data, "sfx_muted", audio.sfx_muted)
        audio.master_muted = _read_bool(audio_data, "master_muted", audio.master_muted)
        audio.apply_audio_settings()

    # Game progress (used by the 'continue' button)
    progress = data.get("progress", {})
    if isinstance(progress, dict):
        settings.LEVELS_COMPLETED[:] = _read_levels(progress.get("levels_completed"))

    return True


# Writes the current settings and progress into the save file
# It writes to a temp file first and then replaces the old one, so a crash won't leave a broken file
def save():
    path = get_save_path()
    data = {
        "version": SAVE_VERSION,
        "video": {
            "resolution": settings.CURRENT_RESOLUTION,
            "fps": settings.CURRENT_FPS,
        },
        "audio": {
            "music_volume": round(audio.music_volume, 2),
            "sfx_volume": round(audio.sfx_volume, 2),
            "music_muted": audio.music_muted,
            "sfx_muted": audio.sfx_muted,
            "master_muted": audio.master_muted,
        },
        "progress": {
            "levels_completed": sorted(settings.LEVELS_COMPLETED),
        },
    }

    temp_path = path + ".tmp"
    try:
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(temp_path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
        os.replace(temp_path, path)
        return True
    except OSError as error:
        print(f"[save_data] Could not write save file '{path}': {error}")
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass
        return False
