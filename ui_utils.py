# ui_utils.py
import cv2
import numpy as np
import os
import config


def load_memes():
    meme_images = {}
    # Combine both emotion and gesture file dictionaries
    all_files = {**config.EMOTION_FILES, **config.HAND_GESTURE_FILES}

    for name, filename in all_files.items():
        path = os.path.join(config.MEME_FOLDER, filename)
        if os.path.exists(path):
            img = cv2.imread(path)
            if img is not None:
                meme_images[name] = cv2.resize(img, config.MEME_DISPLAY_SIZE)
            else:
                # Create a black image if loading fails
                print(f"Warning: Could not load image at {path}")
                meme_images[name] = np.zeros((config.MEME_DISPLAY_SIZE[1], config.MEME_DISPLAY_SIZE[0], 3),
                                             dtype=np.uint8)
        else:
            # Create a black image if file doesn't exist
            print(f"Warning: Meme file not found at {path}")
            meme_images[name] = np.zeros((config.MEME_DISPLAY_SIZE[1], config.MEME_DISPLAY_SIZE[0], 3), dtype=np.uint8)
    return meme_images


def draw_landmarks(frame, detection_result):
    if not detection_result.face_landmarks:
        return frame

    for landmarks in detection_result.face_landmarks:
        for point in landmarks:
            x = int(point.x * frame.shape[1])
            y = int(point.y * frame.shape[0])
            cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)
    return frame


def draw_stats(frame, scores, debug_muscles, current_emotion):
    y_offset = 30

    # 1. Draw Emotion Bars (Left Side)
    cv2.rectangle(frame, (0, 0), (160, 220), (0, 0, 0), -1)

    display_scores = scores.copy()
    if current_emotion == "neutral":
        display_scores["neutral"] = config.ACTIVATION_THRESHOLD
    else:
        display_scores["neutral"] = 0.0

    sorted_scores = sorted(display_scores.items(), key=lambda item: item[1], reverse=True)

    for emo, score in sorted_scores:
        bar_width = int(min(score * 100, 100))
        color = (0, 255, 0) if emo == current_emotion else (255, 255, 255)
        if emo == "neutral": color = (100, 100, 100)

        cv2.putText(frame, f"{emo[:3]}: {score:.2f}", (5, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        cv2.rectangle(frame, (80, y_offset - 8), (80 + bar_width, y_offset - 2), color, -1)
        y_offset += 25

    # 2. Draw Muscle Debug (Right Side)
    h, w, _ = frame.shape
    right_x = w - 170
    y_offset = 30
    cv2.rectangle(frame, (right_x, 0), (w, 180), (0, 0, 0), -1)
    cv2.putText(frame, "MUSCLES", (right_x + 5, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

    for muscle, val in debug_muscles.items():
        color = (0, 255, 255)
        if val > 0.1: color = (0, 255, 0)

        cv2.putText(frame, f"{muscle}: {val:.2f}", (right_x + 5, y_offset + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, color,
                    1)
        bar_w = int(min(val * 100, 100))
        cv2.rectangle(frame, (right_x + 80, y_offset + 8), (right_x + 80 + bar_w, y_offset + 14), color, -1)
        y_offset += 20
