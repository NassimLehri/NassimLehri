"""12 et 20 (copies d'images de la saison 2, épisode 3) : les manches du cardigan de Daichi jeune deviennent celles de la chemise blanche,
pour s'accorder au gilet sans manches des autres images de cet épisode. À lancer une seule fois après copie ; la saison 2 n'est pas modifiée."""
import glob, cv2, numpy as np
M = {'12': [([(1108, 349), (1096, 372), (1090, 405), (1088, 440), (1087, 490), (1078, 500), (1078, 516), (1062, 518), (1040, 515), (1018, 508), (1005, 509), (990, 505), (976, 501), (979, 516), (975, 538), (967, 540), (969, 549), (1000, 558), (1010, 568), (1040, 575), (1070, 582), (1105, 586), (1125, 580), (1140, 550), (1150, 500), (1158, 440), (1157, 400), (1150, 375), (1143, 364), (1130, 356)], 6),
            ([(950, 357), (944, 380), (944, 405), (948, 425), (945, 445), (945, 470), (939, 466), (933, 435), (930, 405), (937, 380)], 4)],
     '20': [([(858, 239), (856, 215), (850, 190), (851, 171), (842, 180), (830, 198), (820, 204), (813, 218), (800, 228), (792, 235), (780, 245), (772, 250), (772, 254), (785, 263), (797, 267), (811, 268), (805, 275), (790, 281), (773, 290), (775, 293), (795, 289), (815, 277), (822, 268), (830, 265), (834, 255), (856, 242)], 4),
            ([(985, 159), (990, 185), (991, 205), (990, 222), (994, 230), (1003, 229), (1022, 238), (1030, 250), (1043, 260), (1050, 272), (1060, 281), (1066, 289), (1080, 288), (1086, 280), (1080, 268), (1080, 253), (1068, 235), (1055, 218), (1050, 209), (1035, 198), (1010, 180), (1000, 169)], 5)]}
K = 4
for n, L in M.items():
    f = glob.glob(f'images/{n}_*')[0]; a = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2GRAY).astype(np.float32)
    for p, nb in L:
        m = np.zeros((a.shape[0] * K, a.shape[1] * K), np.uint8); q = np.array(p, np.int32) * K; cv2.fillPoly(m, [q], 255)
        m = cv2.GaussianBlur(m, (0, 0), K * .6); m = cv2.resize(m, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA) / 255.
        a = a.astype(np.float32); s = cv2.bilateralFilter(a, 5, 25, 2)
        a = a * (1 - m) + np.interp(s, [0, 60, 105, 135, 170, 200, 255], [0, 60, 145, 196, 236, 246, 252]).astype(np.float32) * m
        li = np.zeros((a.shape[0] * K, a.shape[1] * K), np.uint8); cv2.polylines(li, [q[:nb]], False, 255, int(K * 1.8), cv2.LINE_AA)  # emmanchure
        li = cv2.resize(li, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA) / 255.; a = a * (1 - li) + 32 * li
    cv2.imwrite(f, cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR))
