"""スリッパの重さに耐えられるかを、弱いところの曲げと引っ張りで見積もる (手計算。FEA ではない)。

荷重: 1 足 SLIPPER_KG を掛けた重さの LOAD_FACTOR 倍 (掛け外しの衝撃を含める)。
押し引き: 爪の先 1 本に横から PUSH_N (スリッパを掛け外しするときに押したり引いたりする力)。
強さ: PLA の積層方向 (層の重なりをはがす向き) は弱い。壁 2 周とインフィル 15% なので、実効を半分とみる。
使い方: python3 strength.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, sole_gap, hanger_geom

# 刷る向き: 積層の向き (取り付けたときの軸)。upright = Z (立てる)、side = X (横に寝かせる)
BUILD = {"rack": P.get("rack_build", "Z"), "hanger": "X"}

def strength(part, axis):
    """part を刷った向きで、axis (取り付けたときの X/Y/Z) 向きに引っ張るときの強さ。"""
    return PLA_ACROSS if BUILD[part] == axis else PLA_IN_LAYER

SLIPPER_KG = 1.0        # 冬用スリッパ 1 足 (左右) の重さの見込み
LOAD_FACTOR = 3.0
PUSH_N = 20.0           # 爪の先 1 本を横から押す力
G = 9.81
PLA_IN_LAYER = 40.0     # MPa: 層に沿う向きの引っ張り強さ
PLA_ACROSS = 15.0       # MPa: 層をはがす向き
FILL = 0.5              # 壁 2 周 + インフィル 15% の実効の割合

def rect_z(b, h):  # 長方形断面の断面係数 (h の向きに曲げる)
    return b * h * h / 6

def rows():
    """[(場所, 応力 MPa, 実効の強さ MPa, 前提)] と荷重 F (N)。"""
    p = P
    F = SLIPPER_KG * G * LOAD_FACTOR                 # ラック 1 段にかかる縦の力 (N)
    rows = []
    def add(name, stress, st, note):
        rows.append((name, stress, st * FILL, note))

    # 1. 爪: 先を横から押す。曲げの引っ張りは爪の向き (Z)
    L = p["hook_top"] - p["hook_bottom"] - p["rod_w"]          # U の底の内側から爪の先まで
    M = PUSH_N * L
    add("爪を前後に押す (1 本)", M / rect_z(p["rod_w"], p["hook_t"]), strength("rack", "Z"), f"{PUSH_N:.0f} N, 腕 {L:.0f} mm, 断面 {p['rod_w']:.0f}x{p['hook_t']:.0f}")
    add("爪を左右に押す (1 本)", M / rect_z(p["hook_t"], p["rod_w"]), strength("rack", "Z"), "同上、向きだけ横")
    # 2. 円板と U の底のつなぎ目: 縦 (Z) に引きはがす
    R = p["prong_x"] - p["rod_w"]/2 - p["clamp_gap"]
    o = p["disc_overlap"]
    chord = 2 * math.sqrt(R*R - (R - o)**2)
    add("円板と U の底のつなぎ目", F / (chord * p["hook_t"]), strength("rack", "Z"), f"幅 {chord:.1f} mm x 厚さ {p['hook_t']:.0f} mm")
    # 3. 軸の付け根の曲げ: 引っ張りは軸の向き (Y)
    arm = sole_gap(p) + p["hook_t"]/2
    Zs = math.pi * p["stem_d"]**3 / 32
    add("軸の付け根の曲げ", F * arm / Zs, strength("rack", "Y"), f"直径 {p['stem_d']:.0f} mm, 腕 {arm:.0f} mm")
    # 4. 背板の曲げ: スリッパが壁から前に出ている分のモーメントを、上のピンと下の壁への当たりで受ける
    zt = p["rack_hp"] + p["gap"] + p["pin_z"]        # 上の部品のピンが掛かる高さ
    H = F * arm / zt
    zc = p["hook_bottom"] + p["rod_w"] - p["disc_overlap"] + R
    Mp = H * (zt - zc)
    add("ラックの背板の曲げ (軸の上)", Mp / rect_z(p["plate_w"] - p["stem_d"], p["t"]), strength("rack", "Z"), f"壁を押す力 {H:.0f} N")
    # 5. ピンの首: 2 本で縦の力を受け、首の根元で曲がる (引っ張りはピンの向き Y)
    neck = p["t"] + 2*p["clr"]
    Mn = (F / 2) * neck / 2
    add("ピンの首の曲げ (1 本)", Mn / (math.pi * p["neck_d"]**3 / 32), strength("rack", "Y"), f"直径 {p['neck_d']:.0f} mm")
    # 6. キーホールの上: 溝の上の帯 (タブの厚さ x 溝の上の高さ) が 1 本分の力をせん断で受ける
    above = 6.0
    add("キーホールの溝の上 (1 本)", (F / 2) / (2 * above * p["t"]), strength("rack", "Z"), f"溝の上 {above:.0f} mm")
    # 7. バー用フック: バーの上の天井の付け根 (引っ張りは Y)
    ceil_arm = (p["upper_gap"] + p["upper_d"]/2) - (p["upper_gap"] - p["upper_depth_clr"])
    add("フックの天井 (上のバーの上)", F * ceil_arm / rect_z(p["hanger_w"], 5.0), strength("hanger", "Y"), f"幅 {p['hanger_w']:.0f} mm, 腕 {ceil_arm:.0f} mm")
    # 8. フックの背板の曲げ: ラックの上が壁から離れようとする力 H がフックの下のピンを引き、
    #    下のバーの裏の当てがそれを受ける。ピンから当てまでの背板が曲がる (引っ張りは Z)
    h = hanger_geom(p)
    lever = (h["s0"] + h["s1"]) / 2 - p["pin_z"]
    add("フックの背板の曲げ", H * lever / rect_z(p["plate_w"], p["t"]), strength("hanger", "Z"), f"ピンから当てまで {lever:.0f} mm, 幅 {p['plate_w']:.0f} mm")

    # 10. 片側だけにスリッパを掛けたとき: 片方 (1 足の半分) の重さが、ラックを壁に沿って回そうとする。
    #     L 字の溝で上下を押さえられた 2 本のピンが、上下の力の組でそれを受ける (ピンの間隔 2 x pin_x)
    W1 = F / 2
    x_com = p["prong_x"] + 40.0                       # 片方のスリッパの重心 (爪の外に約 4cm)
    Fp = W1 * x_com / (2 * p["pin_x"]) + W1 / 2       # 重い側のピン 1 本の力
    add("片側だけ掛けたときのピンの首", Fp * neck / 2 / (math.pi * p["neck_d"]**3 / 32), strength("rack", "Y"), f"ピン 1 本 {Fp:.0f} N")
    add("片側だけ掛けたときの溝の壁", Fp / (2 * above * p["t"]), strength("rack", "Z"), f"ピン 1 本 {Fp:.0f} N, 壁 {above:.0f} mm")
    return rows, F

def main():
    rows, F = globals()["rows"]()
    print(f"荷重: 1 足 {SLIPPER_KG:.1f} kg x {LOAD_FACTOR:.0f} 倍 = {F:.0f} N、押し引き {PUSH_N:.0f} N。ラックの積層の向き: {BUILD['rack']}")
    print(f"{'場所':<24}{'応力':>8}{'強さ(実効)':>12}{'余裕':>8}  前提")
    worst = 99
    for name, s, st, note in rows:
        sf = st / s
        worst = min(worst, sf)
        print(f"{name:<24}{s:7.1f}MPa{st:9.1f}MPa{sf:7.1f}倍  {note}")
    return worst

if __name__ == "__main__":
    sys.exit(0 if main() >= 1.5 else 1)
