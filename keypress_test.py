import pyautogui
import time

print("Tes kontrol keyboard dimulai...")
print("Pastikan jendela Roblox aktif dalam 3 detik!")

# Tunggu 3 detik supaya sempat klik Roblox
time.sleep(3)

# Jalan maju (tekan W selama 2 detik)
print("Maju (W)")
pyautogui.keyDown("w")
time.sleep(2)
pyautogui.keyUp("w")

# Jalan kanan (tekan D selama 1 detik)
print("Kanan (D)")
pyautogui.keyDown("d")
time.sleep(1)
pyautogui.keyUp("d")

# Jalan kiri (tekan A selama 1 detik)
print("Kiri (A)")
pyautogui.keyDown("a")
time.sleep(1)
pyautogui.keyUp("a")

# Lompat (tekan Space sekali)
print("Lompat (Space)")
pyautogui.press("space")

print("Tes selesai!")
