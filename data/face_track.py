# Track face box every 3 frames with OpenCV Haar cascade; output data/face.json (1080x1920 coords)
import cv2, json
cap = cv2.VideoCapture("footage/footage-30fps.mp4")
casc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
eyes = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_eye.xml")
out, i = [], 0
while True:
    ok, f = cap.read()
    if not ok: break
    if i % 3 == 0:
        g = cv2.cvtColor(cv2.resize(f, (540, 960)), cv2.COLOR_BGR2GRAY)
        fs = casc.detectMultiScale(g, 1.1, 6, minSize=(120, 120))
        if len(fs):
            x, y, w, h = max(fs, key=lambda r: r[2] * r[3])
            out.append({"f": i, "x": int(x*2), "y": int(y*2), "w": int(w*2), "h": int(h*2)})
    i += 1
json.dump({"frames": i, "faces": out}, open("data/face.json", "w"))
xs = [o["x"] for o in out]; ys = [o["y"] for o in out]; r = [o["x"]+o["w"] for o in out]; b = [o["y"]+o["h"] for o in out]
print("detected", len(out), "of", i // 3 + 1)
print("x range", min(xs), max(r), " y range", min(ys), max(b))
print("median box", sorted(xs)[len(xs)//2], sorted(ys)[len(ys)//2], sorted(o['w'] for o in out)[len(out)//2])
