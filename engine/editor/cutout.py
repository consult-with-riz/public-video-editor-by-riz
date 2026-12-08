"""Cut people out of a frame of the footage (Apple Vision person segmentation), as a transparent PNG.

Real material without asking the guest for anything: the guests themselves, lifted out of the walk, become the
collage elements of a hero moment.

Usage:  .venv/bin/python -m editor.cutout <video> <seconds> <out.png>
"""
import io
import sys

import numpy as np
from PIL import Image, ImageFilter

from analyzer import media


def person_mask(rgb):
    import Quartz
    import Vision
    from Foundation import NSData
    buf = io.BytesIO()
    Image.fromarray(rgb).save(buf, format='PNG')
    data = NSData.dataWithBytes_length_(buf.getvalue(), len(buf.getvalue()))
    req = Vision.VNGeneratePersonSegmentationRequest.alloc().initWithCompletionHandler_(None)
    req.setQualityLevel_(0)                               # accurate
    Vision.VNImageRequestHandler.alloc().initWithData_options_(data, None).performRequests_error_([req], None)
    pb = req.results()[0].pixelBuffer()
    Quartz.CVPixelBufferLockBaseAddress(pb, 0)
    w, h = Quartz.CVPixelBufferGetWidth(pb), Quartz.CVPixelBufferGetHeight(pb)
    stride = Quartz.CVPixelBufferGetBytesPerRow(pb)
    raw = Quartz.CVPixelBufferGetBaseAddress(pb).as_buffer(stride * h)
    m = np.frombuffer(raw, dtype=np.uint8).reshape(h, stride)[:, :w].copy()
    Quartz.CVPixelBufferUnlockBaseAddress(pb, 0)
    return Image.fromarray(m).resize((rgb.shape[1], rgb.shape[0]), Image.BILINEAR)


def cutout(video, t, out, width=1080):
    info = media.probe(video)
    h = int(round(width * info['height'] / info['width']))
    rgb = media.frame_at(video, t, width, h)
    mask = person_mask(rgb).filter(ImageFilter.GaussianBlur(1.2))
    im = Image.fromarray(rgb).convert('RGBA')
    im.putalpha(mask)
    bbox = mask.point(lambda v: 255 if v > 40 else 0).getbbox()
    if bbox:
        im = im.crop(bbox)
    im.save(out)
    return out, im.size


if __name__ == '__main__':
    print(cutout(sys.argv[1], float(sys.argv[2]), sys.argv[3]))
