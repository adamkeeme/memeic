# emotion_processor.py
import config

def calculate_emotion(blendshapes):
    """
    Translates raw muscle data (blendshapes) into emotion scores.
    Returns: (best_emotion, all_scores, debug_values)
    """
    # Map for easy lookup: {'mouthSmileLeft': 0.8, ...}
    feats = {b.category_name: b.score for b in blendshapes}
    
    # Store key muscles for on-screen debug
    debug_values = {
        "Frown": (feats.get('mouthFrownLeft',0) + feats.get('mouthFrownRight',0)) / 2,
        "BrowIn": feats.get('browInnerUp',0),
        "Pout": feats.get('mouthPucker',0),
        "Smile": (feats.get('mouthSmileLeft',0) + feats.get('mouthSmileRight',0)) / 2,
        "BrowDown": (feats.get('browDownLeft',0) + feats.get('browDownRight',0)) / 2
    }

    scores = {}

    # --- HAPPY ---
    raw_happy = (feats.get('mouthSmileLeft', 0) + feats.get('mouthSmileRight', 0)) / 2
    
    # Anti-Grimace: If frowning significantly, kill happy score
    avg_frown = (feats.get('mouthFrownLeft', 0) + feats.get('mouthFrownRight', 0)) / 2
    if avg_frown > 0.2:
        raw_happy -= 0.3
        
    scores["happy"] = max(0, raw_happy)

    # --- SAD ---
    frown_score = avg_frown * 2.5 
    brow_inner = feats.get('browInnerUp', 0) * 1.5 
    pout_score = feats.get('mouthPucker', 0) * 1.0
    
    raw_sad = frown_score + brow_inner + pout_score

    # Anti-Surprise: If Jaw is open OR Outer Brows are up, this is NOT Sadness
    brow_outer = (feats.get('browOuterUpLeft', 0) + feats.get('browOuterUpRight', 0)) / 2
    jaw = feats.get('jawOpen', 0)
    
    if jaw > 0.15 or brow_outer > 0.1:
        raw_sad -= 0.5
    
    scores["sad"] = max(0.0, raw_sad)

    # --- ANGRY (Heavily Tuned) ---
    brow_down = (feats.get('browDownLeft', 0) + feats.get('browDownRight', 0)) / 2
    squint = (feats.get('eyeSquintLeft', 0) + feats.get('eyeSquintRight', 0)) / 2
    
    # 1. Base Score
    raw_angry = brow_down + squint
    
    # 2. Resting Penalty (Increased)
    # You really have to force it now to beat Neutral
    raw_angry -= 0.2 

    # 3. CRITICAL FIX: The "Happy Squint" Filter
    # If you are smiling, your eyes squint naturally. This is NOT anger.
    if scores["happy"] > 0.3:
        raw_angry -= 0.5  # Massive penalty if smiling
        
    # 4. CRITICAL FIX: The "Surprise Brow" Filter
    # You cannot be angry (brows down) if your brows are up.
    if brow_outer > 0.1 or brow_inner > 0.1:
        raw_angry -= 0.5

    scores["angry"] = max(0.0, raw_angry)

    # --- SURPRISE ---
    jaw = feats.get('jawOpen', 0) * config.WEIGHTS.get("jawOpen", 1.0)
    eye_wide = (feats.get('eyeWideLeft', 0) + feats.get('eyeWideRight', 0)) / 2
    scores["surprise"] = brow_outer + jaw + eye_wide

    # --- WINNER LOGIC ---
    best_emotion = max(scores, key=scores.get)
    highest_score = scores[best_emotion]

    if highest_score < config.ACTIVATION_THRESHOLD:
        return "neutral", scores, debug_values
    
    return best_emotion, scores, debug_values