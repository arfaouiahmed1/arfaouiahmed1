"""Turn the portrait photo into a grid of ASCII characters and tones."""
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]

OUTLINE = [(122, 205), (124, 140), (142, 95), (180, 68), (215, 63), (265, 75), (298, 115), (307, 160), (303, 213),
           (314, 212), (316, 262), (303, 272), (292, 315), (345, 335), (415, 370), (445, 460), (0, 460), (0, 366),
           (36, 350), (36, 325), (90, 297), (138, 281), (138, 272), (124, 250), (121, 222), (133, 214)]


# Standard 70-step ramp, darkest first, as used by the ascii-art skill (github.com/neethanwu/ascii-art).
RAMP = ' .`^",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$'


def ascii_portrait(cols=112, rows=66):
    """Return characters and tone (0 dark to 1 bright, -1 outside the person) for each cell."""
    image = cv2.imread(str(ROOT / 'scripts/portrait-source.jpg'))
    h, w = image.shape[:2]
    # GrabCut, seeded with a hand-traced outline of this photo (460 px coordinates).
    # Retrace OUTLINE if you replace scripts/portrait-source.jpg.
    outline = (np.array(OUTLINE) * (w / 460, h / 460)).astype(np.int32)
    inside = cv2.fillPoly(np.zeros((h, w), np.uint8), [outline], 1)
    edge = np.ones((15, 15), np.uint8)
    mask = np.full((h, w), cv2.GC_BGD, np.uint8)
    mask[cv2.dilate(inside, edge) == 1] = cv2.GC_PR_BGD
    mask[inside == 1] = cv2.GC_PR_FGD
    mask[cv2.erode(inside, edge, iterations=2) == 1] = cv2.GC_FGD
    cv2.grabCut(image, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
    person = np.isin(mask, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)

    top, bottom, left, right = int(h * .10), int(h * .90), int(w * .13), int(w * .83)
    gray = cv2.bilateralFilter(cv2.cvtColor(image, cv2.COLOR_BGR2GRAY), 9, 30, 9)
    gray = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(4, 4)).apply(gray)
    gray = cv2.addWeighted(gray, 1.6, cv2.GaussianBlur(gray, (0, 0), 5), -.6, 0).astype(np.float32)
    # Fade the clothing (everything low down except the neck) so the face leads.
    fade = np.zeros((h, w), np.float32)
    fade[int(h * .66):] = 1
    neck = (np.array([(150, 290), (290, 290), (268, 420), (215, 445), (165, 405)]) * (w / 460, h / 460)).astype(np.int32)
    cv2.fillPoly(fade, [neck], 0)
    fade = cv2.GaussianBlur(fade, (0, 0), 7)
    face = np.percentile(gray[int(h * .2):int(h * .65), int(w * .32):int(w * .64)], (4, 98))
    tone = np.clip((gray - face[0]) / (face[1] - face[0]), 0, 1) * (1 - .65 * fade)
    small = cv2.resize(tone[top:bottom, left:right], (cols, rows), interpolation=cv2.INTER_AREA)
    keep = cv2.resize(person[top:bottom, left:right].astype(np.float32), (cols, rows), interpolation=cv2.INTER_AREA)
    # An S-curve pushes hair and shadow down and highlights up, so the face keeps its shape.
    spread = np.clip((small - .06) / .9, 0, 1)
    tone = spread ** 1.35 * (1 - .22 * np.sin(np.pi * spread))
    chars = np.array(list(RAMP))[9 + (tone * (len(RAMP) - 10)).astype(int)]
    inside = keep > .5
    return np.where(inside, chars, ' '), np.where(inside, tone, -1)
