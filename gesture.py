import cv2
import mediapipe as mp
import pyautogui
import time

# Initialize MediaPipe Hands
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(max_num_hands=1)

# Webcam setup
cap = cv2.VideoCapture(0)

prev_gesture = None
last_trigger_time = time.time()

def count_fingers(hand_landmarks):
    tips = [8, 12, 16, 20]
    finger_up = []

    # Get coordinates of wrist and fingers
    for tip in tips:
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            finger_up.append(1)
        else:
            finger_up.append(0)

    # Thumb (left/right flip detection)
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        finger_up.insert(0, 1)  # Thumb up
    else:
        finger_up.insert(0, 0)

    return sum(finger_up)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Flip and convert color
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    # Process with MediaPipe
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            # Draw landmarks
            mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            fingers = count_fingers(hand_landmarks)

            current_time = time.time()
            if current_time - last_trigger_time > 1.5:
                # Gesture Actions
                if fingers == 5 and prev_gesture != "play_pause":
                    pyautogui.press("space")
                    print("✋ Play/Pause")
                    prev_gesture = "play_pause"

                elif fingers == 1 and prev_gesture != "vol_up":
                    pyautogui.press("volumeup")
                    print("👆 Volume Up")
                    prev_gesture = "vol_up"

                elif fingers == 2 and prev_gesture != "next":
                    pyautogui.press("nexttrack")  # Works on Windows
                    print("✌️ Next Track")
                    prev_gesture = "next"

                elif fingers == 0 and prev_gesture != "vol_down":
                    pyautogui.press("volumedown")
                    print("✊ Volume Down")
                    prev_gesture = "vol_down"

                last_trigger_time = current_time

    cv2.imshow("Gesture Media Controller", frame)
    if cv2.waitKey(1) & 0xFF == 27:  # Press Esc to exit
        break

cap.release()
cv2.destroyAllWindows()
