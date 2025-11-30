# config.py

# ------- PATHS & SETTINGS -------
MEME_FOLDER = "memes"
MEME_DISPLAY_SIZE = (400, 480)
SHOW_DEBUG_STATS = True

# ------- TUNING CONSTANTS -------
# Threshold: Score must be higher than this to beat Neutral
ACTIVATION_THRESHOLD = 0.45 

# Weights: Boost weak signals (like frowning) so they register
WEIGHTS = {
    "mouthFrown": 2.5,      # Huge boost for Sad
    "browInnerUp": 1.5,     # Boost for Sad/Worry
    "browDown": 1.0,        # Normal for Angry
    "jawOpen": 0.8,         # Reduce Surprise sensitivity slightly
}

# --- EMOTION LOGIC ---
# Defines which muscles trigger which emotion
EMOTION_LOGIC = {
    "happy": ["mouthSmileLeft", "mouthSmileRight"],
    "sad": ["mouthFrownLeft", "mouthFrownRight", "browInnerUp", "mouthPressLeft", "mouthPressRight"],
    "angry": ["browDownLeft", "browDownRight", "eyeSquintLeft", "eyeSquintRight", "jawClench"],
    "surprise": ["browOuterUpLeft", "browOuterUpRight", "jawOpen", "eyeWideLeft", "eyeWideRight"],
    "neutral": [] 
}

# --- FILES ---
EMOTION_FILES = {
    "happy": "happy.png",
    "angry": "angry.png",
    "sad": "sad.png",
    "surprise": "surprise.png",
    "neutral": "neutral.png" 
}

HAND_GESTURE_FILES = {
    "thumbs_up": "thumbs_up.png",
    "peace": "peace.png",
    "rock_on": "rock_on.png",
}