import cv2
import mediapipe as mp
from pynput.keyboard import Key, Controller

# Inisialisasi Keyboard Controller
keyboard = Controller()

# Inisialisasi MediaPipe Hands
mpHands = mp.solutions.hands
hands = mpHands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
    static_image_mode=False
)
mpDraw = mp.solutions.drawing_utils

# Kamera
cap = cv2.VideoCapture(0)
cap.set(3, 640)  # width
cap.set(4, 480)  # height

# Fungsi untuk cek jari terbuka/tutup
def fingers_up(lmList):
    fingers = []
    # Thumb (jempol)
    if lmList[4][1] > lmList[3][1]:
        fingers.append(1)
    else:
        fingers.append(0)
    # 4 jari lain
    tips = [8, 12, 16, 20]
    for tip in tips:
        if lmList[tip][2] < lmList[tip - 2][2]:
            fingers.append(1)
        else:
            fingers.append(0)
    return fingers

# Fungsi untuk lepas semua tombol
def release_all():
    for k in ['w', 'a', 'd']:
        keyboard.release(k)

prev_gesture = None  # gesture terakhir

while True:
    success, img = cap.read()
    if not success:
        print("Kamera tidak tersedia!")
        break

    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    gesture = "None"

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lmList = []
            h, w, c = img.shape
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append((id, cx, cy))

            if lmList:
                fingerState = fingers_up(lmList)

                if fingerState == [0,0,0,0,0]:
                    gesture = "✊ Stop"
                elif fingerState == [1,1,1,1,1]:
                    gesture = "✋ Maju"
                elif fingerState == [1,0,0,0,0]:
                    gesture = "👍 Mundur"
                elif fingerState == [0,1,0,0,0]:
                    gesture = "👉 Kanan"
                elif fingerState == [0,1,0,0,1]:
                    gesture = "🤟 Kiri"
                elif fingerState == [0,1,1,0,0]:
                    gesture = "✌️ Lompat"
                else:
                    gesture = "Tidak dikenali"

            # Gambar landmark tangan
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    # Kirim keypress hanya kalau gesture berubah
    if gesture != prev_gesture:
        print("Gesture berubah ke:", gesture)
        prev_gesture = gesture

        release_all()

        if gesture == "✋ Maju":
            keyboard.press('w')
        elif gesture == "👍 Mundur":
            keyboard.press('s')
        elif gesture == "👉 Kanan":
            keyboard.press('d')
        elif gesture == "🤟 Kiri":
            keyboard.press('a')
        elif gesture == "✌️ Lompat":
            keyboard.tap(Key.space)

    # Tampilkan teks gesture
    cv2.putText(img, f"Gesture: {gesture}", (10, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.imshow("Roblox Hand Control (Optimized)", img)

    # keluar pakai 'q'
    if cv2.waitKey(10) & 0xFF == ord('q'):
        break

release_all()
cap.release()  
cv2.destroyAllWindows()
