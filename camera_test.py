import cv2
import sys

print("🔍 Camera Diagnostic Tool\n")

# Try different backends
backends = [
    (cv2.CAP_DSHOW, "DirectShow"),
    (cv2.CAP_MSMF, "MSMF"),
    (cv2.CAP_V4L2, "V4L2"),
]

found_camera = False

for backend, name in backends:
    print(f"🔎 Trying {name} backend...")
    for index in range(5):
        try:
            cap = cv2.VideoCapture(index + backend * 1000)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"✅ SUCCESS: Camera found at index {index} using {name} backend")
                    print(f"   Frame shape: {frame.shape}")
                    print(f"   FPS: {cap.get(cv2.CAP_PROP_FPS)}")
                    cap.release()
                    found_camera = True
                    break
                cap.release()
        except:
            pass
    if found_camera:
        break

if not found_camera:
    print("\n❌ No working camera found with standard backends")
    print("Trying alternative method...")
    
    # Try without specific backend
    for index in range(5):
        try:
            cap = cv2.VideoCapture(index)
            if cap.isOpened():
                print(f"Camera detected at index {index} (no backend specified)")
                cap.release()
        except:
            pass

print("\n✅ Diagnostic complete")
