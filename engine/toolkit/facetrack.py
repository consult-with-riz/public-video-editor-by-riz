"""MediaPipe face tracking: face centre and size every frame over the given source spans (seconds), so a vertical crop
can follow Riz smoothly and punch-ins centre on his face. Run from the shoot's working-files folder:
    ../../../engine/toolkit/.venv/bin/python ../../../engine/toolkit/facetrack.py <source video> '[[a, b], ...]'
Writes work/face.json: {fps, size, frames: {frame_index: [cx, cy, w, h]}} in source pixels."""
import json, os, sys, cv2, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
SRC = sys.argv[1]; spans = json.loads(sys.argv[2])
det = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(base_options=BaseOptions(model_asset_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models/blaze_face_short_range.tflite')), min_detection_confidence=.5))
cap = cv2.VideoCapture(SRC); fps = cap.get(cv2.CAP_PROP_FPS); W = cap.get(cv2.CAP_PROP_FRAME_WIDTH); H = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
out = {}
for a, b in spans:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(a * fps))
    for f in range(int(a * fps), int(b * fps) + 1):
        ok, img = cap.read()
        if not ok: break
        small = cv2.resize(img, (960, 540))
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(small, cv2.COLOR_BGR2RGB)))
        if r.detections:
            bb = max(r.detections, key=lambda d: d.bounding_box.width).bounding_box; k = W / 960
            out[f] = [round((bb.origin_x + bb.width / 2) * k), round((bb.origin_y + bb.height / 2) * k), round(bb.width * k), round(bb.height * k)]
os.makedirs('work', exist_ok=True)
json.dump({'fps': fps, 'size': [W, H], 'frames': out}, open('work/face.json', 'w'))
xs = [v[0] for v in out.values()]; ys = [v[1] for v in out.values()]
print(f'{len(out)} frames with a face; centre x {min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)}, face height ~{sorted(v[3] for v in out.values())[len(out)//2]} px')
