"""README のプレビュー画像を撮る (build.sh が呼ぶ)。表、裏、斜めから見た表を並べた全体と、ピンの拡大。"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P

def snap(out, camera, w=520, h=560, hide=()):
    cmd = ["solidcraft-cli", "snapshot", "--in", "designs/mount.sc", "--out", out, "--width", str(w), "--height", str(h),
           "--no-grid", "--no-axes", "--camera", json.dumps(camera)]
    for b in hide:
        cmd += ["--body", f"{b}:opacity=0"]
    subprocess.run(cmd, check=True, capture_output=True)

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    from PIL import Image
    loose = ("Pin", "Dowel", "Snap", "SnapTestBoard", "SnapTestFrame")
    with tempfile.TemporaryDirectory() as d:
        front, back, iso = (os.path.join(d, f"{k}.png") for k in ("front", "back", "iso"))
        snap(front, {"target": [0, 0, 8], "yaw": 3.1416, "pitch": -1.45, "distance": 520}, hide=loose)   # 表 (下から見上げる)
        snap(back, {"target": [0, 0, 8], "yaw": 0, "pitch": 1.45, "distance": 520}, hide=loose)          # 裏 (壁側)
        snap(iso, {"target": [0, 0, 0], "yaw": 3.1416 + 0.6, "pitch": -0.75, "distance": 520}, hide=loose)       # 斜めから見た表
        ims = [Image.open(p) for p in (front, back, iso)]
        o = Image.new("RGB", (sum(i.width for i in ims), ims[0].height), "white")
        x = 0
        for i in ims:
            o.paste(i, (x, 0)); x += i.width
        o.save("images/overview.png")
    px = P["W"]/2 + 40
    snap("images/pin.png", {"target": [px, 15, 7], "yaw": -0.5, "pitch": 0.15, "distance": 60}, w=360, h=300)

if __name__ == "__main__":
    main()
