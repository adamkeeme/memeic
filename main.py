# main.py
import cv2
import numpy as np
import time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

import config
import emotion_processor
import gesture_processor
import ui_utils

def main():
    prev_time = 0
    show_mesh = False # Toggle state
    
    memes = ui_utils.load_memes()
    
    # 1. Setup Face Landmarker
    base_options_face = python.BaseOptions(model_asset_path='face_landmarker.task')
    options_face = vision.FaceLandmarkerOptions(
        base_options=base_options_face,
        output_face_blendshapes=True,
        # output_face_landmarks=True, <--- THIS LINE WAS REMOVED
        num_faces=1
    )
    face_detector = vision.FaceLandmarker.create_from_options(options_face)

    # 2. Setup Hand Landmarker
    base_options_hand = python.BaseOptions(model_asset_path='hand_landmarker.task')
    options_hand = vision.HandLandmarkerOptions(
        base_options=base_options_hand,
        num_hands=2
    )
    hand_detector = vision.HandLandmarker.create_from_options(options_hand)

    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    print("System running. Press 'm' to toggle Mesh. Press 'q' to quit.")

    while True:
        curr_time = time.time()
        fps = 1 / (curr_time - prev_time) if prev_time > 0 else 0
        prev_time = curr_time

        ret, frame = cap.read()
        if not ret: break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
        
        # --- DETECTION ---
        face_result = face_detector.detect(mp_image)
        hand_result = hand_detector.detect(mp_image)

        has_face = len(face_result.face_landmarks) > 0
        has_hand = len(hand_result.hand_landmarks) > 0

        # --- MESH VISUALIZATION ---
        if show_mesh:
            frame = ui_utils.draw_face_landmarks(frame, face_result)
            frame = ui_utils.draw_hand_landmarks(frame, hand_result)

        winner_meme = "neutral"
        winner_score = 0.0
        current_scores = {}
        current_debug_muscles = {}

        # --- LOGIC ---
        complex_gesture = None
        if has_face and has_hand:
            blendshapes = face_result.face_blendshapes if face_result.face_blendshapes else None
            complex_gesture = gesture_processor.check_hand_face_interaction(
                hand_result.hand_landmarks, face_result.face_landmarks, blendshapes
            )
        
        if complex_gesture:
            winner_meme = complex_gesture
            winner_score = 1.0 
        else:
            simple_gesture = gesture_processor.calculate_simple_gestures(hand_result.hand_landmarks)
            
            if simple_gesture:
                winner_meme = simple_gesture
                winner_score = 1.0 
            elif face_result.face_blendshapes:
                blendshapes = face_result.face_blendshapes[0]
                winner_meme, current_scores, current_debug_muscles = emotion_processor.calculate_emotion(blendshapes)
                if winner_meme in current_scores:
                    winner_score = current_scores[winner_meme]

        # --- UI DRAWING ---
        ui_utils.draw_hud(frame, fps, has_face, has_hand, show_mesh)

        if config.SHOW_DEBUG_STATS and not complex_gesture and not simple_gesture and has_face:
             ui_utils.draw_stats(frame, current_scores, current_debug_muscles, winner_meme)

        ui_utils.draw_winner_card(frame, winner_meme, winner_score)

        meme_panel = memes.get(winner_meme, memes["neutral"])
        
        if frame.shape[0] != config.MEME_DISPLAY_SIZE[1]:
            scale = config.MEME_DISPLAY_SIZE[1] / frame.shape[0]
            new_width = int(frame.shape[1] * scale)
            frame = cv2.resize(frame, (new_width, config.MEME_DISPLAY_SIZE[1]))

        combined = np.hstack((frame, meme_panel))
        cv2.imshow("Meme Matcher Ultimate", combined)

        # --- INPUT HANDLING ---
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('m'): # Toggle Mesh
            show_mesh = not show_mesh

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()