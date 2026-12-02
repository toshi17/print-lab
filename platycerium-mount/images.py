"""README のプレビュー画像を撮る (build.sh が呼ぶ)。表、裏、斜めから見た表を並べた全体と、ピンとスナップの拡大。"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, S, script, FRAMES

LOOSE = ("Pin", "Dowel", "Snap", "SnapTestBoard", "SnapTestFrame")   # 盾に付いていない部品

def snap(out, camera, w=520, h=560, move_away=None):
    """designs/mount.sc を撮る。move_away を渡すと、その体を遠くへ動かしてから撮る (写さない)。"""
    with tempfile.TemporaryDirectory() as d:
        cmd = ["solidcraft-cli", "snapshot"]
        if move_away:
            js = os.path.join(d, "away.json")
            json.dump(script([S("solid.move", bodies=list(move_away), translate=[5000, 0, 0])]), open(js, "w"))
            cmd.append(js)
        cmd += ["--in", "designs/mount.sc", "--out", out, "--width", str(w), "--height", str(h),
                "--no-grid", "--no-axes", "--camera", json.dumps(camera)]
        subprocess.run(cmd, check=True, capture_output=True)

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        front, back, iso = (os.path.join(d, f"{k}.png") for k in ("front", "back", "iso"))
        snap(front, {"target": [0, 10, 8], "yaw": 3.1416, "pitch": -1.45, "distance": 540}, move_away=LOOSE)   # 表 (下から見上げる)
        snap(back, {"target": [0, 10, 8], "yaw": 0, "pitch": 1.45, "distance": 540}, move_away=LOOSE)          # 裏 (壁側)
        snap(iso, {"target": [0, 10, 0], "yaw": 3.1416 + 0.6, "pitch": -0.75, "distance": 540}, move_away=LOOSE)  # 斜めから見た表
        ims = [Image.open(p) for p in (front, back, iso)]
        o = Image.new("RGB", (sum(i.width for i in ims), ims[0].height), "white")
        x = 0
        for i in ims:
            o.paste(i, (x, 0)); x += i.width
        o.save("images/overview.png")
    px = P["W"]/2 + 40
    snap("images/pin.png", {"target": [px, -5, 7], "yaw": -0.5, "pitch": 0.15, "distance": 80}, w=420, h=300,
         move_away=["SnapTestBoard", "SnapTestFrame", "Cross", "Hanger"] + [f"Plate_{k}" for k in ("TR", "TL", "BR", "BL")] + list(FRAMES))

if __name__ == "__main__":
    main()
