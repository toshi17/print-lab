"""link.tsx から作った link.sc が、gen.py の link と同じ形か確かめる (build.sh が呼ぶ)。
パラメータを変えた組ごとに、gen.py の P を変えて作ったスクリプトと、link.sc を --param で変えたものを
solidcraft-cli eval で測り、体積、面の数、外形、重心を比べる。どれかが違えば止まる。"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import gen

CASES = [
    {},
    {"plate_w": 66},
    {"pin_x": 11, "hole_d": 12},
    {"slide": 9, "detent": 0.4},
    {"t": 5, "clr": 0.4},
    {"link_h": 120, "tab_w": 56},
]

def measure(args):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "m.json")
        subprocess.run(["solidcraft-cli", "eval", *args, "--json-out", out, "--quiet"], check=True)
        b = json.load(open(out))["bodies"][0]
    r = lambda v: round(v, 3) + 0.0   # + 0.0 で -0.0 を 0.0 にそろえる
    return dict(volume=r(b["volume_mm3"]), faces=b["faces"],
                bbox=[[r(v) for v in b["bbox"][k]] for k in ("min", "max")],
                com=[r(v) for v in b["center_of_mass"]])

def from_gen(case):
    p = dict(gen.P, **{k: v for k, v in case.items() if k != "link_h"})
    if "link_h" in case:
        # gen.py は繋ぎの高さをラックの間隔から求める (link_hp)。rack_hp をずらして同じ高さにする
        p["rack_hp"] = gen.P["rack_hp"] + gen.link_hp(gen.P)[0] - case["link_h"]
        assert abs(gen.link_hp(p)[0] - case["link_h"]) < 1e-9
    with tempfile.TemporaryDirectory() as d:
        js = os.path.join(d, "link.json")
        json.dump(gen.script(gen.piece("link", 0.0, p)), open(js, "w"))
        return measure([js])

def from_tsx(case):
    args = [os.path.join(HERE, "link.sc")]
    for k, v in case.items():
        args += ["--param", f"{k}={v} mm"]
    return measure(args)

bad = 0
for case in CASES:
    a, b = from_gen(case), from_tsx(case)
    ok = a == b
    bad += not ok
    print(f"{'OK  ' if ok else 'DIFF'} {case or 'default'}: volume {b['volume']} mm3, {b['faces']} faces, bbox {b['bbox']}")
    if not ok:
        print(f"     gen.py {a}\n     tsx    {b}")
if bad:
    raise SystemExit(f"{bad} case(s) differ from gen.py")
