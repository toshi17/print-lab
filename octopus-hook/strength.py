"""掛けた物の重さに耐えられるかを、弱いところの曲げと引っ張りで見積もる (手計算。FEA ではない)。

荷重: 足 1 本に LEG_KG、連結の輪に RING_KG を掛けた重さの LOAD_FACTOR 倍 (掛け外しの衝撃を含める)。
押し: 足の先 1 本を横から PUSH_N で押す (物を掛け外しするとき)。
強さ: フックは寝かせて刷るので、輪の曲げと軸の引っ張りは層に沿う向き。胴と base は立てて刷るので、
上下 (Z) に引っ張る向きは層をはがす向きで弱い。水平な足の曲げは層に沿う向き。
棒は太さ 8 mm 前後なので、壁 6 周 (約 2.5 mm) とインフィル 40% (slice.json) で、曲げの実効を 0.9 とみる。
使い方: python3 strength.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, hook_path, leg_path, bar_geom

LEG_KG = 0.5        # 足 1 本に掛ける物 (バッグ、帽子、ベルト)
RING_KG = 0.5       # 下に連結したもの
LOAD_FACTOR = 2.0
PUSH_N = 10.0
G = 9.81
PLA_IN_LAYER = 40.0  # MPa
PLA_ACROSS = 15.0    # MPa: 層をはがす向き
FILL = 0.9

def zr(d): return math.pi * d**3 / 32   # 丸棒の断面係数

def rows():
    p = P
    F_leg = LEG_KG * G * LOAD_FACTOR
    F_ring = RING_KG * G * LOAD_FACTOR
    F = p["legs"] * F_leg + F_ring          # フックにかかる全体の力
    out = []
    def add(name, stress, st, note):
        out.append((name, stress, st * FILL, note))
    h = hook_path(p)
    # 1. フックの輪の横: パイプに乗る頂点 (軸の真上) から横に Rp 離れたところで曲がる。フックは寝かせて刷るので層に沿う向き
    add("フックの輪の横の曲げ", F * h["Rp"] / zr(p["rod_d"]), PLA_IN_LAYER, f"全体 {F:.0f} N, 腕 {h['Rp']:.1f} mm, 直径 {p['rod_d']:.0f} mm")
    # 1b. 角棒用のフック: 前の脚が、軸の真上から横に xf 離れたところで曲げられる (層に沿う向き)
    xf = bar_geom(p)["xf"]
    add("角棒用のフックの前の脚の曲げ", F * xf / zr(p["rod_d"]), PLA_IN_LAYER, f"全体 {F:.0f} N, 腕 {xf:.1f} mm, 直径 {p['rod_d']:.0f} mm")
    # 2. 軸のネジの谷の引っ張り (層に沿う向き)
    d3 = p["rod_d"] - 1.0825*p["thread_p"]
    add("軸のネジの谷の引っ張り", F / (math.pi * d3**2 / 4), PLA_IN_LAYER, f"谷の直径 {d3:.1f} mm")
    # 3. base のメスネジの山のせん断: 山の根元の円筒 (高さの半分) で受ける。base は立てて刷るので、層の面に沿ったずれ
    dm = p["rod_d"] + 2*p["thread_clr"]
    area = math.pi * (dm - 0.65*p["thread_p"]) * (p["hole_depth"] - 1) * 0.5
    add("base のネジの山のせん断", F / area, PLA_ACROSS, f"かみ合い {p['hole_depth'] - 1:.1f} mm")
    # 4. 足の付け根の曲げ: 角に掛けた物。足は寝た棒なので、曲げは層に沿う向き
    lp = leg_path(p)
    arm = lp["center"][0] - p["node_r"]
    add("足の付け根の曲げ (1 本)", F_leg * arm / zr(p["leg_d"]), PLA_IN_LAYER, f"{F_leg:.0f} N, 腕 {arm:.0f} mm, 直径 {p['leg_d']:.0f} mm")
    # 5. 足の先を横から押す: 立ち上がりは縦で、層をはがす向き
    up = lp["tip"][1] - lp["center"][1]
    add("足の先を横に押す (1 本)", PUSH_N * up / zr(p["leg_d"]), PLA_ACROSS, f"{PUSH_N:.0f} N, 腕 {up:.0f} mm")
    # 6. 連結の輪の首 (ネジ穴の底の下): 連結した物の重さで、層をはがす向きに引っ張る
    r0 = p["ring_t"]/2
    add("連結の輪の首の引っ張り", F_ring / (math.pi * r0**2), PLA_ACROSS, f"{F_ring:.0f} N, 直径 {2*r0:.0f} mm")
    return out, F

def main():
    rs, F = rows()
    print(f"荷重: 足 1 本 {LEG_KG} kg、連結 {RING_KG} kg、x {LOAD_FACTOR:.0f} 倍 = 全体 {F:.0f} N")
    worst = 99
    for name, s, st, note in rs:
        sf = st / s
        worst = min(worst, sf)
        print(f"{name:<20}{s:7.2f} MPa {st:6.1f} MPa {sf:6.1f} 倍  {note}")
    if worst < 1.5:
        raise SystemExit(f"余裕が 1.5 倍を切った ({worst:.1f} 倍)")
    return worst

if __name__ == "__main__":
    main()
