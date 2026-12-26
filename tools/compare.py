"""Is the 4K film the one that was approved? Every picture against the preview, both made small.   python3 tools/compare.py FILM_4K PREVIEW   (numpy, ffmpeg)"""
import subprocess, sys, numpy as np
W, H = 135, 240
read = lambda f: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-an", "-vf", f"scale={W}:{H}:flags=area,format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W, 3).astype(np.float32)
a, b = map(read, sys.argv[1:3]); same = len(a) == len(b); n = min(len(a), len(b)); d = np.abs(a[:n] - b[:n]).mean((1, 2, 3)); usual = float(np.median(d)); places = []
for i in np.flatnonzero(d > max(2.5, 3 * usual)):
    if places and i - places[-1][1] <= 3: places[-1][1] = int(i)
    else: places.append([int(i), int(i)])
sa, sb = (np.abs(np.diff(x[:n], axis=0)).mean((1, 2, 3)) for x in (a, b)); jumps = [int(i) + 1 for i in np.flatnonzero(sa > sb * 1.35 + 0.6)]
print(f"{len(a)} and {len(b)} pictures | usual difference {usual:.2f}, largest {d.max():.2f} | look at these pictures: {places or 'none'} | new jumps: {jumps or 'none'}")
sys.exit(0 if same and not places and not jumps else 1)
