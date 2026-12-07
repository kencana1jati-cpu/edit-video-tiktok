# Person matte with MediaPipe selfie_multiclass; writes grayscale matte frames to stdout (raw) or test PNGs.
import sys, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
opts = vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path="data/models/selfie_multiclass_256x256.tflite"),
                                    running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True)
seg = vision.ImageSegmenter.create_from_options(opts)
cap = cv2.VideoCapture("footage/footage-30fps.mp4")
mode = sys.argv[1]  # "test" or "raw"
test_frames = {225, 450, 675, 960, 1179}
i = 0
while True:
    ok, f = cap.read()
    if not ok: break
    rgb = cv2.cvtColor(f, cv2.COLOR_BGR2RGB)
    r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(i * 1000 / 30))
    bg = r.confidence_masks[0].numpy_view()
    m = np.clip(1.0 - bg, 0, 1)
    m = cv2.resize(m, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR) if m.shape[:2] != f.shape[:2] else m
    # refine edges with guided filter on the full-res frame
    try:
        m = cv2.ximgproc.guidedFilter(f, m.astype(np.float32), 8, 1e-3)
    except AttributeError:
        pass
    m8 = (np.clip(m, 0, 1) * 255).astype(np.uint8)
    if mode == "raw":
        sys.stdout.buffer.write(m8.tobytes())
    elif i in test_frames:
        cut = f.copy(); cut[m8 < 128] = (255, 0, 255)
        cv2.imwrite(f"/tmp/claude-0/s/136874181485/scratchpad/seg_{i}.jpg", cv2.resize(np.hstack([cut, cv2.cvtColor(m8, cv2.COLOR_GRAY2BGR)]), (1080, 960)))
        if i == max(test_frames): break
    i += 1
