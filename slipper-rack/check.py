"""組んだ状態で、スリッパを掛ける途中に部品やバーに当たらないかを SolidCraft で確かめる。

スリッパの代わりの形 (左右 1 足): 底 (壁側)、甲 (手前)、つま先の先端。
各段について、掛けた位置と、そこから持ち上げた位置 (甲を爪にかぶせ始めるまで) で当たりを調べる。
持ち上げた位置では、スリッパの上を手前に傾けて (かかとを中心に 0, 3, ... 18 度) 当たらない角度があれば通れるとする。
掛けた位置はまっすぐ下がる (0 度) だけを調べる。
段ごとに 1 足だけを置く (下の段から順に掛ける想定)。
使い方: python3 check.py   (solidcraft-cli が要る)"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, RACK_TILTED_10, piece, script, handle_proxy, layout, sole_back, sole_gap, spacer_window, spacer_lock_bottom, hanger_geom

SOLE_T = P["sole_t"]               # 底の厚さ (冬用)
LENGTH = P["slipper_len"]          # スリッパの長さ (26cm 用)
BOX = P["toe_box"]                 # つま先から甲の入り口まで
COVER_Y = P["t"] + sole_gap(P) + P["hook_t"] + 20   # 甲の裏 (壁から): U の前に 20mm
LIFTS = (0.0, 40.0, 80.0, 120.0, BOX + 5)   # 最後 = 甲の入り口が爪の先より上に来る高さ
TILTS = (0, 3, 6, 9, 12, 15, 18)          # 持ち上げた位置で試す傾き (度)

def slipper(prong_z, lift, tag, p=P, tilt=0.0):
    """爪の先が prong_z のラックに掛けた (lift だけ持ち上げ、上を手前に tilt 度傾けた) 左右のスリッパ。"""
    y0 = sole_back(p)                      # ピンの頭の前 (sole_front_of_bar ならバーの前)
    top = prong_z + p["toe_up"] + lift     # つま先の先端の上
    x_in = p["prong_x"] - p["rod_w"]/2 - p["clamp_gap"] + 1   # 円板の縁の外
    c = []
    for side, x0 in (("R", x_in), ("L", -x_in - 100)):
        c += [dict(command="solid.box", params=dict(length=100, width=SOLE_T, height=LENGTH, corner=[x0, y0, top - LENGTH], operation="new", body_name=f"{tag}Sole{side}")),
              dict(command="solid.box", params=dict(length=100, width=4, height=BOX, corner=[x0, COVER_Y, top - BOX], operation="new", body_name=f"{tag}Cover{side}")),
              dict(command="solid.box", params=dict(length=100, width=COVER_Y + 4 - y0, height=4, corner=[x0, y0, top - 4], operation="new", body_name=f"{tag}Toe{side}"))]
    names = [f"{tag}{k}{s}" for k in ("Sole", "Cover", "Toe") for s in "RL"]
    if angle := p.get("hook_back_tilt", 0):
        # つま先を壁に寄せた掛け方で、底と甲が爪を通るかを確認する。
        pivot_z = prong_z + lift - p["hook_top"] + p["hook_bottom"] + p["rod_w"]
        c.append(dict(command="solid.move", params=dict(
            bodies=names, axis=[1, 0, 0], angle=f"{angle} deg", origin=[0, y0, pivot_z])))
        # 底のつま先側を連結タブの前に通す。
        c.append(dict(command="solid.move", params=dict(bodies=names, translate=[0, 3.2, 0])))
    if tilt:
        c.append(dict(command="solid.move", params=dict(bodies=names, axis=[1, 0, 0], angle=f"{-tilt} deg", origin=[0, y0, top - LENGTH])))
    return c

def first_fit(cmds, prong_z, lift, tag, keep=lambda h: True, tilts=None, p=P):
    """当たらない最初の傾き (度) と、当たりのリスト (どの傾きでも当たるときは 0 度の当たり)。"""
    first_hits = None
    for tilt in (tilts or ((0,) if lift == 0 else TILTS)):
        hits = [h for h in run(cmds + slipper(prong_z, lift, tag, p, tilt=tilt)) if keep(h)]
        if not hits:
            return tilt, []
        first_hits = first_hits or hits
    return None, first_hits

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

def main(racks=2, *, short_top=False, p=P):
    parts = []
    for kind, tag, z0 in layout(P, racks, short_top=short_top):
        parts += piece(kind, z0, p, tag)
    parts += handle_proxy(0, P)
    prongs = [(tag, z0 + P["hook_top"]) for kind, tag, z0 in layout(P, racks, short_top=short_top) if kind == "rack"]
    bad = 0
    # 組んだだけ (スリッパなし)
    hits = run(parts)
    print(f"parts only: {'ok' if not hits else hits}")
    bad += len(hits)
    # 取り付け: hanger をタオル掛けの上からバーの裏に沿って下ろす途中 (当てなし)
    lay = layout(P, racks, short_top=short_top)
    (hk, htag, hz), (sk, stag, sz) = lay[0], lay[1]
    for up in (120.0, 60.0, 20.0):
        hits = run(piece(hk, hz + up, P, htag) + handle_proxy(0, P))
        print(f"lowering the hanger behind the bars, {up:.0f} mm above its place: {'ok' if not hits else [(h['a'], h['b']) for h in hits]}")
        bad += len(hits)
    # 当てを上下のバーの間から差し込み (壁から離した位置から寄せる途中)、レールにはめて下ろす途中
    lo, hi = spacer_window(P)
    hg = hanger_geom(P)
    start = (hg["lower_top"] + (lo + hi) / 2) - spacer_lock_bottom(P)          # 当てを持ち上げる量 (差し込む高さ)
    for up, dy in ((start, 80.0), (start, 30.0), (start, 0.0), (start / 2, 0.0)):
        cmds = piece(hk, hz, P, htag) + piece(sk, sz + up, P, stag) + handle_proxy(0, P)
        if dy:
            cmds.append(dict(command="solid.move", params=dict(bodies=[f"{stag}Spacer"], translate=[0, dy, 0])))
        hits = run(cmds)
        print(f"sliding the spacer in, {up:.0f} mm up and {dy:.0f} mm off the wall: {'ok' if not hits else [(h['a'], h['b']) for h in hits]}")
        bad += len(hits)
    # 掛ける途中: ある部品から下を、横に slide ずらして drop だけ持ち上げた位置 (大きい穴にピンを通した位置) と、
    # 横にずらしたまま下ろした位置 (L 字の溝の角)。そこから横に戻すと掛け終わる
    for i in range(2, len(lay)):
        for dz, label in ((P["drop"], "through the big hole"), (0.0, "dropped, before sliding")):
            moved = []
            for j, (kind, tag, z0) in enumerate(lay):
                moved += piece(kind, z0 + (dz if j >= i else 0), p, tag)
                if j >= i:
                    moved.append(dict(command="solid.move", params=dict(bodies=[f"{tag}{kind.capitalize()}"], translate=[P["slide"], 0, 0])))
            hits = run(moved + handle_proxy(0, P))
            print(f"hooking {lay[i][1]} onto {lay[i-1][1]} ({label}): {'ok' if not hits else [(h['a'], h['b']) for h in hits]}")
            bad += len(hits)
    for tag, pz in prongs:
        for lift in LIFTS:
            tilt, hits = first_fit(parts, pz, lift, "S_", p=p, keep=lambda h: not (h["a"].startswith("S_") and h["b"].startswith("S_")))
            status = f"ok (tilt {tilt} deg)" if not hits else "; ".join(f"{h['a']}x{h['b']} {h['volume_mm3']:.0f}mm3 z{h['bbox']['min'][2]:.0f}..{h['bbox']['max'][2]:.0f}" for h in hits)
            print(f"{tag} prong {pz:.0f}  lift {lift:3.0f}: {status}")
            bad += len(hits)
    # すべての段に掛けた状態 (下の段から順に掛け、最後の段は掛ける途中も)
    if len(prongs) > 1:
        for lift in LIFTS:
            cmds = list(parts)
            for i, (tag, pz) in enumerate(prongs[1:], 1):
                cmds += slipper(pz, 0.0, f"S{i}_", p)
            tilt, hits = first_fit(cmds, prongs[0][1], lift, "S0_", p=p, keep=lambda h: h["a"].split("_")[0] != h["b"].split("_")[0] or not h["a"].startswith("S"))
            status = f"ok (tilt {tilt} deg)" if not hits else "; ".join(f"{h['a']}x{h['b']}" for h in hits)
            print(f"all racks hung, top one lifted {lift:3.0f}: {status}")
            bad += len(hits)
    # 両方の段に掛けたときの、下の段の下端
    low = prongs[-1][1] + 4 - LENGTH
    print(f"bottom of the lowest slipper: {low:.0f} mm from the lower bar bottom ({low - P['bar_h']:.0f} from its top)")
    return bad

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("racks", type=int, nargs="?", default=2)
    parser.add_argument("--short-top", action="store_true")
    parser.add_argument("--tilted", action="store_true", help="check the 10-degree rack")
    args = parser.parse_args()
    sys.exit(1 if main(args.racks, short_top=args.short_top, p=RACK_TILTED_10 if args.tilted else P) else 0)
