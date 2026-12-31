"""08 : numéro effacé sur la plaque de la chambre. À lancer une seule fois après installation."""
import glob, cv2, numpy as np
f = glob.glob('images/08_*')[0]; a = cv2.imread(f); m = np.zeros(a.shape[:2], np.uint8); cv2.fillPoly(m, [np.array([(1216, 187), (1235, 180), (1236, 199), (1217, 205)])], 255); cv2.imwrite(f, cv2.inpaint(a, m, 4, cv2.INPAINT_TELEA))
