# main.py
import cv2
import numpy as np
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# Import our custom modules
import config
import emotion_processor
import ui_utils

def main():
    current_display_emotion = "neutral"
    current_debug_muscles = {}
    current_scores = {}
    
    # Load assets
    memes = ui_utils.load_memes()
    
    # Setup MediaPipe
    base_options = python.BaseOptions(model_asset_path='face_landmarker.task')
    options = vision.FaceLandmarkerOptions(
        base_options=base_options,
        output_face_blendshapes=True,
        num_faces=1
    )
    detector = vision.FaceLandmarker.create_from_options(options)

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
        
        # 1. Detect
        result = detector.detect(mp_image)

        # 2. Calculate Logic
        if result.face_blendshapes:
            blendshapes = result.face_blendshapes[0]
            current_display_emotion, current_scores, current_debug_muscles = emotion_processor.calculate_emotion(blendshapes)
            
            # Optional: Draw face mesh
            # frame = ui_utils.draw_landmarks(frame, result)

        # 3. Draw UI
        if config.SHOW_DEBUG_STATS and current_scores:
            ui_utils.draw_stats(frame, current_scores, current_debug_muscles, current_display_emotion)

        # 4. Draw Meme Panel
        meme_panel = memes.get(current_display_emotion, memes["neutral"])
        
        # Resize frame to match meme height if needed
        if frame.shape[0] != config.MEME_DISPLAY_SIZE[1]:
            scale = config.MEME_DISPLAY_SIZE[1] / frame.shape[0]
            new_width = int(frame.shape[1] * scale)
            frame = cv2.resize(frame, (new_width, config.MEME_DISPLAY_SIZE[1]))

        combined = np.hstack((frame, meme_panel))
        cv2.imshow("Meme Matcher (Modular)", combined)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()