"""README のプレビュー画像を撮る (build.sh が呼ぶ)。
overview.png: 組んだ状態を斜め、正面、手前半分を切った断面 (ネジのつなぎ目) で並べる。
parts.png: 3 つの部品を刷る向きで並べる。"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# STEP に書き出すと "Body" という名前の体は別の名前になるので、書き出す前に Tako に変える
COLOR = {"Hook": "#c9ced6", "Tako": "#e07a5f", "Base": "#81b29a"}
RENAME = [dict(command="body.rename", params=dict(body="Body", name="Tako"))]

def snap(design, out, camera=None, view=None, w=420, h=560, bodies=tuple(COLOR)):
    cmd = ["solidcraft-cli", "snapshot", "--in", design, "--out", out, "--width", str(w), "--height", str(h), "--no-grid", "--no-axes"]
    cmd += ["--camera", json.dumps(camera)] if camera else ["--view", view]
    for b in bodies:
        cmd += ["--body", f"{b}:color={COLOR[b]}"]
    subprocess.run(cmd, check=True, capture_output=True)

def run(cmds, src, dst):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({"commands": cmds}, f)
    subprocess.run(["solidcraft-cli", "run", f.name, "--in", src, "--out", dst, "--quiet"], check=True)
    os.unlink(f.name)

def row(paths, out):
    from PIL import Image
    ims = [Image.open(p) for p in paths]
    o = Image.new("RGB", (sum(i.width for i in ims), max(i.height for i in ims)), "white")
    x = 0
    for i in ims:
        o.paste(i, (x, 0)); x += i.width
    o.save(out)

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    with tempfile.TemporaryDirectory() as d:
        iso, front, sec = (os.path.join(d, f"{k}.png") for k in ("iso", "front", "sec"))
        asm = os.path.join(d, "assembly.step")
        run(RENAME, "designs/assembly.sc", asm)
        snap(asm, iso, camera={"target": [0, 0, 78], "yaw": 0.35, "pitch": 0.3, "distance": 380})
        snap(asm, front, view="front")
        # 断面: 手前半分 (Y<0) を削って、軸、筒の穴、ネジのつなぎ目を見せる
        sc = os.path.join(d, "s.step")
        run([dict(command="solid.box", params=dict(length=200, width=100, height=300, corner=[-100, -100, -10],
                                                   operation="cut", targets=["Hook", "Body", "Base"]))] + RENAME, "designs/assembly.sc", sc)
        snap(sc, sec, camera={"target": [0, 0, 32], "yaw": 0.0, "pitch": 0.0, "distance": 130}, w=360)
        row([iso, front, sec], "images/overview.png")
        # 部品を刷る向きで (ベッドの上の置き方)
        shots = []
        for k, cam in (("hook", {"target": [90, 90, 4], "yaw": 0.6, "pitch": 0.7, "distance": 300}),
                       ("body", {"target": [90, 90, 20], "yaw": 0.6, "pitch": 0.5, "distance": 250}),
                       ("base", {"target": [90, 90, 13], "yaw": 0.6, "pitch": 0.3, "distance": 110})):
            # STEP に書き出してから撮る (設計ファイルのままだと、動かした体に付いてこないスケッチの線が写る)
            ps = os.path.join(d, f"p_{k}.step")
            with open(f"scripts/{k}_print.json") as f:
                run(json.load(f)["commands"] + (RENAME if k == "body" else []), f"designs/{k}.sc", ps)
            png = os.path.join(d, f"p_{k}.png")
            snap(ps, png, camera=cam, w=400, h=360, bodies=({"hook": "Hook", "body": "Tako", "base": "Base"}[k],))
            shots.append(png)
        row(shots, "images/parts.png")

if __name__ == "__main__":
    main()
