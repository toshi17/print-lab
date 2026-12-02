"""掛けた物の重さに耐えられるかを、弱いところの曲げと引っ張りで見積もる (手計算。FEA ではない)。

荷重: 足 1 本に LEG_KG、連結の輪に RING_KG を掛けた重さの LOAD_FACTOR 倍 (掛け外しの衝撃を含める)。
押し: 足の先 1 本を横から PUSH_N で押す (物を掛け外しするとき)。
強さ: 全体を立てて (掛けたときの向きで) 刷るので、上下 (Z) に引っ張る向きは層をはがす向きで弱い。
棒は太さ 10 mm 前後なので、壁 6 周 (約 2.5 mm) とインフィル 40% (slice.json) で、曲げの実効を 0.9 とみる。
使い方: python3 strength.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, hook_path, leg_path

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
    # 1. フックの輪の横: パイプに乗る頂点 (軸の真上) から横に Rp 離れたところで曲がる。棒は縦で、層をはがす向き
    add("フックの輪の横の曲げ", F * h["Rp"] / zr(p["rod_d"]), PLA_ACROSS, f"全体 {F:.0f} N, 腕 {h['Rp']:.1f} mm, 直径 {p['rod_d']:.0f} mm")
    # 2. 軸の引っ張り
    add("フックの軸の引っ張り", F / (math.pi * p["rod_d"]**2 / 4), PLA_ACROSS, f"直径 {p['rod_d']:.0f} mm")
    # 3. 足の付け根の曲げ: U の底に掛けた物。付け根の棒は 45 度なので、層をはがす向きの成分は半分より大きく見て全部とる
    lp = leg_path(p)
    arm = lp["center"][0] - p["hub_v_r"]
    add("足の付け根の曲げ (1 本)", F_leg * arm / zr(p["leg_d"]), PLA_ACROSS, f"{F_leg:.0f} N, 腕 {arm:.0f} mm, 直径 {p['leg_d']:.0f} mm")
    # 4. 足の先を横から押す: 立ち上がりは縦で、層をはがす向き
    up = lp["tip"][1] - lp["center"][1]
    add("足の先を横に押す (1 本)", PUSH_N * up / zr(p["leg_d"]), PLA_ACROSS, f"{PUSH_N:.0f} N, 腕 {up:.0f} mm")
    # 5. 連結の輪の首 (輪とつばの間) の引っ張り
    add("連結の輪の首の引っ張り", F_ring / (math.pi * p["rod_d"]**2 / 4), PLA_ACROSS, f"{F_ring:.0f} N")
    # 6. つば: 胴が乗る円錐の縁。つばの円柱の部分 (高さ flange_band + 上の円錐) で胴の重さをせん断で受ける
    rs = p["rod_d"]/2
    t = p["flange_band"] + (p["flange_r"] - rs)
    add("つばの付け根のせん断", (F - F_ring) / (2*math.pi*rs*t), PLA_IN_LAYER / 2, f"直径 {p['rod_d']:.0f} mm, 高さ {t:.1f} mm")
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
