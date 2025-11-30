# gesture_processor.py
import math

# Landmark indices from MediaPipe
WRIST = 0
THUMB_CMC = 1
THUMB_MCP = 2
THUMB_IP = 3
THUMB_TIP = 4
INDEX_FINGER_MCP = 5
INDEX_FINGER_PIP = 6
INDEX_FINGER_DIP = 7
INDEX_FINGER_TIP = 8
MIDDLE_FINGER_MCP = 9
MIDDLE_FINGER_PIP = 10
MIDDLE_FINGER_DIP = 11
MIDDLE_FINGER_TIP = 12
RING_FINGER_MCP = 13
RING_FINGER_PIP = 14
RING_FINGER_DIP = 15
RING_FINGER_TIP = 16
PINKY_MCP = 17
PINKY_PIP = 18
PINKY_DIP = 19
PINKY_TIP = 20

def calculate_gesture_scores(hand_landmarks):
    """
    Calculates a score for each possible hand gesture.
    Returns: A dictionary of gesture names to scores, e.g., {"thumbs_up": 0.9, "peace": 0.1}
    """
    if not hand_landmarks:
        return {}

    lm = hand_landmarks[0]
    scores = {}

    # --- Finger Straightness Check (as a score 0.0 to 1.0) ---
    def finger_up_score(tip_index, pip_index):
        return 1.0 if lm[tip_index].y < lm[pip_index].y else 0.0

    thumb_up = finger_up_score(THUMB_TIP, THUMB_IP)
    index_up = finger_up_score(INDEX_FINGER_TIP, INDEX_FINGER_PIP)
    middle_up = finger_up_score(MIDDLE_FINGER_TIP, MIDDLE_FINGER_PIP)
    ring_up = finger_up_score(RING_FINGER_TIP, RING_FINGER_PIP)
    pinky_up = finger_up_score(PINKY_TIP, PINKY_PIP)

    # --- Gesture Score Calculation ---
    # Score is the average of how well each finger matches the gesture's requirement (up or down)

    # Thumbs Up: Thumb is up, others are down.
    scores["thumbs_up"] = (thumb_up + (1 - index_up) + (1 - middle_up) + (1 - ring_up) + (1 - pinky_up)) / 5.0

    # Peace Sign: Index and Middle are up, others are down.
    scores["peace"] = (index_up + middle_up + (1 - ring_up) + (1 - pinky_up) + (1 - thumb_up)) / 5.0

    # Rock On: Index and Pinky are up, others are down.
    scores["rock_on"] = (index_up + pinky_up + (1 - middle_up) + (1 - ring_up) + (1 - thumb_up)) / 5.0

    return scores
