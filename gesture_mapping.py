import cv2
import mediapipe as mp

# Inisialisasi MediaPipe Hands
mpHands = mp.solutions.hands
hands = mpHands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.7)
mpDraw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

# Fungsi cek jari terbuka/tutup
def fingers_up(lmList):
    fingers = []

    # Thumb (jempol) → cek sumbu x
    if lmList[4][1] > lmList[3][1]:
        fingers.append(1)
    else:
        fingers.append(0)

    # 4 jari lainnya → cek sumbu y (ujung jari di atas knuckle)
    tips = [8, 12, 16, 20]
    for tip in tips:
        if lmList[tip][2] < lmList[tip - 2][2]:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers  # [thumb, index, middle, ring, pinky]

while True:
    success, img = cap.read()
    if not success:
        print("Tidak bisa akses kamera")
        break

    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    gesture_text = "Tidak Terdeteksi"

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            lmList = []
            h, w, c = img.shape
            for id, lm in enumerate(handLms.landmark):
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append((id, cx, cy))

            if lmList:
                fingerState = fingers_up(lmList)

                # Mapping gesture → teks
                if fingerState == [0,0,0,0,0]:
                    gesture_text = "✊ Genggam (STOP)"
                elif fingerState == [1,1,1,1,1]:
                    gesture_text = "✋ Tangan Terbuka (Maju)"
                elif fingerState == [0,1,0,0,0]:
                    gesture_text = "👉 Telunjuk (Kanan)"
                elif fingerState == [0,1,0,0,1]:
                    gesture_text = "🤟 Telunjuk + Kelingking (Kiri)"
                elif fingerState == [0,1,1,0,0]:
                    gesture_text = "✌️ Dua Jari (Lompat)"
                else:
                    gesture_text = "Gesture Tidak Dikenali"

            # Gambar landmark tangan
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    # Tampilkan teks gesture di layar
    cv2.putText(img, gesture_text, (10, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1, (0, 255, 0), 3)

    cv2.imshow("Gesture Mapping", img)

    # tekan 'q' untuk keluar
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
