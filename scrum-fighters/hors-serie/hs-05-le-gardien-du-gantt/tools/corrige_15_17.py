"""15 : fausses lettres effacées sur la bague du stylo. 17 : pantalon de Paul en jean, comme sur la 16. À lancer une seule fois après installation."""
import glob, cv2, numpy as np
f = glob.glob('images/15_*')[0]; a = cv2.imread(f); m = np.zeros(a.shape[:2], np.uint8)
cv2.fillPoly(m, [np.array([[491, 557], [512, 566], [499, 604], [479, 596]])], 255)
g = a[..., 2] > 95; m[~g & (m == 0)] = 0
b = cv2.inpaint(a, cv2.dilate(((cv2.morphologyEx(a[..., 2], cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)).astype(int) - a[..., 2] > 18) & (m > 0)).astype(np.uint8) * 255, np.ones((3, 3), np.uint8)), 4, cv2.INPAINT_TELEA)
cv2.imwrite(f, b)
f = glob.glob('images/17_*')[0]; a = cv2.imread(f).astype(np.float32); m = np.zeros(a.shape[:2], np.uint8)
cv2.fillPoly(m, [np.array([[90, 640], [215, 600], [300, 600], [313, 632], [313, 756], [90, 756]])], 1)
brun = (a[..., 2] - a[..., 0] > 6) & (a[..., 2] - a[..., 1] > 2) & (a.max(2) < 125)
k = cv2.morphologyEx((brun & (m > 0)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); k = cv2.dilate(k, np.ones((15, 15), np.uint8)) & ((a[..., 2] - a[..., 0] > -3) & (a[..., 2] - a[..., 1] > -3) & (a.max(2) < 130) & (m > 0)).astype(np.uint8) | k; k = cv2.GaussianBlur(k.astype(np.float32), (0, 0), 1)[..., None]
L = a.mean(2, keepdims=True); cv2.imwrite(f, (a * (1 - k) + L * np.array([1.5, 1.08, .8]) * k).clip(0, 255).astype(np.uint8))
