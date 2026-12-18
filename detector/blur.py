"""Linear motion blur, as a pan-tilt sweep produces it.

A pure camera rotation moves every pixel by nearly the same amount (fx * rate * exposure), so a sweep is
well modelled by one straight-line kernel over the whole frame. The kernel is centred, so labels stay at
the mid-exposure position: no label change is needed.

Rough sizes at fx = 988 px: 90 deg/s pan for 30 ms (indoor auto-exposure) = 46 px; for 10 ms = 15 px.
"""
import math
import random

import cv2
import numpy as np


def motion_blur(img, length, angle_deg):
    """Blur img along angle_deg (0 = horizontal) over length pixels."""
    if length < 1.5:
        return img
    n = int(math.ceil(length)) | 1
    k = np.zeros((n, n), np.float32)
    c, r = n // 2, (length - 1) / 2
    dx, dy = r * math.cos(math.radians(angle_deg)), r * math.sin(math.radians(angle_deg))
    s = 8  # draw at 8x subpixel precision for short or diagonal kernels
    cv2.line(k, (round((c - dx) * s), round((c - dy) * s)), (round((c + dx) * s), round((c + dy) * s)),
             1.0, 1, cv2.LINE_AA, shift=3)
    k /= k.sum()
    return cv2.filter2D(img, -1, k, borderType=cv2.BORDER_REFLECT)


def random_sweep_blur(img, p=0.5, max_len=48.0, min_len=2.0):
    """Training augmentation: with probability p, a log-uniform length; mostly pan, some tilt, some any angle."""
    if random.random() >= p:
        return img
    length = math.exp(random.uniform(math.log(min_len), math.log(max_len)))
    u = random.random()
    if u < 0.6:
        ang = random.uniform(-10, 10)  # pan
    elif u < 0.85:
        ang = 90 + random.uniform(-10, 10)  # tilt
    else:
        ang = random.uniform(0, 180)  # combined moves, robot driving, handheld
    return motion_blur(img, length, ang)
