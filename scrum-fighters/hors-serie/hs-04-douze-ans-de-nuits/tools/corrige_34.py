"""Image 34 : cadrage resserré (sans les chaises vides) et trait effacé sur la joue de Jo."""
import cv2, numpy as np
f = 'images/34_Kevin_au_tableau.png'; im = cv2.imread(f); im = cv2.resize(im[0:509, 385:1290], (1344, 756), interpolation=cv2.INTER_LANCZOS4)
m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32([(1096, 296), (1099, 272), (1111, 260), (1117, 265), (1113, 284), (1104, 302)])], 1)
cv2.imwrite(f, cv2.inpaint(im, m, 5, cv2.INPAINT_TELEA))
