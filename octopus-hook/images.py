"""README のプレビュー画像を撮る (build.sh が呼ぶ)。斜め、正面、回る部分の断面を並べた全体の画像。"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def snap(design, out, camera=None, view=None, w=420, h=560, extra=()):
    cmd = ["solidcraft-cli", "snapshot", "--in", design, "--out", out, "--width", str(w), "--height", str(h), "--no-grid", "--no-axes"]
    cmd += ["--camera", json.dumps(camera)] if camera else ["--view", view]
    subprocess.run(cmd + list(extra), check=True, capture_output=True)

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    from PIL import Image
    color = ["--body", "Hook:color=#c9ced6", "--body", "Body:color=#e07a5f"]
    with tempfile.TemporaryDirectory() as d:
        iso, front, sec = (os.path.join(d, f"{k}.png") for k in ("iso", "front", "sec"))
        snap("designs/octopus-hook.sc", iso, camera={"target": [0, 0, 75], "yaw": 0.35, "pitch": 0.3, "distance": 380}, extra=color)
        snap("designs/octopus-hook.sc", front, view="front", extra=color)
        # 断面: 手前半分 (Y<0) を削って、つばと胴の円錐、軸の穴を見せる
        js, sc = os.path.join(d, "s.json"), os.path.join(d, "s.sc")
        json.dump({"commands": [dict(command="solid.box", params=dict(length=200, width=100, height=200, corner=[-100, -100, -10],
                                                                      operation="cut", targets=["Hook", "Body"]))]}, open(js, "w"))
        subprocess.run(["solidcraft-cli", "run", js, "--in", "designs/octopus-hook.sc", "--save", sc, "--quiet"], check=True)
        snap(sc, sec, camera={"target": [0, 0, 32], "yaw": 0.0, "pitch": 0.0, "distance": 150}, w=360, extra=color)
        ims = [Image.open(p) for p in (iso, front, sec)]
        o = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)), "white")
        x = 0
        for i in ims:
            o.paste(i, (x, 0)); x += i.width
        o.save("images/overview.png")

if __name__ == "__main__":
    main()
