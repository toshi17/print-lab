"""README のプレビュー画像を撮る (build.sh が呼ぶ)。部品ごとの画像と、バーに 2 段掛けた全体の画像。"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, script, stack, handle_proxy, layout
import check

def snap(design, out, camera=None, view=None, w=600, h=640):
    cmd = ["solidcraft-cli", "snapshot", "--in", design, "--out", out, "--width", str(w), "--height", str(h), "--no-grid", "--no-axes"]
    cmd += ["--camera", json.dumps(camera)] if camera else ["--view", view]
    subprocess.run(cmd, check=True, capture_output=True)

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    for k, z in (("hanger", 55), ("spacer", 55), ("rack", 85), ("rack_tilted", 85), ("rack_tilted_10", 85), ("link", 85), ("link_short", 67.5)):
        snap(f"designs/{k}.sc", f"images/{k}.png", camera={"target": [0, 15, z], "yaw": 2.5, "pitch": 0.35, "distance": 400})
    for k in ("tip_caps_30", "tip_caps_30_upright"):
        snap(f"designs/{k}.sc", f"images/{k}.png",
             camera={"target": [0, 0, 8], "yaw": 2.6, "pitch": 0.45, "distance": 255})
    snap("designs/lift_clip.sc", "images/lift_clip.png",
         camera={"target": [0, 45, 107], "yaw": 2.6, "pitch": 0.45, "distance": 100})
    snap("designs/hanger_with_spacer_lock.sc", "images/spacer_lock.png",
         camera={"target": [0, 48, 6], "yaw": 0.9, "pitch": -0.25, "distance": 245})
    # 全体: バー、フック、ラック、繋ぎ、ラックと、両方の段のスリッパの代わりの形
    c = stack(P, 2) + handle_proxy(0, P)
    prongs = [z + P["hook_top"] for k, t, z in layout(P, 2) if k == "rack"]
    for i, pz in enumerate(prongs):
        c += check.slipper(pz, 0, f"S{i}_")
    c.append(dict(command="appearance.assign", params=dict(bodies=[f"H_{b}{s}" for b in ("Bar", "Upper") for s in ("", "LegL", "LegR")], color="#e8e2d0")))
    c.append(dict(command="appearance.assign", params=dict(
        bodies=[f"S{i}_{k}{s}" for i in range(len(prongs)) for k in ("Sole", "Cover", "Toe") for s in "RL"], color="#d98c5f", opacity=0.4)))
    with tempfile.TemporaryDirectory() as d:
        js, sc = os.path.join(d, "v.json"), os.path.join(d, "v.sc")
        json.dump(script(c), open(js, "w"))
        subprocess.run(["solidcraft-cli", "run", js, "--save", sc, "--quiet"], check=True)
        front, side = os.path.join(d, "a.png"), os.path.join(d, "b.png")
        snap(sc, front, camera={"target": [0, 25, -320], "yaw": 2.6, "pitch": 0.25, "distance": 1400}, w=480)
        snap(sc, side, view="right", w=300)
        from PIL import Image
        a, b = Image.open(front), Image.open(side)
        o = Image.new("RGB", (a.width + b.width, a.height), "white")
        o.paste(a, (0, 0)); o.paste(b, (a.width, 0))
        o.save("images/overview.png")

if __name__ == "__main__":
    main()
