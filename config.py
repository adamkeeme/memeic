# config.py

# ------- PATHS & SETTINGS -------
MEME_FOLDER = "memes"
MEME_DISPLAY_SIZE = (400, 480)
SHOW_DEBUG_STATS = True

# ------- TUNING CONSTANTS -------
# THRESHOLD: You must score at least 50% to beat Neutral now.
ACTIVATION_THRESHOLD = 0.6 

CONTACT_THRESHOLD = 0.15 
SMOOTHING_FACTOR = 0.3

# Weights
WEIGHTS = {
    "mouthFrown": 2.5,
    "browInnerUp": 1.5,
    "browDown": 1.0, 
    "jawOpen": 0.8,
}

# --- EMOTION & GESTURE FILES ---
EMOTION_FILES = {
    "happy": "happy.png",
    "angry": "angry.png",
    "sad": "sad.png",
    "surprise": "surprise.png",
    "neutral": "neutral.png",
    
    "thumbs_up": "thumbs_up.png",
    "peace": "peace.png",
    "double_peace": "double_peace.png",
    "rock_on": "rock_on.png",
    
    "think": "think.png",       
    "gun_head": "gun_head.png",
    "monkey_think": "monkey_think.png"
}