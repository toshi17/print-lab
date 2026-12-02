"""組んだ状態の当たりを確かめる (build.sh が呼ぶ)。
designs/assembly.sc (掛けたときの位置に 3 つの部品を置いたもの) で、胴を軸のまわりに回しながら測る:
- 胴とフック: 筒の穴と軸の隙間。bore_clr 以上空いていること (回るとき軸にこすれない)。
- 胴と base: 胴の下の面がつばの上の面に乗る (接して 0)。重ならないこと。足と連結の輪が当たらないこと。
足は 4 本 (90 度ごと) なので、0 から 90 度までを見る。
角棒用のフック: 角棒を上に乗せた位置から、奥の返しの下まで下げて奥へ抜く道筋で当たらないこと (逆にたどって掛ける)。
もう 1 つ、フックと base のネジ: オスとメスの山が重ならないこと (ネジの山の位置は回す角度で変わるので、
base をネジのピッチの分だけ下げながら、重なりの一番小さいところを見る)。"""
import json, math, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, bar_geom, bar_proxy

def run(cmds, design="designs/assembly.sc"):
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "c.json")
        json.dump({"commands": cmds}, open(js, "w"))
        out = subprocess.run(["solidcraft-cli", "run", js, "--in", design, "--results", "--quiet"],
                             capture_output=True, text=True, check=True)
    return [r for r in json.loads(out.stdout) if isinstance(r, dict) and ("near" in r or "overlaps" in r)]

def body_rows(angles):
    cmds, prev = [], 0
    for a in angles:
        cmds.append(dict(command="solid.move", params=dict(bodies=["Body"], axis=[0, 0, 1], angle=f"{a - prev} deg", origin=[0, 0, 0])))
        for other in ("Hook", "Base"):
            cmds.append(dict(command="inspect.clearance", params=dict(bodies=["Body"], against=[other], nearest=1)))
        prev = a
    res = run(cmds)
    rows = []
    for i, a in enumerate(angles):
        r_hook, r_base = res[2*i], res[2*i + 1]
        gap = lambda r, o: r["nearest"]["Body"][0]["distance_mm"] if r.get("nearest", {}).get("Body") else None
        ov = sum(o["volume_mm3"] for r in (r_hook, r_base) for o in r.get("overlaps", []))
        rows.append((a, gap(r_hook, "Hook"), gap(r_base, "Base"), ov))
    return rows

def thread_overlap():
    """base をネジの 1 ピッチの間で下げながら (山の位置が合うところを探す)、フックと base の重なりの一番小さいところ。"""
    n = 15
    cmds = []
    for i in range(n):
        if i:
            cmds.append(dict(command="solid.move", params=dict(bodies=["Base"], translate=[0, 0, -P["thread_p"]/n])))
        cmds.append(dict(command="inspect.clearance", params=dict(bodies=["Hook"], against=["Base"])))
    res = run(cmds)
    return min(sum(o["volume_mm3"] for o in r.get("overlaps", [])) for r in res)

def bar_fit():
    """角棒用のフック (designs/hook_bar.sc) に角棒を入れて、掛けたときと掛ける途中の当たりを測る。
    掛け方: 角棒を、上に乗せた位置から bar_lip + bar_clr だけ下げ (奥の返しの下)、そこから奥 (+X) へ抜く。逆にたどれば掛けられる。"""
    g = bar_geom(P)
    drop = -(P["bar_lip"] + P["bar_clr"])
    steps = [("掛けたとき", 0.0, 0.0), ("返しの下まで下げる", drop/2, 0.0), ("", drop, 0.0)]
    out_x = g["xf"] + P["rod_d"]/2 + P["bar_w"]/2 + 1
    steps += [("奥へ抜く" if i == 1 else "", drop, out_x*i/6) for i in range(1, 7)]
    cmds = []
    for i, (_, dz, dx) in enumerate(steps):
        cmds += bar_proxy(P, dz, dx, name=f"Bar{i}")
        cmds.append(dict(command="inspect.clearance", params=dict(bodies=[f"Bar{i}"], against=["Hook"], nearest=1)))
    res = run(cmds, "designs/hook_bar.sc")
    rows = []
    for (label, dz, dx), r, i in zip(steps, res, range(len(steps))):
        near = r.get("nearest", {}).get(f"Bar{i}")
        gap = near[0]["distance_mm"] if near else None
        ov = sum(o["volume_mm3"] for o in r.get("overlaps", []))
        rows.append((label, dz, dx, gap, ov))
    return rows

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    angles = list(range(0, 91, 15))
    rows = body_rows(angles)
    ok = True
    print("胴を回す角度  軸との隙間  base との隙間  重なり")
    for a, gh, gb, ov in rows:
        print(f"{a:8d} 度  {gh:8.2f} mm  {gb:8.2f} mm  {ov:.3f} mm3")
        if gh < P["bore_clr"] - 0.01 or ov > 0.01:
            ok = False
    tov = thread_overlap()
    print(f"ネジの山の重なり (一番小さいところ): {tov:.3f} mm3")
    if tov > 0.01:
        ok = False
    brows = bar_fit()
    print("角棒用のフック: 角棒の位置 (上に乗せた位置から)  フックとの隙間  重なり")
    for label, dz, dx, gap, ov in brows:
        print(f"  下へ {abs(dz):5.1f} mm、奥へ {dx:5.1f} mm  {gap:6.2f} mm  {ov:.3f} mm3  {label}")
        if ov > 0.01:
            ok = False
    if not ok:
        raise SystemExit("組んだ状態か、角棒に掛ける途中で当たるところがある")
    return rows, tov, brows

if __name__ == "__main__":
    main()
