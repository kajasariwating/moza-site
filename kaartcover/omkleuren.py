"""Zet een bestaande cover van maak.py (donker) om naar de nieuwe kleuren, als punten.json er niet meer is.
Gebruik: python3 omkleuren.py oud.png nieuw.png
Elke pixel is een mengsel van hooguit twee oude kleuren (zachte randen); we rekenen hetzelfde mengsel uit met de nieuwe kleuren.
De stippen blijven dus precies de echte branden van die week."""
import sys, itertools
import numpy as np
from PIL import Image
OUD = ['#111111', '#2A2A2E', '#55555C', '#FF4D2E', '#FF7AB6', '#E9F25A']  # zee en randen, land, kust, rood, roze, geel
NIEUW = ['#16183A', '#23265A', '#8F95C9', '#FF4D2E', '#EE6AA4', '#FFDD57']
rgb = lambda L: np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in L], np.float32)
O, N = rgb(OUD), rgb(NIEUW)
im = np.array(Image.open(sys.argv[1]).convert('RGB')); u, inv = np.unique(im.reshape(-1, 3), axis=0, return_inverse=True)
p = u.astype(np.float32); best = np.full(len(p), 1e9, np.float32); uit = np.zeros_like(p)
for a, b in itertools.combinations(range(len(O)), 2):
    d = O[b] - O[a]; t = np.clip((p - O[a]) @ d / (d @ d), 0, 1)[:, None]
    e = ((O[a] + t * d - p) ** 2).sum(1); m = e < best - .01
    best[m] = e[m]; uit[m] = (N[a] + t * (N[b] - N[a]))[m]
Image.fromarray(np.rint(uit).astype(np.uint8)[inv.reshape(-1)].reshape(im.shape)).save(sys.argv[2])
print('klaar', sys.argv[2], 'grootste afwijking', round(float(best.max()) ** .5, 1))
