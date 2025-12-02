# emotion_processor.py
import config

# GLOBAL MEMORY
ema_scores = {}

def calculate_emotion(blendshapes):
    global ema_scores
    
    feats = {b.category_name: b.score for b in blendshapes}
    
    if not ema_scores:
        for emo in config.EMOTION_FILES.keys():
            ema_scores[emo] = 0.0

    debug_values = {
        "Frown": (feats.get('mouthFrownLeft',0) + feats.get('mouthFrownRight',0)) / 2,
        "BrowIn": feats.get('browInnerUp',0),
        "Pout": feats.get('mouthPucker',0),
        "Smile": (feats.get('mouthSmileLeft',0) + feats.get('mouthSmileRight',0)) / 2,
        "Nose": (feats.get('noseSneerLeft',0) + feats.get('noseSneerRight',0)) / 2
    }

    scores = {}

    # --- HAPPY ---
    raw_happy = (feats.get('mouthSmileLeft', 0) + feats.get('mouthSmileRight', 0)) / 2
    
    # Boost subtle smiles
    raw_happy *= 1.2 

    # Anti-Grimace
    avg_frown = (feats.get('mouthFrownLeft', 0) + feats.get('mouthFrownRight', 0)) / 2
    if avg_frown > 0.2:
        raw_happy -= 0.3
        
    scores["happy"] = max(0, raw_happy)

    # --- SAD ---
    frown_score = avg_frown * config.WEIGHTS["mouthFrown"]
    brow_inner = feats.get('browInnerUp', 0) * 1.5 
    pout_score = feats.get('mouthPucker', 0) * 1.0
    
    if avg_frown < 0.05:
        frown_score = 0.0

    raw_sad = frown_score + brow_inner + pout_score

    # Surprise Filter
    jaw = feats.get('jawOpen', 0)
    brow_outer = (feats.get('browOuterUpLeft', 0) + feats.get('browOuterUpRight', 0)) / 2
    
    if jaw > 0.2: raw_sad -= 0.5 
    if brow_outer > 0.2: raw_sad -= 0.3

    scores["sad"] = max(0.0, raw_sad)

    # --- ANGRY (Fixed for Squint) ---
    brow_down = (feats.get('browDownLeft', 0) + feats.get('browDownRight', 0)) / 2
    squint = (feats.get('eyeSquintLeft', 0) + feats.get('eyeSquintRight', 0)) / 2
    nose_scrunch = (feats.get('noseSneerLeft', 0) + feats.get('noseSneerRight', 0)) / 2
    
    # NEW FORMULA:
    # 1. We removed the "Nose Cap". You can be angry without a registered nose scrunch now.
    # 2. We boosted SQUINT. In your photo, your eyes are very squinted.
    raw_angry = brow_down + (squint * 2.0) + (nose_scrunch * 3.0)
    
    # Overall Boost
    raw_angry *= 1.5 

    # Resting Penalty
    raw_angry -= 0.2

    # RELAXED Happy Killer
    # Previously, if happy > 0.05, anger died. That was too strict.
    # Now, you need a REAL smile (> 0.2) to kill anger.
    # This lets your "grimace" (which looks like 10% smile) count as Anger.
    if scores["happy"] > 0.2: 
        raw_angry = 0.0
    
    # Brow Filters
    if feats.get('browInnerUp', 0) > 0.3 or scores["sad"] > 0.3: raw_angry = 0.0
    if brow_outer > 0.2: raw_angry = 0.0

    scores["angry"] = max(0.0, raw_angry)

    # --- SURPRISE ---
    jaw_weighted = jaw * config.WEIGHTS.get("jawOpen", 1.0)
    eye_wide = (feats.get('eyeWideLeft', 0) + feats.get('eyeWideRight', 0)) / 2
    
    surprise_score = brow_outer + jaw_weighted + eye_wide
    scores["surprise"] = surprise_score

    # --- SMOOTHING ---
    alpha = config.SMOOTHING_FACTOR
    for k in ema_scores.keys():
        current_val = scores.get(k, 0.0)
        ema_scores[k] = (alpha * current_val) + ((1 - alpha) * ema_scores[k])

    # --- WINNER ---
    emotion_keys = ["happy", "sad", "angry", "surprise"]
    best_emotion = "neutral"
    highest_score = 0.0
    
    for emo in emotion_keys:
        val = ema_scores[emo]
        if val > highest_score:
            highest_score = val
            best_emotion = emo

    # Specific Threshold for Angry
    if best_emotion == "angry" and highest_score < 0.6:
        return "neutral", ema_scores, debug_values

    # Global Threshold
    if highest_score < config.ACTIVATION_THRESHOLD:
        return "neutral", ema_scores, debug_values
    
    return best_emotion, ema_scores, debug_values