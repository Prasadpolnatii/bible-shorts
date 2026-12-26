"""Watch, fetch and put together a render on GitHub's computers. Needs the GitHub command line tool `gh`, logged in.

    python3 tools/render.py status RUN [RUN ...]         how far it is, and which computer drew what in how many minutes
    python3 tools/render.py fetch  RUN DIR               download the finished pieces that are not in DIR yet
    python3 tools/render.py row    FILM WIDTH DIR [DIR ...]   one unbroken row of pieces into FILM/out/WIDTH/film; the later DIR wins
    python3 tools/render.py halves RUN                   a "list" for render.json: the pieces still being drawn, in halves, for free computers

After "row":  cd FILM && bash scripts/join.sh WIDTH
"""
import concurrent.futures as cf, datetime as D, glob, json, os, pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def sh(*a, **k):
    return subprocess.run(a, capture_output=True, **k)


def repo():
    if os.environ.get("REPO"): return os.environ["REPO"]
    m = re.search(r"([^/:]+/[^/]+?)(\.git)?/?$", sh("git", "config", "--get", "remote.origin.url", cwd=ROOT, text=True).stdout.strip())
    return m[1] if m else sys.exit("no GitHub remote: set REPO=owner/name")


def pages(path, key):
    out, page = [], 1
    while True:
        r = sh("gh", "api", f"repos/{repo()}/{path}?per_page=100&page={page}", text=True)
        if r.returncode: sys.exit(r.stderr.strip())
        got = json.loads(r.stdout); got = got[key] if key else got; out += got; page += 1
        if len(got) < 100: return out


def pieces(run):
    out = []
    for j in pages(f"actions/runs/{run}/jobs", "jobs"):
        m = re.search(r"Piece (\S+) \(pictures (\d+) to (\d+)\)", j["name"])
        if m: out.append(dict(n=m[1], a=int(m[2]), b=int(m[3]), state=j["status"], end=j["conclusion"], t0=j["started_at"], t1=j["completed_at"], on=(j.get("runner_name") or "").replace("GitHub Actions ", ""), id=j["id"]))
    return out


def minutes(p):
    t = lambda s: D.datetime.fromisoformat(s.replace("Z", "+00:00"))
    return ((t(p["t1"]) if p["t1"] else D.datetime.now(D.timezone.utc)) - t(p["t0"])).total_seconds() / 60


def processor(p):      # GitHub shows the log only when the piece is finished
    m = re.search(r"Model name:\s*(.+)", sh("gh", "api", f"repos/{repo()}/actions/jobs/{p['id']}/logs", text=True).stdout); return re.sub(r"\(R\)|\(TM\)| CPU| Processor| \d+-Core", "", m[1]).strip() if m else "?"


def status(runs):
    P = [p for r in runs for p in pieces(r)]; done = [p for p in P if p["end"] == "success"]; now = [p for p in P if p["state"] == "in_progress"]
    bad = [p for p in P if p["end"] not in (None, "success", "cancelled")]; wait = [p for p in P if p["state"] not in ("completed", "in_progress")]
    size = lambda L: sum(p["b"] - p["a"] + 1 for p in L)
    print(f"{len(done)} pieces done ({size(done)} of {size(P)} pictures), {len(now)} being drawn, {len(wait)} waiting, {len(bad)} failed {[p['n'] for p in bad] or ''}")
    if done and (now or wait):
        each = sum(map(minutes, done)) / size(done); left = sum(max(1, each * size([p]) - minutes(p)) for p in now) + each * size(wait)
        end = D.datetime.now(D.timezone(D.timedelta(hours=5, minutes=30))) + D.timedelta(minutes=left / max(1, len(now)) + 5); print(f"about {left / max(1, len(now)):.0f} minutes of drawing left, ready about {end:%-I:%M %p} IST, without the checks")
    print("\n| Computer | Processor | From | Minutes |\n| --- | --- | --- | ---: |")
    with cf.ThreadPoolExecutor(6) as ex: kinds = dict(zip([p["id"] for p in done], ex.map(processor, done)))
    for p in sorted(done + now, key=lambda p: p["t0"]): s = p["a"] / 30; print(f"| {p['on']} | {kinds.get(p['id'], 'drawing now')} | {int(s) // 60}:{int(s) % 60:02d} | {minutes(p):.0f} |")


def fetch(run, folder):
    """From the release "render-RUN" (pieces and, for a whole render, the joined film); not from the artifact storage, which some networks block."""
    d = pathlib.Path(folder); d.mkdir(parents=True, exist_ok=True)
    r = sh("gh", "api", f"repos/{repo()}/releases/tags/render-{run}", text=True)
    if r.returncode: sys.exit(f"no release render-{run} yet, or it is deleted: {r.stderr.strip()}")
    todo = [a for a in pages(f"releases/{json.loads(r.stdout)['id']}/assets", None) if a["name"].endswith(".mp4") and a["state"] == "uploaded" and not ((d / a["name"]).exists() and (d / a["name"]).stat().st_size == a["size"])]
    def one(a):
        t = d / (a["name"] + ".part")
        with open(t, "wb") as f: r = subprocess.run(["gh", "api", "-H", "Accept: application/octet-stream", f"repos/{repo()}/releases/assets/{a['id']}"], stdout=f, stderr=subprocess.PIPE, text=True)
        if r.returncode or t.stat().st_size != a["size"]: t.unlink(); return f"{a['name']}: {r.stderr.strip()[:200]}"
        t.rename(d / a["name"])
    with cf.ThreadPoolExecutor(4) as ex: failed = [n for n in ex.map(one, todo) if n]
    print(f"{len(list(d.glob('[0-9]*.mp4')))} pieces in {d}" + (f", try again: {failed}" if failed else "")); sys.exit(bool(failed))


def row(film, width, dirs):
    S = json.loads((ROOT / film / "src/score.json").read_text()); last = round(S["duration"] * S["fps"]) - 1; at = {}
    count = lambda f: int(sh("ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f, text=True).stdout.strip().strip(",") or 0)
    for k, d in enumerate(dirs):
        F = sorted(glob.glob(f"{d}/[0-9]*.mp4"))
        with cf.ThreadPoolExecutor(4) as ex:
            for f, c in zip(F, ex.map(count, F)): c and at.setdefault(int(pathlib.Path(f).stem), []).append((-k, int(pathlib.Path(f).stem) + c - 1, f))
    good = {last + 1: []}                                   # from the end backwards: which pieces lead on to the last picture
    for a in sorted(at, reverse=True):
        for _, b, f in sorted(at[a]):
            if b + 1 in good: good[a] = [(a, f)] + good[b + 1]; break
    if 0 not in good:
        have = {x for a, L in at.items() for _, b, _ in L for x in range(a, b + 1)}; miss = [x for x in range(last + 1) if x not in have]
        sys.exit(f"not complete: {len(miss)} pictures are missing, the first ones are {miss[:12]}" if miss else "every picture is there, but the pieces do not fit together")
    with tempfile.TemporaryDirectory() as t:                # copy first: a piece may lie in the folder that is filled now
        for a, f in good[0]: shutil.copy(f, f"{t}/{a:05d}.mp4")
        out = ROOT / film / "out" / str(width) / "film"; out.mkdir(parents=True, exist_ok=True); [f.unlink() for f in out.glob("*.mp4")]
        for f in glob.glob(t + "/*.mp4"): shutil.move(f, out)
    print(f"{len(good[0])} pieces, pictures 0 to {last}, in {out}")


def halves(run):
    L = []
    for p in pieces(run):
        if p["state"] == "in_progress" and p["b"] - p["a"] >= 5: m = (p["a"] + p["b"]) // 2; L += [{"n": f"{p['n']}a", "from": p["a"], "to": m}, {"n": f"{p['n']}b", "from": m + 1, "to": p["b"]}]
    print(json.dumps(L))


a = sys.argv[1:]
if len(a) > 1 and a[0] == "status": status(a[1:])
elif len(a) == 3 and a[0] == "fetch": fetch(*a[1:])
elif len(a) > 3 and a[0] == "row": row(a[1], a[2], a[3:])
elif len(a) == 2 and a[0] == "halves": halves(a[1])
else: sys.exit(__doc__)
