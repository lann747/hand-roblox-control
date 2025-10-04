import cv2
import mediapipe as mp
import time
from pynput.keyboard import Key, Controller

keyboard = Controller()

mpHands = mp.solutions.hands
hands = mpHands.Hands(
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mpDraw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
cap.set(3, 640)
cap.set(4, 480)

def fingers_up(lmList):
    fingers = []
    # Jempol
    fingers.append(1 if lmList[4][1] > lmList[3][1] else 0)
    # 4 jari lain
    tips = [8, 12, 16, 20]
    for tip in tips:
        fingers.append(1 if lmList[tip][2] < lmList[tip - 2][2] else 0)
    return fingers

def release_moves():
    for k in [Key.up, Key.down, Key.left, Key.right]:
        keyboard.release(k)

prev_left, prev_right = None, None
stable_left, stable_right = None, None
stable_count_left, stable_count_right = 0, 0

pTime = 0  # buat FPS

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)
    # resize lebih kecil biar ringan
    img = cv2.resize(img, (480, 360))
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    left_gesture, right_gesture = "None", "None"

    if results.multi_hand_landmarks and results.multi_handedness:
        for handLms, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            label = handedness.classification[0].label  # "Left" / "Right"
            lmList = []
            h, w, _ = img.shape
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append((id, cx, cy))

            if lmList:
                fingerState = fingers_up(lmList)

                if label == "Left":  # arah
                    if fingerState == [0,0,0,0,0]:
                        left_gesture = "STOP"
                    elif fingerState == [1,1,1,1,1]:
                        left_gesture = "UP"
                    elif fingerState == [1,0,0,0,0]:
                        left_gesture = "DOWN"
                    elif fingerState == [0,1,0,0,0]:
                        left_gesture = "RIGHT"
                    elif fingerState == [0,1,0,0,1]:
                        left_gesture = "LEFT"

                elif label == "Right":  # aksi
                    if fingerState == [0,1,1,0,0]:
                        right_gesture = "JUMP"

            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    # Stabilizer kiri
    if left_gesture == stable_left:
        stable_count_left += 1
    else:
        stable_count_left = 0
        stable_left = left_gesture

    if stable_count_left > 3 and left_gesture != prev_left:
        release_moves()
        if left_gesture == "UP":
            keyboard.press(Key.up)
        elif left_gesture == "DOWN":
            keyboard.press(Key.down)
        elif left_gesture == "LEFT":
            keyboard.press(Key.left)
        elif left_gesture == "RIGHT":
            keyboard.press(Key.right)
        prev_left = left_gesture

    # Stabilizer kanan
    if right_gesture == stable_right:
        stable_count_right += 1
    else:
        stable_count_right = 0
        stable_right = right_gesture

    if stable_count_right > 2 and right_gesture != prev_right:
        if right_gesture == "JUMP":
            keyboard.tap(Key.space)
        prev_right = right_gesture

    # Hitung FPS
    cTime = time.time()
    fps = int(1 / (cTime - pTime)) if pTime != 0 else 0
    pTime = cTime

    # 📺 Info di layar
    cv2.putText(img, f"Left: {prev_left}", (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
    cv2.putText(img, f"Right: {prev_right}", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.putText(img, f"FPS: {fps}", (10, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    cv2.imshow("Roblox Dual Hand Control Optimized", img)

    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

release_moves()
cap.release()
cv2.destroyAllWindows()
