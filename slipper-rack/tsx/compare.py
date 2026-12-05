"""<部品>.tsx から作った <部品>.sc が、gen.py の同じ部品と同じ形か確かめる (build.sh が呼ぶ)。
部品ごとに、パラメータを変えた組で、gen.py の P を変えて作ったスクリプトと、<部品>.sc を --param で変えたものを
solidcraft-cli eval で測り、体積、面の数、外形、重心を比べる。どれかが違えば止まる。
使い方: python3 compare.py [部品 ...]  (省略するとすべて)"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import gen

CASES = {
    "link": [
        {},
        {"plate_w": 66},
        {"pin_x": 11, "hole_d": 12},
        {"slide": 9, "detent": 0.4},
        {"t": 5, "clr": 0.4},
        {"link_h": 120, "tab_w": 56},
    ],
    "hanger": [
        {},
        {"plate_w": 64, "hanger_w": 56, "hanger_r": 18},
        {"upper_gap": 28, "upper_d": 20, "lip": 12},
        {"upper_rise": 50, "upper_h": 15, "bar_h": 16},
        {"t": 5, "clr": 0.4, "pin_x": 11},
        {"rail_neck": 5, "rail_head": 12, "spacer_roof": 3},
    ],
    "rack": [
        {},
        {"plate_w": 64, "rack_hp": 125},
        {"prong_x": 26, "rod_w": 11, "corner_r": 18},
        {"hook_top": 105, "hook_bottom": 33, "hook_t": 9},
        {"sole_t": 45, "clamp_gap": 9, "disc_overlap": 3, "stem_d": 15},
        {"t": 5, "clr": 0.4, "tab_drop": 25},
    ],
    "spacer": [
        {},
        {"spacer_w": 40, "spacer_roof": 3},
        {"rail_neck": 5, "rail_head": 12, "rail_d": 5},
        {"t": 5, "slot_clr": 0.4},
        {"bar_gap": 60, "bar_h": 17, "spacer_over": 4},
    ],
}

def measure(args):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "m.json")
        subprocess.run(["solidcraft-cli", "eval", *args, "--json-out", out, "--quiet"], check=True)
        b = json.load(open(out))["bodies"][0]
    r = lambda v: round(v, 3) + 0.0   # + 0.0 で -0.0 を 0.0 にそろえる
    return dict(volume=r(b["volume_mm3"]), faces=b["faces"],
                bbox=[[r(v) for v in b["bbox"][k]] for k in ("min", "max")],
                com=[r(v) for v in b["center_of_mass"]])

def from_gen(part, case):
    p = dict(gen.P, **{k: v for k, v in case.items() if k != "link_h"})
    if "link_h" in case:
        # gen.py は繋ぎの高さをラックの間隔から求める (link_hp)。rack_hp をずらして同じ高さにする
        p["rack_hp"] = gen.P["rack_hp"] + gen.link_hp(gen.P)[0] - case["link_h"]
        assert abs(gen.link_hp(p)[0] - case["link_h"]) < 1e-9
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, f"{part}.json")
        json.dump(gen.script(gen.piece(part, 0.0, p)), open(js, "w"))
        return measure([js])

def from_tsx(part, case):
    args = [os.path.join(HERE, f"{part}.sc")]
    for k, v in case.items():
        args += ["--param", f"{k}={v} mm"]
    return measure(args)

bad = 0
for part in sys.argv[1:] or CASES:
    for case in CASES[part]:
        a, b = from_gen(part, case), from_tsx(part, case)
        ok = a == b
        bad += not ok
        print(f"{'OK  ' if ok else 'DIFF'} {part} {case or 'default'}: volume {b['volume']} mm3, {b['faces']} faces, bbox {b['bbox']}")
        if not ok:
            print(f"     gen.py {a}\n     tsx    {b}")
if bad:
    raise SystemExit(f"{bad} case(s) differ from gen.py")
