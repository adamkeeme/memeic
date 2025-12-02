# gesture_processor.py
import math
import config

# --- LANDMARK INDICES ---
THUMB_CMC = 1
THUMB_MCP = 2
THUMB_IP = 3
THUMB_TIP = 4
INDEX_MCP = 5
INDEX_PIP = 6
INDEX_TIP = 8
MIDDLE_MCP = 9
MIDDLE_PIP = 10
MIDDLE_TIP = 12
RING_MCP = 13
RING_PIP = 14
RING_TIP = 16
PINKY_MCP = 17
PINKY_PIP = 18
PINKY_TIP = 20

# Face Landmarks
LEFT_TEMPLE = 33
RIGHT_TEMPLE = 263
MOUTH_CENTER = 13 

def calculate_distance(point1, point2):
    return math.sqrt((point1.x - point2.x)**2 + (point1.y - point2.y)**2)

def _is_extended(lm, tip, pip, mcp):
    """
    Checks if a finger is extended (straight).
    """
    dist_tip_mcp = calculate_distance(lm[tip], lm[mcp])
    dist_pip_mcp = calculate_distance(lm[pip], lm[mcp])
    return dist_tip_mcp > (dist_pip_mcp * 1.3)

def check_hand_face_interaction(hand_landmarks_list, face_landmarks, face_blendshapes):
    if not hand_landmarks_list or not face_landmarks:
        return None

    hand = hand_landmarks_list[0]
    face = face_landmarks[0]
    
    # 1. Analyze Finger States
    index_out = _is_extended(hand, INDEX_TIP, INDEX_PIP, INDEX_MCP)
    middle_out = _is_extended(hand, MIDDLE_TIP, MIDDLE_PIP, MIDDLE_MCP)
    ring_out = _is_extended(hand, RING_TIP, RING_PIP, RING_MCP)
    pinky_out = _is_extended(hand, PINKY_TIP, PINKY_PIP, PINKY_MCP)
    
    # 2. Analyze Thumb (Directional Check for Gun)
    thumb_is_up = hand[THUMB_TIP].y < hand[THUMB_IP].y

    # 3. Check Distances to Face
    
    # Distance from INDEX TIP to Temples
    dist_index_temple = min(
        calculate_distance(hand[INDEX_TIP], face[LEFT_TEMPLE]), 
        calculate_distance(hand[INDEX_TIP], face[RIGHT_TEMPLE])
    )
    
    # Distance from MIDDLE TIP to Temples (For Gun)
    dist_middle_temple = min(
        calculate_distance(hand[MIDDLE_TIP], face[LEFT_TEMPLE]), 
        calculate_distance(hand[MIDDLE_TIP], face[RIGHT_TEMPLE])
    )
    
    # Distance from INDEX TIP to Mouth (For Monkey)
    dist_mouth = calculate_distance(hand[INDEX_TIP], face[MOUTH_CENTER])

    # --- LOGIC ---

    # A. MONKEY THINK (Strictly Mouth Touch)
    # Rule: Index finger touching mouth. No eye requirement.
    if dist_mouth < config.CONTACT_THRESHOLD:
        if index_out and not middle_out:
            return "monkey_think"

    # B. TEMPLE GESTURES
    # We use a relaxed threshold because hands are big
    threshold = config.CONTACT_THRESHOLD + 0.05
    
    # Filter: Ring and Pinky must be curled for ANY temple gesture
    if not ring_out and not pinky_out:
        
        # --- GUN HEAD LOGIC ---
        # Requires: Index OUT, Middle OUT, Thumb UP
        if index_out and middle_out and thumb_is_up:
            if dist_index_temple < threshold or dist_middle_temple < threshold:
                return "gun_head"
        
        # --- THINK LOGIC ---
        # Requires: Index OUT, Middle CURLED
        if index_out and not middle_out:
            if dist_index_temple < threshold:
                return "think"

    return None

def calculate_simple_gestures(hand_landmarks_list):
    if not hand_landmarks_list:
        return None

    hand = hand_landmarks_list[0]
    
    index_up = hand[INDEX_TIP].y < hand[INDEX_PIP].y
    middle_up = hand[MIDDLE_TIP].y < hand[MIDDLE_PIP].y
    ring_up = hand[RING_TIP].y < hand[RING_PIP].y
    pinky_up = hand[PINKY_TIP].y < hand[PINKY_PIP].y
    thumb_up = hand[THUMB_TIP].y < hand[INDEX_PIP].y

    # Double Peace
    if len(hand_landmarks_list) == 2:
        hand2 = hand_landmarks_list[1]
        idx2 = hand2[INDEX_TIP].y < hand2[INDEX_PIP].y
        mid2 = hand2[MIDDLE_TIP].y < hand2[MIDDLE_PIP].y
        if index_up and middle_up and idx2 and mid2:
            return "double_peace"

    # Peace
    if index_up and middle_up and not ring_up and not pinky_up:
        return "peace"
    
    # Thumbs Up
    if thumb_up and not index_up and not middle_up:
        return "thumbs_up"
        
    # Rock On
    if index_up and pinky_up and not middle_up and not ring_up:
        return "rock_on"

    return None