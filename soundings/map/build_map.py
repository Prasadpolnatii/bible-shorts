"""Central Mediterranean. Terrain Tiles (AWS), Natural Earth 1:10m."""
import concurrent.futures as cf, io, json, math, os, struct, subprocess, sys, zipfile
import cv2, numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

CACHE, OUT = sys.argv[1], sys.argv[2]
DEM = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"; NE = "https://naturalearth.s3.amazonaws.com/10m_physical/{}.zip"
mx = lambda lon: (np.asarray(lon, float) + 180) / 360
def my(lat):
    s = np.sin(np.radians(lat)); return 0.5 - np.log((1 + s) / (1 - s)) / (4 * math.pi)


def fetch(z, tiles):
    os.makedirs(f"{CACHE}/dem", exist_ok=True); todo = [(DEM.format(z=z, x=x, y=y), f"{CACHE}/dem/{z}_{x}_{y}.png") for x, y in tiles]; todo = [q for q in todo if not (os.path.exists(q[1]) and os.path.getsize(q[1]) > 80)]
    def run(ch):
        if ch: subprocess.run(["curl", "-s", "-f", "--retry", "5", "--retry-all-errors", "-m", "600", "-K", "-"], input="".join(f'url = "{u}"\noutput = "{f}"\n' for u, f in ch).encode())
    with cf.ThreadPoolExecutor(8) as ex: list(ex.map(run, [todo[i::8] for i in range(8)]))
    missing = [f for _, f in todo if not os.path.exists(f)]
    if missing: raise SystemExit(f"{len(missing)} height tiles missing, e.g. {missing[:3]}")


def heights(z, lon, lat):
    n = 2 ** z; px, py = mx(lon) * n * 256, my(lat) * n * 256; x0, x1, y0, y1 = int(px.min() // 256), int(px.max() // 256), int(py.min() // 256), int(py.max() // 256); fetch(z, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)])
    def tile(x, y): a = np.asarray(Image.open(f"{CACHE}/dem/{z}_{x}_{y}.png").convert("RGB")).astype("f"); return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    m = np.concatenate([np.concatenate([tile(x, y) for x in range(x0, x1 + 1)], 1) for y in range(y0, y1 + 1)], 0); return cv2.remap(m, (px - x0 * 256 - 0.5).astype("f"), (py - y0 * 256 - 0.5).astype("f"), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def shapes(name):
    """Every line of a Natural Earth layer as lists of (lon, lat), with its attributes."""
    import shapefile
    f = f"{CACHE}/{name}.zip"
    if not (os.path.exists(f) and os.path.getsize(f) > 1000): subprocess.run(["curl", "-s", "-f", "-L", "--retry", "5", "-m", "600", "-o", f, NE.format(name)], check=True)
    z = zipfile.ZipFile(f); r = shapefile.Reader(shp=io.BytesIO(z.read(name + ".shp")), dbf=io.BytesIO(z.read(name + ".dbf")), shx=io.BytesIO(z.read(name + ".shx")), encoding="utf8", encodingErrors="replace")
    for q in r.iterShapeRecords():
        p = q.shape.points; cut = list(q.shape.parts) + [len(p)]
        for a, b in zip(cut, cut[1:]): yield np.array(p[a:b], float), q.record.as_dict()

w,h=3600,2600
x,y=np.meshgrid(np.arange(w,dtype='f')/150+8,44-np.arange(h,dtype='f')/150)
e=heights(7,x,y)
land=np.zeros((h,w),np.uint8)
river=land.copy()
for name,out in [('land',land),('rivers_lake_centerlines',river)]:
    for a,_ in shapes('ne_10m_'+name):
        if a[:,0].min()>32 or a[:,0].max()<8 or a[:,1].max()<26 or a[:,1].min()>44:continue
        pts=np.int32((a-[8,44])*[150,-150])
        if name=='land':cv2.fillPoly(out,[pts],255)
        else:cv2.polylines(out,[pts],False,255,2)
dy,dx=np.gradient(gaussian_filter(e,1.4))
shade=np.clip(132+2*dx-2*dy,20,250)
coast=cv2.morphologyEx(land,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
topo=(np.cos(e*.025)*0.5+0.5)**6
v=np.where(land>0,shade*.72+60,shade*.32+25+e*.012)+topo*30
Image.fromarray(np.uint8(np.stack([land,np.clip(v,0,255),np.maximum(coast,river)],2))).save(OUT+'/chart.png')
