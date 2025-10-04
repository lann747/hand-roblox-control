import cv2
import mediapipe as mp
import time
from pynput.keyboard import Controller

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
    # jempol (x-axis)
    fingers.append(1 if lmList[4][1] > lmList[3][1] else 0)
    # 4 jari lain (y-axis)
    tips = [8, 12, 16, 20]
    for tip in tips:
        fingers.append(1 if lmList[tip][2] < lmList[tip - 2][2] else 0)
    return fingers

def release_moves():
    for k in ['w','a','s','d']:
        keyboard.release(k)

prev_left, prev_right = None, None
pTime = 0

while True:
    success, img = cap.read()
    if not success:
        break

    img = cv2.flip(img, 1)   # mirror kamera
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    left_gesture, right_gesture = "None", "None"

    if results.multi_hand_landmarks and results.multi_handedness:
        for handLms, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
            label = handedness.classification[0].label  # 'Left' atau 'Right'
            lmList = []
            h, w, _ = img.shape
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append((id, cx, cy))

            if lmList:
                fingerState = fingers_up(lmList)

                # 🖐️ Tangan kiri = arah gerak (WASD)
                if label == "Left":
                    if fingerState == [1,1,1,1,1]:
                        left_gesture = "FORWARD"  # W
                    elif fingerState == [1,0,0,0,0]:
                        left_gesture = "BACKWARD" # S
                    elif fingerState == [0,1,0,0,0]:
                        left_gesture = "RIGHT"    # D
                    elif fingerState == [0,1,0,0,1]:
                        left_gesture = "LEFT"     # A
                    else:
                        left_gesture = "STOP"

                # ✋ Tangan kanan = lompat
                elif label == "Right":
                    print("Right hand state:", fingerState)  # debug pola jari

                    # telunjuk saja atau telunjuk + tengah
                    if fingerState in [[0,1,0,0,0], [0,1,1,0,0]]:
                        right_gesture = "JUMP"
                    else:
                        right_gesture = "STOP"

            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    # 🕹️ eksekusi tangan kiri (WASD)
    if left_gesture != prev_left:
        release_moves()
        if left_gesture == "FORWARD":
            keyboard.press('w')
        elif left_gesture == "BACKWARD":
            keyboard.press('s')
        elif left_gesture == "LEFT":
            keyboard.press('a')
        elif left_gesture == "RIGHT":
            keyboard.press('d')
        prev_left = left_gesture

    # Tambahin di atas (sebelum while True)
    last_jump_time = 0
    jump_delay = 0.5   # detik (0.5s sekali lompat)


    # 🕹️ eksekusi tangan kanan (Space = jump tiap 0.5 detik)
    if right_gesture == "JUMP":
        if time.time() - last_jump_time > jump_delay:
            keyboard.tap(' ')
            last_jump_time = time.time()
        
    # Hitung FPS
    cTime = time.time()
    fps = int(1 / (cTime - pTime)) if pTime != 0 else 0
    pTime = cTime

    # Teks status
    cv2.putText(img, f"Left: {left_gesture}", (10, 40),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)
    cv2.putText(img, f"Right: {right_gesture}", (10, 70),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv2.putText(img, f"FPS: {fps}", (10, 100),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

    cv2.imshow("Roblox WASD + Jump Hand Control", img)

    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

release_moves()
cap.release()
cv2.destroyAllWindows()
