"""組んだ状態で、スリッパを掛ける途中に部品や取っ手に当たらないかを SolidCraft で確かめる。

スリッパの代わりの形 (左右 1 足): 底 (扉側)、甲 (手前)、つま先の先端。
各段について、掛けた位置と、そこから持ち上げた位置 (甲を爪にかぶせ始めるまで) で当たりを調べる。
段ごとに 1 足だけを置く (下の段から順に掛ける想定)。
使い方: python3 check.py   (solidcraft-cli が要る)"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, piece, script, handle_proxy, layout, sole_back, sole_gap

SOLE_T = P["sole_t"]               # 底の厚さ (冬用)
LENGTH = P["slipper_len"]          # スリッパの長さ (26cm 用)
BOX = P["toe_box"]                 # つま先から甲の入り口まで
COVER_Y = P["t"] + sole_gap(P) + P["hook_t"] + 20   # 甲の裏 (扉から): U の前に 20mm
LIFTS = (0.0, BOX/3, 2*BOX/3, BOX + 5)   # 最後 = 甲の入り口が爪の先より上に来る高さ

def slipper(prong_z, lift, tag, p=P):
    """爪の先が prong_z のラックに掛けた (lift だけ持ち上げた) 左右のスリッパ。"""
    y0 = sole_back(p)                      # ピンの頭と取っ手の棒の前
    top = prong_z + p["toe_up"] + lift     # つま先の先端の上
    x_in = p["prong_x"] - p["rod_w"]/2 - p["clamp_gap"] + 1   # 円板の縁の外
    c = []
    for side, x0 in (("R", x_in), ("L", -x_in - 100)):
        c += [dict(command="solid.box", params=dict(length=100, width=SOLE_T, height=LENGTH, corner=[x0, y0, top - LENGTH], operation="new", body_name=f"{tag}Sole{side}")),
              dict(command="solid.box", params=dict(length=100, width=4, height=BOX, corner=[x0, COVER_Y, top - BOX], operation="new", body_name=f"{tag}Cover{side}")),
              dict(command="solid.box", params=dict(length=100, width=COVER_Y + 4 - y0, height=4, corner=[x0, y0, top - 4], operation="new", body_name=f"{tag}Toe{side}"))]
    return c

def run(cmds):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(script(cmds + [dict(command="inspect.interference", params={})]), f)
        path = f.name
    out = subprocess.run(["solidcraft-cli", "run", path, "--results", "--quiet"], capture_output=True, text=True)
    os.unlink(path)
    if out.returncode != 0:
        raise SystemExit(out.stderr or out.stdout)
    d = json.loads(out.stdout)
    r = d[-1] if isinstance(d, list) else d["results"][-1]
    return r["interferences"]

def main(racks=2):
    parts = []
    for kind, tag, z0 in layout(P, racks):
        parts += piece(kind, z0, P, tag)
    parts += handle_proxy(0, P)
    prongs = [(tag, z0 + P["hook_top"]) for kind, tag, z0 in layout(P, racks) if kind == "rack"]
    bad = 0
    # 組んだだけ (スリッパなし)
    hits = run(parts)
    print(f"parts only: {'ok' if not hits else hits}")
    bad += len(hits)
    # 掛ける途中: ある部品から下を drop だけ持ち上げた位置 (ピンを大きい穴に通した位置)
    lay = layout(P, racks)
    for i in range(1, len(lay)):
        moved = []
        for j, (kind, tag, z0) in enumerate(lay):
            moved += piece(kind, z0 + (P["drop"] if j >= i else 0), P, tag)
        hits = run(moved + handle_proxy(0, P))
        print(f"hooking {lay[i][1]} onto {lay[i-1][1]}: {'ok' if not hits else hits}")
        bad += len(hits)
    for tag, pz in prongs:
        for lift in LIFTS:
            hits = [h for h in run(parts + slipper(pz, lift, "S_")) if not (h["a"].startswith("S_") and h["b"].startswith("S_"))]
            status = "ok" if not hits else "; ".join(f"{h['a']}x{h['b']} {h['volume_mm3']:.0f}mm3 z{h['bbox']['min'][2]:.0f}..{h['bbox']['max'][2]:.0f}" for h in hits)
            print(f"{tag} prong {pz:.0f}  lift {lift:3.0f}: {status}")
            bad += len(hits)
    # すべての段に掛けた状態 (下の段から順に掛け、最後の段は掛ける途中も)
    if len(prongs) > 1:
        for lift in LIFTS:
            cmds = list(parts)
            for i, (tag, pz) in enumerate(prongs):
                cmds += slipper(pz, lift if i == 0 else 0.0, f"S{i}_")
            hits = [h for h in run(cmds) if h["a"].split("_")[0] != h["b"].split("_")[0] or not h["a"].startswith("S")]
            status = "ok" if not hits else "; ".join(f"{h['a']}x{h['b']}" for h in hits)
            print(f"all racks hung, top one lifted {lift:3.0f}: {status}")
            bad += len(hits)
    # 両方の段に掛けたときの、下の段の下端
    low = prongs[-1][1] + 4 - LENGTH
    print(f"bottom of the lowest slipper: {low:.0f} mm from the bar bottom ({low - P['bar_h']:.0f} from the handle top)")
    return bad

if __name__ == "__main__":
    sys.exit(1 if main(int(sys.argv[1]) if len(sys.argv) > 1 else 2) else 0)
