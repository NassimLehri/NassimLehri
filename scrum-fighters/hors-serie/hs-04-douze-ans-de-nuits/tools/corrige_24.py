"""Image 24 : cordon du badge en noir, comme sur les autres images."""
import cv2, numpy as np, glob
f = glob.glob('images/24_*')[0]; im = cv2.imread(f); r = im[492:700, 575:740].astype(np.float32)
m = ((r[..., 0] - r[..., 2]) > 14).astype(np.uint8); m = cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32); a = cv2.GaussianBlur(m, (0, 0), .7)[..., None]
im[492:700, 575:740] = (r * (1 - a) + r.mean(2, keepdims=True) * .62 * a).astype(np.uint8); cv2.imwrite(f, im)
