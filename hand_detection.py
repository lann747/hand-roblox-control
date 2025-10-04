import cv2
import mediapipe as mp

# Inisialisasi modul MediaPipe Hands
mpHands = mp.solutions.hands
hands = mpHands.Hands(
    static_image_mode=False,     # False → untuk realtime video
    max_num_hands=2,            # bisa deteksi hingga 2 tangan
    min_detection_confidence=0.7, 
    min_tracking_confidence=0.7
)
mpDraw = mp.solutions.drawing_utils  # untuk menggambar titik & koneksi tangan

# Akses kamera
cap = cv2.VideoCapture(0)

while True:
    success, img = cap.read()
    if not success:
        print("Tidak bisa akses kamera")
        break

    # Konversi BGR (OpenCV) → RGB (MediaPipe)
    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    # Jika ada tangan terdeteksi
    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            # Gambar titik dan garis koneksi di tangan
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

    # Tampilkan hasil di jendela
    cv2.imshow("Hand Detection", img)

    # Tekan 'q' untuk keluar dari program
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Lepaskan kamera & tutup semua window
cap.release()
cv2.destroyAllWindows()
