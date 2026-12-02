"""回る部分の隙間を確かめる (build.sh が呼ぶ)。
刷ったまま (胴が浮いている) と、掛けたとき (胴がつばの円錐に gap*√2 だけ下がって乗る) の 2 つの状態で、
フック (と連結の輪) を軸のまわりに回しながら、胴と足との一番近いところの距離を測る。
足は 4 本 (90 度ごと)、輪は 180 度ごとに同じ形なので、0 から 90 度までを見る。"""
import json, math, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P

def gaps(drop, angles):
    cmds = []
    if drop:
        cmds.append(dict(command="solid.move", params=dict(bodies=["Body"], translate=[0, 0, -drop])))
    prev = 0
    for a in angles:
        cmds.append(dict(command="solid.move", params=dict(bodies=["Hook"], axis=[0, 0, 1], angle=f"{a - prev} deg", origin=[0, 0, 0])))
        cmds.append(dict(command="inspect.clearance", params=dict(bodies=["Hook"], against=["Body"], nearest=1)))
        prev = a
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "c.json")
        json.dump({"commands": cmds}, open(js, "w"))
        out = subprocess.run(["solidcraft-cli", "run", js, "--in", "designs/octopus-hook.sc", "--results", "--quiet"],
                             capture_output=True, text=True, check=True)
    res = [r for r in json.loads(out.stdout) if isinstance(r, dict) and "near" in r]
    rows = []
    for a, r in zip(angles, res):
        ov = sum(o["volume_mm3"] for o in r.get("overlaps", []))
        near = min((n["distance_mm"] for n in r.get("near", [])), default=None)
        if near is None:
            near = r["nearest"]["Hook"][0]["distance_mm"]
        rows.append((a, near, ov))
    return rows

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    angles = list(range(0, 91, 15))
    ok = True
    print_rows = gaps(0, angles)
    hang_rows = gaps(P["gap"]*math.sqrt(2), angles)
    print("回す角度  刷ったままの隙間  掛けたときの隙間")
    for (a, g0, o0), (_, g1, o1) in zip(print_rows, hang_rows):
        print(f"{a:6d} 度  {g0:8.2f} mm        {g1:8.2f} mm" + (f"  重なり {o0 + o1:.2f} mm3" if o0 + o1 else ""))
        # 刷ったまま: 隙間 gap より狭いと、刷るときにくっつく。掛けたとき: 円錐で接するので 0、重ならないこと
        if g0 < P["gap"] - 0.01 or o0 > 0 or o1 > 0.05:
            ok = False
    if not ok:
        raise SystemExit("回る部分の隙間が足りない")
    return print_rows, hang_rows

if __name__ == "__main__":
    main()
