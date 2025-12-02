# ui_utils.py
import cv2
import numpy as np
import os
import config

# Colors
COLOR_BG = (30, 30, 30)
COLOR_TEXT = (255, 255, 255)
COLOR_ACCENT = (0, 255, 255) 
COLOR_OK = (0, 255, 0)
COLOR_MESH = (0, 255, 0) # Green for mesh points

def load_memes():
    meme_images = {}
    for emotion, filename in config.EMOTION_FILES.items():
        path = os.path.join(config.MEME_FOLDER, filename)
        if os.path.exists(path):
            img = cv2.imread(path)
            if img is not None:
                meme_images[emotion] = cv2.resize(img, config.MEME_DISPLAY_SIZE)
            else:
                meme_images[emotion] = np.zeros((config.MEME_DISPLAY_SIZE[1], config.MEME_DISPLAY_SIZE[0], 3), dtype=np.uint8)
        else:
            meme_images[emotion] = np.zeros((config.MEME_DISPLAY_SIZE[1], config.MEME_DISPLAY_SIZE[0], 3), dtype=np.uint8)
    return meme_images

# --- MESH VISUALIZATION ---

def draw_face_landmarks(frame, detection_result):
    if not detection_result.face_landmarks:
        return frame
    
    for landmarks in detection_result.face_landmarks:
        for point in landmarks:
            x = int(point.x * frame.shape[1])
            y = int(point.y * frame.shape[0])
            cv2.circle(frame, (x, y), 1, COLOR_MESH, -1)
    return frame

def draw_hand_landmarks(frame, detection_result):
    if not detection_result.hand_landmarks:
        return frame
        
    for hand in detection_result.hand_landmarks:
        for point in hand:
            x = int(point.x * frame.shape[1])
            y = int(point.y * frame.shape[0])
            cv2.circle(frame, (x, y), 3, (0, 0, 255), -1) # Red dots for hands
    return frame

# --- UI ELEMENTS ---

def draw_hud(frame, fps, face_detected, hand_detected, mesh_active):
    h, w, _ = frame.shape
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 40), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)

    cv2.putText(frame, f"FPS: {int(fps)}", (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLOR_ACCENT, 1)

    # Mesh Status
    mesh_text = "MESH: ON" if mesh_active else "MESH: OFF (Press M)"
    cv2.putText(frame, mesh_text, (150, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLOR_TEXT, 1)

    face_color = COLOR_OK if face_detected else COLOR_BG
    cv2.putText(frame, "FACE", (w - 180, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, face_color, 2)

    hand_color = COLOR_OK if hand_detected else COLOR_BG
    cv2.putText(frame, "HAND", (w - 80, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, hand_color, 2)

def draw_winner_card(frame, label, score):
    h, w, _ = frame.shape
    text = f"{label.upper()}"
    if score is not None and score < 1.0:
        text += f" ({int(score * 100)}%)"

    cv2.rectangle(frame, (0, h-50), (w, h), (0, 0, 0), -1)
    font = cv2.FONT_HERSHEY_SIMPLEX
    text_size = cv2.getTextSize(text, font, 1.0, 2)[0]
    text_x = (w - text_size[0]) // 2
    cv2.putText(frame, text, (text_x, h-15), font, 1.0, COLOR_OK, 2)

def draw_stats(frame, scores, debug_muscles, current_emotion):
    y_offset = 60
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 40), (160, 250), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)
    
    display_scores = scores.copy()
    if current_emotion == "neutral":
        display_scores["neutral"] = config.ACTIVATION_THRESHOLD
    else:
        display_scores["neutral"] = 0.0

    sorted_scores = sorted(display_scores.items(), key=lambda item: item[1], reverse=True)
    
    for emo, score in sorted_scores:
        if score < 0.05 and emo != "neutral": continue
        bar_width = int(min(score * 100, 100))
        color = COLOR_OK if emo == current_emotion else COLOR_TEXT
        if emo == "neutral": color = (150, 150, 150)

        cv2.putText(frame, f"{emo[:3].upper()}", (5, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        cv2.rectangle(frame, (45, y_offset-5), (45+bar_width, y_offset+2), color, -1)
        y_offset += 20

    if debug_muscles:
        h, w, _ = frame.shape
        right_x = w - 170
        y_offset = 60
        overlay = frame.copy()
        cv2.rectangle(overlay, (right_x, 40), (w, 250), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.5, frame, 0.5, 0, frame)

        cv2.putText(frame, "MUSCLES", (right_x+5, 55), cv2.FONT_HERSHEY_SIMPLEX, 0.4, COLOR_ACCENT, 1)
        
        for muscle, val in debug_muscles.items():
            color = COLOR_TEXT
            if val > 0.1: color = COLOR_OK
            cv2.putText(frame, muscle, (right_x+5, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
            bar_w = int(min(val * 80, 80))
            cv2.rectangle(frame, (right_x+80, y_offset-5), (right_x+80+bar_w, y_offset+2), color, -1)
            y_offset += 20