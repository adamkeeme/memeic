# main.py
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Import our custom modules
import config
import emotion_processor
import gesture_processor
import ui_utils

def main():
    current_display_emotion = "neutral"
    current_debug_muscles = {}
    current_scores = {}
    window_name = "Meme Matcher (Modular)"

    # Load assets
    memes = ui_utils.load_memes()

    # Setup MediaPipe Face Landmarker
    face_base_options = python.BaseOptions(model_asset_path='face_landmarker.task')
    face_options = vision.FaceLandmarkerOptions(
        base_options=face_base_options,
        output_face_blendshapes=True,
        num_faces=1
    )
    face_detector = vision.FaceLandmarker.create_from_options(face_options)

    # Setup MediaPipe Hand Landmarker
    hand_base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
    hand_options = vision.HandLandmarkerOptions(
        base_options=hand_base_options,
        num_hands=1
    )
    hand_detector = vision.HandLandmarker.create_from_options(hand_options)


    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    print("System running. Press Q to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

        # 1. Detect Faces and Calculate Emotion
        face_result = face_detector.detect(mp_image)
        if face_result.face_blendshapes:
            blendshapes = face_result.face_blendshapes[0]
            _, emotion_scores, current_debug_muscles = emotion_processor.calculate_emotion(blendshapes)
            current_scores = emotion_scores
        else:
            # If no face, reset scores
            current_scores = {}
            current_debug_muscles = {}

        # 2. Detect Hands and Calculate Gestures
        hand_result = hand_detector.detect(mp_image)
        gesture_scores = gesture_processor.calculate_gesture_scores(hand_result.hand_landmarks)

        # 3. Combine scores and find the winner
        # This adds gesture scores to the emotion scores dictionary
        current_scores.update(gesture_scores)

        if current_scores:
            # Find the key with the highest score among all emotions and gestures
            best_signal = max(current_scores, key=current_scores.get)
            highest_score = current_scores[best_signal]

            # Check if the highest score meets the activation threshold
            if highest_score >= config.ACTIVATION_THRESHOLD:
                current_display_emotion = best_signal
            else:
                current_display_emotion = "neutral"
        else:
            current_display_emotion = "neutral"


        # 4. Draw UI
        if config.SHOW_DEBUG_STATS:
            ui_utils.draw_stats(frame, current_scores, current_debug_muscles, current_display_emotion)

        # 5. Draw Meme Panel
        meme_panel = memes.get(current_display_emotion, memes["neutral"])

        # Resize frame to match meme height if needed
        if frame.shape[0] != config.MEME_DISPLAY_SIZE[1]:
            scale = config.MEME_DISPLAY_SIZE[1] / frame.shape[0]
            new_width = int(frame.shape[1] * scale)
            frame = cv2.resize(frame, (new_width, config.MEME_DISPLAY_SIZE[1]))

        combined = np.hstack((frame, meme_panel))
        cv2.imshow(window_name, combined)

        # Exit on 'q' key or if window is closed
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
