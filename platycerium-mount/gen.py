"""ビカクシダの着生板 (ゴシックの盾形) の SolidCraft スクリプトを生成する。
座標: 壁に掛けた向きで X = 幅、Y = 上、Z = 壁へ向かう向き (板の表が Z=0、板の裏が Z=T、壁側が Z=T+rib_h)。
表の枠は Z<0 に重なる。縦と横のつなぎ目の交点が原点。単位 mm。

形: 幅 W、高さ H のゴシックの盾。上辺は 2 つの凹んだ弧 (top_dip だけ下がる) で、両端と真ん中が尖る。
側辺は Ls だけまっすぐ下りてから、側辺に接する弧で尖った下端へ。
表の真ん中の楕円に六角穴を抜いて水苔を載せ、楕円の外のピンにテグスを掛けて押さえる。
表の上辺に沿ってシダの葉、下にクローバー (三つ葉) を彫る。外周には鋲の付いた枠 (別部品) を重ねる。
裏は外周のリブ、楕円を囲む輪のリブ、その外の格子のリブで、壁から rib_h 浮かせる。
板は 4 分割: 縦は中心、横は上から Ytop。突き合わせ面のダボで位置を合わせ、裏の十字の連結板に M3 皿ボルトで留める。
ナットは連結板の壁側の六角の凹みに入れる。枠は 6 分割で、板のつなぎ目をまたぐ位置で分ける。
枠は、鋲のうち部品ごとに 2 つを押し込み式のスナップにして留める (枠と板に穴、裏で返しが掛かる)。

部品: plate_tr / plate_tl / plate_br / plate_bl = 板 (表を下にして刷る)、cross = 十字の連結板、
frame_a / frame_b = 表の枠 (3 本ずつ、飾りを上にして刷る)、pins = テグス用のピン、ダボ、スナップ (1 枚にまとめて刷る)、
snap_test = スナップのはめあいの試し片。

使い方: python3 gen.py scripts                       mount.json (全体) を書く
        python3 gen.py print scripts <eval の JSON>   部品の外形から、刷る向きにして 3MF を書き出すスクリプトを書く"""
import json, math, sys

P = dict(
    # 外形
    W=220.0,        # 幅
    H=270.0,        # 高さ
    Ls=55.0,        # 側辺のまっすぐな部分 (上の角から)
    Ytop=135.0,     # 上の角から横のつなぎ目まで
    top_dip=18.0,   # 上辺の弧の、両端と真ん中を結ぶ線からの深さ
    T=6.0,          # 板厚
    # 水苔を載せる楕円と六角穴 (楕円の中心はつなぎ目の交点)
    ell_a=55.0, ell_b=70.0,   # 楕円の半径 (横、縦)
    hex_af=8.0, hex_web=3.0,  # 六角穴の対辺、穴の間の壁
    # テグス用のピンと穴
    pin_a=62.0, pin_b=77.0,   # ピンを並べる楕円の半径
    pin_count=20,             # 4 の倍数。つなぎ目にかからないよう半分の角度ずらす
    pin_hole=5.2, pin_depth=5.0,
    pin_d=5.0, pin_head=9.0, pin_shaft=11.0, pin_len=14.0,  # 軸、傘、軸の長さ、全長 (傘の下は 45°)
    # 水抜き (枠の内側の一番下)
    drain_x=8.0, drain_y=104.0, drain_d=4.0,  # つなぎ目から、原点から下へ、径
    # 表の枠 (別部品)
    frame_w=14.0, frame_t=2.5,                 # 幅、土台の厚さ
    ridge_in=3.0, ridge_out=11.0, ridge_t=1.5,  # 盛り上がり: 外周から ridge_in..ridge_out、厚さ
    rivet_a=2.8, rivet_h=1.4, rivet_pitch=24.0,  # 鋲の半径と高さ、おおよその間隔 (外周から frame_w/2)
    frame_cut_x=70.0, frame_cut_y=20.0, frame_cut_xb=40.0,  # 枠を分ける位置 (上の両脇、横のつなぎ目の下、下の両脇)
    # 枠を留めるスナップピン: 鋲のうち枠 1 本に 2 つを、表から枠と板に押し込んで裏で返しが掛かるピンにする
    snap_hole=3.6,    # 枠と板の穴
    snap_shaft=3.4,   # ピンの軸
    snap_catch=0.35,  # 返しが穴の縁に掛かる幅 (半径で)
    snap_barb=2.5,    # 返しの長さ (先から)
    snap_slot=1.2, snap_slot_len=8.0,  # 軸の割れ目の幅と長さ (先から)
    snap_slack=0.2,   # 返しと板の裏の間の遊び
    snap_spare=2,     # 予備の本数
    # 彫り込み
    engrave=1.0,      # 深さ
    frond_off=10.0,   # シダの茎の、枠の内側からの距離
    frond_x0=7.0, frond_x1=80.0,  # シダの茎の X の範囲
    # 裏のリブ
    rib_w=4.0, rib_h=10.0,
    rib_x=(40.0, 80.0), rib_y=(45.0, 90.0),     # 格子の位置 (±)
    # 十字の連結板と M3 皿ボルト
    arm_w=24.0, arm_len=170.0, arm_t=10.0,
    bolt_d=50.0,      # 中心からボルトまで (ボルトはつなぎ目から arm_w/4)
    bolt_clear=3.4, nut_af=5.8, nut_depth=2.6,
    # 吊り輪: 連結板の上の端に半分の厚さで重ね、上辺の真ん中の尖りの上に壁と平行な輪を出す
    hang_ring_d=15.0,   # 輪の内径 (壁のフックや釘に掛ける)
    hang_ring_w=5.5,    # 輪の太さ
    hang_gap=7.0,       # 上辺の真ん中の尖りから輪の穴の下まで
    hang_lap=29.0,      # 連結板と重ねる長さ (連結板の上の端から下へ)
    hang_bolt_y=63.0,   # 重ねたところを留める M3 皿ボルトの高さ (つなぎ目から arm_w/4)
    # ダボ
    dowel_hole=3.2, dowel_depth=6.0, dowel_d=3.0,
    dowel_v=(30.0, 115.0), dowel_h=(30.0, 95.0),  # 縦と横のつなぎ目に沿った位置 (±)
    # キーホール (裏の台座の中)
    key_x=55.0, key_y=95.0, key_head=8.0, key_neck=4.0, key_slot=10.0, key_floor=2.0, key_neck_t=3.0,
    key_boss_w=20.0, key_boss_h=28.0,
)
MAX_PART = 175.0
BED = 180.0
CS_R = 7.72/2   # M3 皿ボルトの皿穴の半径 (ISO 10642 の頭 + 隙間)
FRAMES = {   # 枠の部品: (名前, 範囲 [xmin, xmax, ymin, ymax] の式)
    "Frame_Top": ("-frame_cut_x", "frame_cut_x", "Ytop - Ls", "Ytop + 10 mm"),
    "Frame_L": ("-W", "-frame_cut_x", "-frame_cut_y", "Ytop + 10 mm"),
    "Frame_R": ("frame_cut_x", "W", "-frame_cut_y", "Ytop + 10 mm"),
    "Frame_LL": ("-W", "-frame_cut_xb", "Ytop - H - 10 mm", "-frame_cut_y"),
    "Frame_LR": ("frame_cut_xb", "W", "Ytop - H - 10 mm", "-frame_cut_y"),
    "Frame_B": ("-frame_cut_xb", "frame_cut_xb", "Ytop - H - 10 mm", "-frame_cut_y"),
}
PRINT_GROUPS = {"frame_a": [["Frame_L", "Frame_R", "Frame_Top"]], "frame_b": [["Frame_LL", "Frame_LR"], ["Frame_B"]]}
PARTS = ("plate_tr", "plate_tl", "plate_br", "plate_bl", "cross", "hanger", "frame_a", "frame_b", "pins", "snap_test")
SNAP_TEST_HOLES = (3.5, 3.6, 3.7)   # 試し片の穴 (左から)
LENGTHS = [k for k, v in P.items() if isinstance(v, float)]

def regions(p):
    """枠の部品の範囲 (FRAMES を数で)。"""
    W, Yt, H, Ls = p["W"], p["Ytop"], p["H"], p["Ls"]
    cx, cy, cb = p["frame_cut_x"], p["frame_cut_y"], p["frame_cut_xb"]
    return {"Frame_Top": (-cx, cx, Yt - Ls, Yt + 10), "Frame_L": (-W, -cx, -cy, Yt + 10), "Frame_R": (cx, W, -cy, Yt + 10),
            "Frame_LL": (-W, -cb, Yt - H - 10, -cy), "Frame_LR": (cb, W, Yt - H - 10, -cy), "Frame_B": (-cb, cb, Yt - H - 10, -cy)}

def S(_cmd, **params): return dict(command=_cmd, params=params)
def script(cmds): return {"commands": cmds}

# ---- 外形の計算 (位置を数で決めるところに使う) ----
def R_arc(p): return (p["W"]**2/4 + (p["H"] - p["Ls"])**2) / p["W"]
def R_top(p): return ((p["W"]/4)**2 + p["top_dip"]**2) / (2*p["top_dip"])
def Y_top_c(p): return p["Ytop"] - p["top_dip"] + R_top(p)

def outline(p, o, step=1.0):
    """外形を o だけ内側にずらした輪郭 (右半分の点列: 真ん中の尖り → 右上の角 → 下の尖り) と、角の位置。"""
    W, Yt, Ls = p["W"], p["Ytop"], p["Ls"]
    rt, yc = R_top(p) + o, Y_top_c(p)
    R, cx, cy = R_arc(p) - o, W/2 - R_arc(p), Yt - Ls
    top = lambda x: yc - math.sqrt(rt**2 - (x - W/4)**2)
    xk = W/2 - o
    pts = [(x, top(x)) for x in frange(0, xk, step)]
    yk = top(xk)
    pts += [(xk, y) for y in frange(yk, cy, step)][1:]
    a1 = math.atan2(-math.sqrt(R**2 - cx**2), -cx)
    n = max(2, int(R*abs(a1)/step))
    pts += [(cx + R*math.cos(a1*i/n), cy + R*math.sin(a1*i/n)) for i in range(1, n + 1)]
    return pts

def frange(a, b, step):
    n = max(1, int(abs(b - a)/step))
    return [a + (b - a)*i/n for i in range(n + 1)]

def loop(p, o):
    """全周の閉じた点列 (時計回り)。"""
    r = outline(p, o)
    return r + [(-x, y) for x, y in reversed(r[1:-1])]

def seg_len(pts): return sum(math.dist(pts[i], pts[i+1]) for i in range(len(pts) - 1))

def resample(pts, pitch):
    """角から角までの点列に、両端を含めて pitch に近い等間隔で点を置く (終わりの点は含めない)。"""
    L = seg_len(pts); n = max(1, round(L/pitch)); out = []
    targets = [L*i/n for i in range(n)]
    acc, j = 0.0, 0
    for t in targets:
        while j < len(pts) - 2 and acc + math.dist(pts[j], pts[j+1]) < t:
            acc += math.dist(pts[j], pts[j+1]); j += 1
        d = math.dist(pts[j], pts[j+1]); u = 0 if d == 0 else (t - acc)/d
        out.append((pts[j][0] + (pts[j+1][0] - pts[j][0])*u, pts[j][1] + (pts[j+1][1] - pts[j][1])*u))
    return out

def rivets(p):
    """鋲の位置: 外周から frame_w/2 の線上に、尖り (真ん中、両肩、下) を含めて等間隔に。"""
    r = outline(p, p["frame_w"]/2, step=0.25)
    k = next(i for i, (x, y) in enumerate(r) if abs(x - (p["W"]/2 - p["frame_w"]/2)) < 1e-9)
    right = resample(r[:k + 1], p["rivet_pitch"]) + resample(r[k:], p["rivet_pitch"])
    left = [(-x, y) for x, y in right if x > 1e-6]
    return right + left + [r[-1]]

def snap_free(p, x, y):
    """スナップの返しが、裏のリブ、つなぎ目、キーホールの台座に当たらないか。"""
    barb = p["snap_hole"]/2 + p["snap_catch"]
    if min(abs(x), abs(y)) - p["snap_hole"]/2 < 6:
        return False
    for g in p["rib_x"]:
        if abs(abs(x) - g) < p["rib_w"]/2 + barb + 0.5: return False
    for g in p["rib_y"]:
        if abs(abs(y) - g) < p["rib_w"]/2 + barb + 0.5: return False
    if abs(abs(x) - p["key_x"]) < p["key_boss_w"]/2 + barb + 0.5 and abs(y - p["key_y"]) < p["key_boss_h"]/2 + barb + 0.5:
        return False
    return True

def snaps(p):
    """枠の部品ごとに、いちばん離れた 2 つの鋲をスナップにする。{部品: [(x, y), (x, y)]}"""
    out = {}
    for name, (x0, x1, y0, y1) in regions(p).items():
        m = p["rivet_a"] + 2
        c = [(x, y) for x, y in rivets(p) if x0 + m < x < x1 - m and y0 + m < y < y1 - m and snap_free(p, x, y)]
        if len(c) < 2:
            raise SystemExit(f"{name}: no room for two snaps")
        out[name] = list(max(((a, b) for a in c for b in c), key=lambda t: math.dist(*t)))
    return out

def snap_points(p): return [q for v in snaps(p).values() for q in v]

def frond_slots(p):
    """右のシダの葉: 茎 (上辺の弧と同じ中心の弧) と小葉の溝の両端と幅。左は鏡に映す。"""
    cxw, yc = p["W"]/4, Y_top_c(p)
    rf = R_top(p) + p["frame_w"] + p["frond_off"]
    xs = frange(p["frond_x0"], p["frond_x1"], 0.5)
    stem = [(x, yc - math.sqrt(rf**2 - (x - cxw)**2)) for x in xs]
    slots = []
    n = 12
    for i in range(n):
        a, b = stem[i*len(stem)//n], stem[min(len(stem) - 1, (i + 1)*len(stem)//n)]
        slots.append((a, b, 1.4))
    leaves = 13
    for k in range(1, leaves + 1):
        u = k/(leaves + 1); i = int(u*(len(stem) - 1))
        (x0, y0), (x1, y1) = stem[i], stem[i + 1]
        d = ((x1 - x0), (y1 - y0)); L = math.hypot(*d); d = (d[0]/L, d[1]/L)
        nrm = (-d[1], d[0])
        ln = 8.0*(1 - 0.75*u) + 1.5
        w = 2.0 - 0.8*u
        for sg in (1, -1):
            s = (x0 + sg*nrm[0]*1.0, y0 + sg*nrm[1]*1.0)
            e = (x0 + sg*nrm[0]*ln*math.sin(math.radians(50)) + d[0]*ln*math.cos(math.radians(50)),
                 y0 + sg*nrm[1]*ln*math.sin(math.radians(50)) + d[1]*ln*math.cos(math.radians(50)))
            slots.append((s, e, w))
    boss = (0.0, yc - math.sqrt(rf**2 - cxw**2))
    return slots, boss

def trefoil(p):
    cy = -(p["pin_b"] + 15)
    return [((4.0*math.cos(math.radians(a)), cy + 4.0*math.sin(math.radians(a))), 3.6) for a in (90, 210, 330)] + [((0.0, cy), 2.9)]

def pin_angles(p):
    n = p["pin_count"] // 4
    return [(90.0 / n) * (k + 0.5) for k in range(n)]

def pin_points(p):
    pts = []
    for sx in (1, -1):
        for sy in (1, -1):
            for ph in pin_angles(p):
                r = math.radians(ph)
                pts.append((sx*p["pin_a"]*math.cos(r), sy*p["pin_b"]*math.sin(r), f"pin_a*cos({ph} deg)", f"pin_b*sin({ph} deg)"))
    return pts

def hang_points(p):
    return [(sx*p["arm_w"]/4, p["hang_bolt_y"], "arm_w/4", "hang_bolt_y") for sx in (1, -1)]

def bolt_points(p):
    pts = []
    for sx in (1, -1):
        for sy in (1, -1):
            pts.append((sx*p["arm_w"]/4, sy*p["bolt_d"], "arm_w/4", "bolt_d"))
            pts.append((sx*p["bolt_d"], sy*p["arm_w"]/4, "bolt_d", "arm_w/4"))
    return pts

# ---- コマンド ----
def points_sketch(name, pts, offset=None):
    """原点からの寸法 (式) で位置を決めた点だけのスケッチ。pts = [(x, y, 式x, 式y)]。"""
    c = [S("sketch.create", plane="XY", name=name, **({"offset": offset} if offset else {}))]
    for i, (x, y, ex, ey) in enumerate(pts, 1):
        c.append(S("sketch.point", point=[round(x, 4), round(y, 4)]))
        c.append(S("sketch.dimension", entities=["origin", f"p{i}"], type="horizontal", value=ex))
        c.append(S("sketch.dimension", entities=["origin", f"p{i}"], type="vertical", value=ey))
    return c + [S("sketch.finish")]

def shield(body, z0, h, o, tag):
    """外形を o (式) だけ内側にずらした盾の柱 (z0 から高さ h、どちらも式)。"""
    off = lambda base, sign: base if o == "0" else f"{base} {sign} ({o})"
    w = "W" if o == "0" else f"W - 2*({o})"
    return [
        S("solid.cylinder", radius=off("R_arc", "-"), height=h, base=["W/2 - R_arc", "Ytop - Ls", z0], operation="new", body_name=body, name=f"{tag}ArcR"),
        S("solid.cylinder", radius=off("R_arc", "-"), height=h, base=["R_arc - W/2", "Ytop - Ls", z0], operation="intersect", targets=[body], name=f"{tag}ArcL"),
        # 2 つの円の重なりは上にも尖るので、まっすぐな側辺より上を落とす
        S("solid.box", length="W + 10 mm", width="H", height=f"{h} + 2 mm", center=[0, "Ytop - Ls + H/2", f"{z0} + ({h})/2"],
          operation="cut", targets=[body], name=f"{tag}LensTop"),
        S("solid.box", length=w, width="Ls + 10 mm", height=h, center=[0, "Ytop - Ls/2 + 5 mm", f"{z0} + ({h})/2"], operation="join", targets=[body], name=f"{tag}Top"),
        S("solid.cylinder", radius=off("R_top", "+"), height=f"{h} + 2 mm", base=["W/4", "Y_top_c", f"{z0} - 1 mm"], operation="cut", targets=[body], name=f"{tag}DipR"),
        S("solid.cylinder", radius=off("R_top", "+"), height=f"{h} + 2 mm", base=["-W/4", "Y_top_c", f"{z0} - 1 mm"], operation="cut", targets=[body], name=f"{tag}DipL"),
    ]

def band(body, z0, h, o_out, o_in, tag):
    """外形から o_out..o_in の帯。"""
    return shield(body, z0, h, o_out, tag) + shield(f"{body}Cut", z0, h, o_in, f"{tag}In") + [
        S("solid.combine", target=body, tools=[f"{body}Cut"], operation="cut", name=f"{tag}Band")]

def r4(v): return round(v, 4)

def mount(p=P):
    c = []
    for k in LENGTHS:
        c.append(S("parameters.add", name=k, expression=f"{p[k]} mm"))
    for i, v in enumerate(p["rib_x"], 1): c.append(S("parameters.add", name=f"rib_x{i}", expression=f"{v} mm"))
    for i, v in enumerate(p["rib_y"], 1): c.append(S("parameters.add", name=f"rib_y{i}", expression=f"{v} mm"))
    for i, v in enumerate(p["dowel_v"], 1): c.append(S("parameters.add", name=f"dowel_v{i}", expression=f"{v} mm"))
    for i, v in enumerate(p["dowel_h"], 1): c.append(S("parameters.add", name=f"dowel_h{i}", expression=f"{v} mm"))
    c += [S("parameters.add", name="R_arc", expression="(W*W/4 + (H-Ls)*(H-Ls))/W"),
          S("parameters.add", name="R_top", expression="(W*W/16 + top_dip*top_dip)/(2*top_dip)"),
          S("parameters.add", name="Y_top_c", expression="Ytop - top_dip + R_top"),
          S("parameters.add", name="rivet_r", expression="(rivet_a*rivet_a + rivet_h*rivet_h)/(2*rivet_h)"),
          S("parameters.add", name="dowel_len", expression="2*dowel_depth - 1 mm")]
    ea, eb, rw = p["ell_a"], p["ell_b"], p["rib_w"]

    # 板
    c += shield("Board", 0, "T", "0", "Board")

    # 六角穴: 楕円から、つなぎ目の両側 arm_w/2 (連結板の腕の下) を除いたところ
    c += [S("sketch.create", plane="XY", name="HexField"),
          S("sketch.ellipse", center=[0, 0], major=[0, "ell_b"], minor_radius="ell_a"),
          S("sketch.constraint.coincident", a="p1", b="origin"),
          S("sketch.draw.dimensioned", command="sketch.rectangle.center",
            params=dict(center=[0, 0], corner=[p["arm_w"]/2, eb + 10]), dimensions=dict(width="arm_w", height="2*ell_b + 20 mm")),
          S("sketch.draw.dimensioned", command="sketch.rectangle.center",
            params=dict(center=[0, 0], corner=[ea + 10, p["arm_w"]/2]), dimensions=dict(width="2*ell_a + 20 mm", height="arm_w")),
          S("sketch.finish"),
          S("solid.cell_grid", sketch="HexField", profiles=[{"point": [sx*ea/2, sy*eb/2]} for sx in (1, -1) for sy in (1, -1)],
            shape="hexagon", size="hex_af", web="hex_web", through_all=True, clip="whole", targets=["Board"], name="HexHoles")]

    # ピン穴 (表から止まり穴)、皿ボルトの穴、水抜き
    c += points_sketch("PinPts", pin_points(p))
    c += points_sketch("BoltPts", bolt_points(p) + hang_points(p))
    c += points_sketch("DrainPts", [(sx*p["drain_x"], -p["drain_y"], "drain_x", "drain_y") for sx in (1, -1)])
    c += [S("solid.hole", sketch="PinPts", diameter="pin_hole", depth="pin_depth", name="PinHoles"),
          S("solid.hole", sketch="BoltPts", type="countersink", clearance="M3", head="ISO 10642", name="BoltHoles"),
          S("solid.hole", sketch="DrainPts", diameter="drain_d", name="Drains")]

    # 表の彫り込み: 上辺に沿ったシダの葉と真ん中の丸、下のクローバー
    slots, boss = frond_slots(p)
    c.append(S("sketch.create", plane="XY", name="Engraving"))
    for sx in (1, -1):
        for (a, b, w) in slots:
            c.append(S("sketch.slot.center_to_center", p0=[r4(sx*a[0]), r4(a[1])], p1=[r4(sx*b[0]), r4(b[1])], width=r4(w)))
    c.append(S("sketch.circle.center", center=[0, r4(boss[1])], radius=4.2))
    for (q, r) in trefoil(p):
        c.append(S("sketch.circle.center", center=[r4(q[0]), r4(q[1])], radius=r))
    c += [S("sketch.finish"),
          S("solid.extrude", sketch="Engraving", distance="engrave", operation="cut", targets=["Board"], name="Engrave")]

    # 裏のリブ: 外周の帯 + 格子 (外形の内側だけ) + 楕円の輪。楕円の中と連結板の下は空ける
    c += shield("Ribs", "T", "rib_h", "0", "RibOuter")
    c += shield("Inner", "T", "rib_h", "rib_w", "RibInner")
    first = True
    for i in (1, 2):
        for s in ("", "-"):
            c.append(S("solid.box", length="rib_w", width="2*Ytop", height="rib_h", center=[f"{s}rib_x{i}", 0, "T + rib_h/2"],
                       **({"operation": "new", "body_name": "Grid"} if first else {"operation": "join", "targets": ["Grid"]}),
                       name=f"GridV{i}{'L' if s else 'R'}"))
            first = False
    for i in (1, 2):
        for s in ("", "-"):
            c.append(S("solid.box", length="W", width="rib_w", height="rib_h", center=[0, f"{s}rib_y{i}", "T + rib_h/2"],
                       operation="join", targets=["Grid"], name=f"GridH{i}{'B' if s else 'T'}"))
    c += [S("solid.combine", target="Grid", tools=["Inner"], operation="intersect", keep_tools=True, name="GridClip"),
          S("solid.combine", target="Ribs", tools=["Inner"], operation="cut", name="RimBand"),
          S("solid.combine", target="Ribs", tools=["Grid"], operation="join", name="RibsJoin"),
          S("sketch.create", plane="XY", offset="T", name="RibEll"),
          S("sketch.ellipse", center=[0, 0], major=[0, "ell_b + 1 mm + rib_w"], minor_radius="ell_a + 1 mm + rib_w"),
          S("sketch.ellipse", center=[0, 0], major=[0, "ell_b + 1 mm"], minor_radius="ell_a + 1 mm"),
          S("sketch.constraint.coincident", a="p1", b="origin"),
          S("sketch.constraint.coincident", a="p6", b="origin"),
          S("sketch.finish"),
          S("solid.extrude", sketch="RibEll", profiles=[{"point": [0, eb + 1 + rw/2]}], distance="rib_h", operation="join", targets=["Ribs"], name="RingRib"),
          S("solid.extrude", sketch="RibEll", profiles=[{"point": [0, 0]}], distance="rib_h", operation="cut", targets=["Ribs"], name="RingClear"),
          S("solid.box", length="arm_w + 1 mm", width="arm_len + 1 mm", height="rib_h + 1 mm", center=[0, 0, "T + rib_h/2 + 0.5 mm"],
            operation="cut", targets=["Ribs"], name="ArmClearV"),
          S("solid.box", length="arm_len + 1 mm", width="arm_w + 1 mm", height="rib_h + 1 mm", center=[0, 0, "T + rib_h/2 + 0.5 mm"],
            operation="cut", targets=["Ribs"], name="ArmClearH"),
          S("solid.box", length="arm_w + 1 mm", width="Ytop + 10 mm - arm_len/2", height="rib_h + 1 mm",
            center=[0, "(arm_len/2 + Ytop + 10 mm)/2", "T + rib_h/2 + 0.5 mm"], operation="cut", targets=["Ribs"], name="HangClear")]

    # キーホール: 入口 key_head から上へ key_slot の溝。首 (幅 key_neck、深さ key_neck_t) の奥に頭の入る溝
    for s, tag in (("", "R"), ("-", "L")):
        c.append(S("solid.box", length="key_boss_w", width="key_boss_h", height="rib_h", center=[f"{s}key_x", "key_y", "T + rib_h/2"],
                   operation="join", targets=["Ribs"], name=f"KeyBoss{tag}"))
    zf, ch, zn = "T + key_floor", "rib_h - key_floor - key_neck_t", "T + rib_h - key_neck_t"
    for s, tag in (("", "R"), ("-", "L")):
        X = f"{s}key_x"
        c += [S("solid.cylinder", diameter="key_head", height="rib_h", base=[X, "key_y - key_slot/2", zf], operation="cut", targets=["Ribs"], name=f"KeyEntry{tag}"),
              S("solid.box", length="key_head", width="key_slot", height=ch, center=[X, "key_y", f"{zf} + ({ch})/2"], operation="cut", targets=["Ribs"], name=f"KeyChannel{tag}"),
              S("solid.cylinder", diameter="key_head", height=ch, base=[X, "key_y + key_slot/2", zf], operation="cut", targets=["Ribs"], name=f"KeyChannelEnd{tag}"),
              S("solid.box", length="key_neck", width="key_slot", height="key_neck_t + 1 mm", center=[X, "key_y", f"{zn} + (key_neck_t + 1 mm)/2"],
                operation="cut", targets=["Ribs"], name=f"KeyNeck{tag}"),
              S("solid.cylinder", diameter="key_neck", height="key_neck_t + 1 mm", base=[X, "key_y + key_slot/2", zn], operation="cut", targets=["Ribs"], name=f"KeyNeckEnd{tag}")]

    # 4 分割とダボ穴
    Q = ["Plate_TR", "Plate_TL", "Plate_BR", "Plate_BL"]
    c += [S("solid.combine", target="Board", tools=["Ribs"], operation="join", name="BoardRibs"),
          S("solid.split_body", body="Board", plane="YZ", name="SplitV"),
          S("solid.split_body", body="Board", plane="XZ", name="SplitHR"),
          S("solid.split_body", body="Board (1)", plane="XZ", name="SplitHL"),
          S("body.rename", body="Board", name="Plate_TR"),
          S("body.rename", body="Board (1)'", name="Plate_BR"),
          S("body.rename", body="Board (1) (1)", name="Plate_BL"),
          S("body.rename", body="Board (1)", name="Plate_TL")]
    for i in (1, 2):
        for s in ("", "-"):
            c.append(S("solid.cylinder", diameter="dowel_hole", height="2*dowel_depth", base=["-dowel_depth", f"{s}dowel_v{i}", "T/2"], axis="X",
                       operation="cut", targets=Q, name=f"DowelV{i}{'B' if s else 'T'}"))
            c.append(S("solid.cylinder", diameter="dowel_hole", height="2*dowel_depth", base=[f"{s}dowel_h{i}", "-dowel_depth", "T/2"], axis="Y",
                       operation="cut", targets=Q, name=f"DowelH{i}{'L' if s else 'R'}"))

    for i, (x, y) in enumerate(snap_points(p), 1):
        c.append(S("solid.cylinder", diameter="snap_hole", height="T + 2 mm", base=[r4(x), r4(y), "-1 mm"], operation="cut", targets=Q, name=f"SnapHoleB{i}"))

    # 十字の連結板: ボルトの穴と、壁側にナットの六角の凹み
    c += [S("solid.box", length="arm_w", width="arm_len", height="arm_t", center=[0, 0, "T + arm_t/2"], operation="new", body_name="Cross", name="CrossV"),
          S("solid.box", length="arm_len", width="arm_w", height="arm_t", center=[0, 0, "T + arm_t/2"], operation="join", targets=["Cross"], name="CrossH"),
          S("sketch.create", plane="XY", offset="T + arm_t", name="NutHex")]
    for i, (x, y, ex, ey) in enumerate(bolt_points(p)):
        c += [S("sketch.polygon.circumscribed", center=[x, y], diameter="nut_af", sides=6, angle=0),
              S("sketch.constraint.horizontal", line=f"l{6*i + 1}"),
              S("sketch.dimension", entities=["origin", f"c{2*i + 1}.center"], type="horizontal", value=ex),
              S("sketch.dimension", entities=["origin", f"c{2*i + 1}.center"], type="vertical", value=ey)]
    c += [S("sketch.finish"),
          S("solid.extrude", sketch="NutHex", distance="nut_depth", direction="negative", operation="cut", targets=["Cross"], name="NutPockets")]
    for i, (x, y, ex, ey) in enumerate(bolt_points(p) + hang_points(p), 1):
        c.append(S("solid.cylinder", diameter="bolt_clear", height="arm_t + 2 mm",
                   base=[("" if x > 0 else "-") + ex, ("" if y > 0 else "-") + ey, "T - 1 mm"], operation="cut", targets=["Cross"], name=f"CrossBolt{i}"))
    # 吊り輪と重ねるところ: 連結板の上の端の、壁側の半分を落とす
    c.append(S("solid.box", length="arm_w + 2 mm", width="hang_lap + 1 mm", height="arm_t/2 + 1 mm",
               center=[0, "arm_len/2 - hang_lap/2 + 0.5 mm", "T + arm_t*3/4 + 0.5 mm"], operation="cut", targets=["Cross"], name="CrossLap"))
    c += hanger(p)

    # 表の枠: 土台の帯、その上の盛り上がり、鋲 (球の頭)。板に当たる側 (Z>0) は削る
    c += band("Frame", "-frame_t", "frame_t", "0", "frame_w", "FrameBase")
    c += band("Ridge", "-frame_t - ridge_t", "ridge_t", "ridge_in", "ridge_out", "Ridge")
    c.append(S("solid.combine", target="Frame", tools=["Ridge"], operation="join", name="RidgeJoin"))
    sp = snap_points(p)
    for i, (x, y) in enumerate(rivets(p), 1):
        if any(math.dist((x, y), q) < 1e-6 for q in sp):
            continue
        c.append(S("solid.sphere", radius="rivet_r", center=[r4(x), r4(y), "-frame_t - ridge_t - rivet_h + rivet_r"], operation="join",
                   targets=["Frame"], name=f"Rivet{i}"))
    c.append(S("solid.box", length="W + 20 mm", width="H + 20 mm", height="10 mm", center=[0, "Ytop - H/2", "5 mm"], operation="cut",
               targets=["Frame"], name="FrameTrim"))
    # スナップの穴: 枠に穴と頭の入る 45° の皿
    for i, (x, y) in enumerate(sp, 1):
        c += [S("solid.cylinder", diameter="snap_hole", height="frame_t + ridge_t + 2 mm", base=[r4(x), r4(y), "-frame_t - ridge_t - 1 mm"],
                operation="cut", targets=["Frame"], name=f"SnapHoleF{i}"),
              S("solid.cone", radius="rivet_a + 0.1 mm", top_radius="snap_hole/2", height="rivet_a + 0.1 mm - snap_hole/2",
                base=[r4(x), r4(y), "-frame_t - ridge_t"], operation="cut", targets=["Frame"], name=f"SnapSinkF{i}")]
    # 枠を 6 つに分ける: 写しを範囲の箱で切り取る (最後の 1 つは元の体)
    names = list(FRAMES)
    for k, name in enumerate(names):
        x0, x1, y0, y1 = FRAMES[name]
        if k < len(names) - 1:
            c.append(S("solid.move", bodies=["Frame"], copy=True, body_name=name, translate=[0, 0, 0], name=f"{name}Copy"))
            target = name
        else:
            target = "Frame"
        c.append(S("solid.box", length=f"({x1}) - ({x0})", width=f"({y1}) - ({y0})", height="20 mm",
                   center=[f"(({x0}) + ({x1}))/2", f"(({y0}) + ({y1}))/2", 0], operation="intersect", targets=[target], name=f"{name}Clip"))
    c.append(S("body.rename", body="Frame", name=names[-1]))

    # ピン (立てて刷る: 軸、45° の傘、頭) とダボ。板の横に置く
    px = p["W"]/2 + 40
    c += [S("solid.cylinder", diameter="pin_d", height="pin_shaft", base=[px, 0, 0], operation="new", body_name="Pin", name="PinShaft"),
          S("solid.cone", diameter="pin_d", top_diameter="pin_head", height="(pin_head - pin_d)/2", base=[px, 0, "pin_shaft"],
            operation="join", targets=["Pin"], name="PinCone"),
          S("solid.cylinder", diameter="pin_head", height="pin_len - pin_shaft - (pin_head - pin_d)/2", base=[px, 0, "pin_shaft + (pin_head - pin_d)/2"],
            operation="join", targets=["Pin"], name="PinCap"),
          S("solid.cylinder", diameter="dowel_d", height="dowel_len", base=[px, 30, 0], operation="new", body_name="Dowel", name="DowelBody"),
          S("solid.chamfer", edges=[[px + p["dowel_d"]/2, 30, 0], [px + p["dowel_d"]/2, 30, 2*p["dowel_depth"] - 1]], distance=0.5, body="Dowel", name="DowelChamfer")]
    c += snap_pin(px, -30)
    c += snap_test(px + 40, 0)
    return c

def hanger(p):
    """吊り輪: 連結板の腕と同じ幅で、連結板の上の端に壁側の半分で重なり、板の裏に沿って上へ伸び、
    上辺の真ん中の尖りの上で壁と平行な輪になる。重ねたところは板の表から皿ボルト 2 本で留め、ナットは壁側の凹みに入れる。"""
    ring_c = "Ytop + hang_gap + hang_ring_d/2"
    y0 = "arm_len/2 - hang_lap"
    c = [S("solid.box", length="arm_w", width=f"({ring_c}) - ({y0})", height="arm_t", center=[0, f"(({ring_c}) + ({y0}))/2", "T + arm_t/2"],
           operation="new", body_name="Hanger", name="HangArm"),
         S("solid.cylinder", radius="hang_ring_d/2 + hang_ring_w", height="arm_t", base=[0, ring_c, "T"], operation="join", targets=["Hanger"], name="HangRingOuter"),
         S("solid.cylinder", diameter="hang_ring_d", height="arm_t + 2 mm", base=[0, ring_c, "T - 1 mm"], operation="cut", targets=["Hanger"], name="HangRingHole"),
         S("solid.box", length="arm_w + 2 mm", width="hang_lap + 1 mm", height="arm_t/2 + 1 mm",
           center=[0, "arm_len/2 - hang_lap/2 - 0.5 mm", "T + arm_t/4 - 0.5 mm"], operation="cut", targets=["Hanger"], name="HangLap")]
    for i, (x, y, ex, ey) in enumerate(hang_points(p), 1):
        c.append(S("solid.cylinder", diameter="bolt_clear", height="arm_t + 2 mm", base=[("" if x > 0 else "-") + ex, ey, "T - 1 mm"],
                   operation="cut", targets=["Hanger"], name=f"HangBolt{i}"))
    c.append(S("sketch.create", plane="XY", offset="T + arm_t", name="HangNutHex"))
    for i, (x, y, ex, ey) in enumerate(hang_points(p)):
        c += [S("sketch.polygon.circumscribed", center=[x, y], diameter="nut_af", sides=6, angle=0),
              S("sketch.constraint.horizontal", line=f"l{6*i + 1}"),
              S("sketch.dimension", entities=["origin", f"c{2*i + 1}.center"], type="horizontal", value=ex),
              S("sketch.dimension", entities=["origin", f"c{2*i + 1}.center"], type="vertical", value=ey)]
    c += [S("sketch.finish"),
          S("solid.extrude", sketch="HangNutHex", distance="nut_depth", direction="negative", operation="cut", targets=["Hanger"], name="HangNutPockets")]
    return c

def snap_pin(x, y, name="Snap"):
    """スナップピンを立てた向き (先が下、Z=0) で作る。先から: 返し (円錐)、軸、頭の下の 45° の円錐、丸い頭。
    頭の円錐は枠の皿より 0.1 mm 細いので、0.1 mm 沈んで座る。軸の長さは、そこから板の裏までと遊び。
    先から snap_slot_len まで割れ目を入れ、返しが穴を通るときに閉じる。"""
    shaft = "T + frame_t + ridge_t - (rivet_a - snap_shaft/2) - 0.1 mm + snap_slack"
    z_cone = f"snap_barb + {shaft}"
    z_top = f"{z_cone} + rivet_a - snap_shaft/2"
    return [
        S("solid.cone", radius="snap_shaft/2 - 0.4 mm", top_radius="snap_hole/2 + snap_catch", height="snap_barb", base=[x, y, 0],
          operation="new", body_name=name, name=f"{name}Barb"),
        S("solid.cylinder", diameter="snap_shaft", height=shaft, base=[x, y, "snap_barb"], operation="join", targets=[name], name=f"{name}Shaft"),
        S("solid.cone", radius="snap_shaft/2", top_radius="rivet_a", height="rivet_a - snap_shaft/2", base=[x, y, z_cone],
          operation="join", targets=[name], name=f"{name}Cone"),
        S("solid.sphere", radius="rivet_r", center=[x, y, f"{z_top} + rivet_h - rivet_r"], operation="new", body_name=f"{name}Dome", name=f"{name}DomeBall"),
        S("solid.box", length="10 mm", width="10 mm", height="10 mm", center=[x, y, f"{z_top} + 5 mm"],
          operation="intersect", targets=[f"{name}Dome"], name=f"{name}DomeTrim"),
        S("solid.combine", target=name, tools=[f"{name}Dome"], operation="join", name=f"{name}DomeJoin"),
        S("solid.box", length="snap_slot", width="10 mm", height="snap_slot_len + 1 mm", center=[x, y, "snap_slot_len/2 - 0.5 mm"],
          operation="cut", targets=[name], name=f"{name}Slot"),
    ]

def snap_test(x, y):
    """はめあいの試し片: 板と同じ厚さの片と、枠と同じ厚さで皿の付いた片に、SNAP_TEST_HOLES の穴を左から並べる。
    左の手前の角を落として向きの目印にする。"""
    c = []
    for body, h in (("SnapTestBoard", "T"), ("SnapTestFrame", "frame_t + ridge_t")):
        yy = y if body == "SnapTestBoard" else y + 20
        c += [S("solid.box", length="44 mm", width="14 mm", height=h, center=[x, yy, f"({h})/2"], operation="new", body_name=body, name=f"{body}Block"),
              S("solid.chamfer", edges=[[x - 22, yy - 7, 1]], distance=3, body=body, name=f"{body}Mark")]
        for i, d in enumerate(SNAP_TEST_HOLES):
            hx = x + (i - 1)*13
            c.append(S("solid.cylinder", diameter=f"{d} mm", height=f"{h} + 2 mm", base=[hx, yy, "-1 mm"], operation="cut", targets=[body], name=f"{body}Hole{i+1}"))
            if body == "SnapTestFrame":
                c.append(S("solid.cone", radius="rivet_a + 0.1 mm", top_radius=f"{d/2} mm", height=f"rivet_a + 0.1 mm - {d/2} mm",
                           base=[hx, yy, h], axis=[0, 0, -1], operation="cut", targets=[body], name=f"{body}Sink{i+1}"))
    return c

# ---- 印刷用 ----
def place_rows(rows, bbox, flip, gap=8.0):
    """部品を行ごとに並べ、ベッドの真ん中に置く移動。rows = [[(体の名前, Z まわりに 90° 回すか)]]。
    flip: X まわりに 180° 回して、表 (Z が小さい側) を上にする。"""
    moved = []
    for row in rows:
        r = []
        for name, turn in row:
            (x0, y0, z0), (x1, y1, z1) = bbox[name]
            if flip:
                y0, y1, z0, z1 = -y1, -y0, -z1, -z0
            if turn:
                x0, x1, y0, y1 = -y1, -y0, x0, x1
            r.append((name, turn, (x0, y0, z0), (x1, y1, z1)))
        moved.append(r)
    widths = [sum(b[3][0] - b[2][0] for b in r) + gap*(len(r) - 1) for r in moved]
    heights = [max(b[3][1] - b[2][1] for b in r) for r in moved]
    total_h = sum(heights) + gap*(len(moved) - 1)
    if max(widths) > MAX_PART or total_h > MAX_PART:
        raise SystemExit(f"print layout too large: {max(widths):.0f} x {total_h:.0f} mm")
    c, y = [], BED/2 + total_h/2
    for r, h, wd in zip(moved, heights, widths):
        x = BED/2 - wd/2
        for name, turn, lo, hi in r:
            if flip:
                c.append(S("solid.move", bodies=[name], axis=[1, 0, 0], angle="180 deg", origin=[0, 0, 0]))
            if turn:
                c.append(S("solid.move", bodies=[name], axis=[0, 0, 1], angle="90 deg", origin=[0, 0, 0]))
            c.append(S("solid.move", bodies=[name], translate=[r4(x - lo[0]), r4(y - h/2 - (lo[1] + hi[1])/2), r4(-lo[2])]))
            x += hi[0] - lo[0] + gap
        y -= h + gap
    return c

def print_pose(part, bbox, p=P):
    """印刷用に、部品を刷る向き (板は表を下、連結板は板側を下、枠は飾りを上) にしてベッドの真ん中に置き、3MF に書き出すコマンド。"""
    if part.startswith("plate_"):
        body = "Plate_" + part[-2:].upper()
        return place_rows([[(body, False)]], bbox, False) + [S("file.export", path=f"print/{part}.3mf", bodies=[body])]
    if part == "cross":
        return place_rows([[("Cross", False)]], bbox, False) + [S("file.export", path="print/cross.3mf", bodies=["Cross"])]
    if part == "hanger":   # 壁側を下にする (重ねたところの段とナットの凹みは壁側から見て上と下)
        return place_rows([[("Hanger", False)]], bbox, True) + [S("file.export", path="print/hanger.3mf", bodies=["Hanger"])]
    if part.startswith("frame_"):
        rows = PRINT_GROUPS[part]
        layout = [[(n, n == "Frame_Top") for n in row] for row in rows]
        return place_rows(layout, bbox, True) + [S("file.export", path=f"print/{part}.3mf", bodies=[n for row in rows for n in row])]
    # ピンは 5 列、ダボとスナップは 1 列ずつに並べる (snap_test は試し片とスナップ 3 本)
    px = p["W"]/2 + 40
    cols, pitch = 5, p["pin_head"] + 5
    rows = p["pin_count"] // cols
    x0 = BED/2 - (cols - 1)*pitch/2
    y0 = BED/2 - (rows - 1)*pitch/2 + 10
    dp = p["dowel_d"] + 5
    c = [S("solid.move", bodies=["Pin"], translate=[x0 - px, y0, 0]),
         S("solid.pattern.rectangular", bodies=["Pin"], dir1=[1, 0, 0], count1=cols, spacing1=pitch, dir2=[0, 1, 0], count2=rows, spacing2=pitch),
         S("solid.move", bodies=["Dowel"], translate=[BED/2 - 3.5*dp - px, y0 - 20 - 30, 0]),
         S("solid.pattern.rectangular", bodies=["Dowel"], dir1=[1, 0, 0], count1=8, spacing1=dp)]
    ns = len(snap_points(p)) + p["snap_spare"]
    sp = 2*p["rivet_a"] + 3
    if part == "snap_test":
        tx = px + 40
        c = [S("solid.move", bodies=["SnapTestBoard"], translate=[BED/2 - tx, 100, 0]),
             S("solid.move", bodies=["SnapTestFrame"], translate=[BED/2 - tx, 80 - 20, 0]),
             S("solid.move", bodies=["Snap"], translate=[BED/2 - 13 - px, 55 + 30, 0]),
             S("solid.pattern.rectangular", bodies=["Snap"], dir1=[1, 0, 0], count1=len(SNAP_TEST_HOLES), spacing1=13)]
        return c + [S("file.export", path="print/snap_test.3mf",
                      bodies=["SnapTestBoard", "SnapTestFrame", "Snap"] + [f"Snap ({i})" for i in range(2, len(SNAP_TEST_HOLES) + 1)])]
    c += [S("solid.move", bodies=["Snap"], translate=[BED/2 - (ns - 1)*sp/2 - px, 40 + 30, 0]),
          S("solid.pattern.rectangular", bodies=["Snap"], dir1=[1, 0, 0], count1=ns, spacing1=sp)]
    bodies = (["Pin"] + [f"Pin ({i})" for i in range(2, p["pin_count"] + 1)] + ["Dowel"] + [f"Dowel ({i})" for i in range(2, 9)]
              + ["Snap"] + [f"Snap ({i})" for i in range(2, ns + 1)])
    return c + [S("file.export", path="print/pins.3mf", bodies=bodies)]

# ---- 確かめ ----
def inside(poly, x, y):
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1)*(y - y1)/(y2 - y1) + x1:
            c = not c
    return c

def dist_to(poly, x, y): return min(math.dist((x, y), q) for q in poly)

def check_params(p):
    hw = p["W"]/2
    parts = {"plate (top)": (hw, p["Ytop"]), "plate (bottom)": (hw, p["H"] - p["Ytop"]), "cross": (p["arm_len"], p["arm_len"])}
    too_big = {k: v for k, v in parts.items() if max(v) > MAX_PART}
    if too_big:
        raise SystemExit(f"parts larger than {MAX_PART} mm: {too_big}")
    if p["pin_count"] % 4:
        raise SystemExit("pin_count must be a multiple of 4")
    field = loop(p, p["frame_w"])
    pr = p["pin_head"]/2
    for x, y, *_ in pin_points(p):
        if min(abs(x), abs(y)) - p["pin_hole"]/2 < 6:
            raise SystemExit(f"pin hole at ({x:.1f}, {y:.1f}) is within 6 mm of a seam")
        if not inside(field, x, y) or dist_to(field, x, y) < pr + 4:
            raise SystemExit(f"pin at ({x:.1f}, {y:.1f}) is too close to the frame")
        for bx, by, *_ in bolt_points(p):
            if math.dist((x, y), (bx, by)) < p["pin_hole"]/2 + CS_R + 2:
                raise SystemExit(f"pin at ({x:.1f}, {y:.1f}) is too close to the bolt at ({bx}, {by})")
    for hx, hy, *_ in hang_points(p):
        for x, y, *_ in pin_points(p):
            if math.dist((x, y), (hx, hy)) < p["pin_hole"]/2 + CS_R + 2:
                raise SystemExit(f"hanger bolt at ({hx}, {hy}) is too close to the pin at ({x:.1f}, {y:.1f})")
        for bx, by, *_ in bolt_points(p):
            if math.dist((bx, by), (hx, hy)) < 2*CS_R + 2:
                raise SystemExit(f"hanger bolt at ({hx}, {hy}) is too close to the bolt at ({bx}, {by})")
        if not (p["arm_len"]/2 - p["hang_lap"] + p["nut_af"] < hy < p["arm_len"]/2 - p["nut_af"]):
            raise SystemExit("hanger bolt is not inside the lap")
    if p["arm_len"]/2 - p["hang_lap"] < p["bolt_d"] + p["nut_af"]:
        raise SystemExit("the lap reaches the cross plate's own nut pocket")
    if p["pin_a"] - p["pin_hole"]/2 < p["ell_a"] + 1 or p["pin_b"] - p["pin_hole"]/2 < p["ell_b"] + 1:
        raise SystemExit("pin holes overlap the hex field")
    snaps(p)   # 枠の部品ごとに 2 つ置けなければ止まる
    slots, boss = frond_slots(p)
    for (a, b, w) in slots:
        for q in (a, b):
            if dist_to(field, *q) < w/2 + 1 or not inside(field, *q):
                raise SystemExit(f"frond at ({q[0]:.1f}, {q[1]:.1f}) runs into the frame")
            for x, y, *_ in pin_points(p):
                if math.dist(q, (x, y)) < pr + w/2 + 2:
                    raise SystemExit(f"frond at ({q[0]:.1f}, {q[1]:.1f}) runs into the pin at ({x:.1f}, {y:.1f})")
    for sx in (1, -1):
        d = (sx*p["drain_x"], -p["drain_y"])
        if not inside(field, *d) or dist_to(field, *d) < p["drain_d"]/2 + 1.5:
            raise SystemExit("a drain hole is under the frame")
    top_inner = loop(p, p["rib_w"])
    for sx in (1, -1):
        for cx, cy in ((sx*(p["key_x"] - p["key_boss_w"]/2), p["key_y"] + p["key_boss_h"]/2), (sx*(p["key_x"] + p["key_boss_w"]/2), p["key_y"] + p["key_boss_h"]/2)):
            if not inside(top_inner, cx, cy):
                raise SystemExit("a keyhole boss sticks out of the outline")

if __name__ == "__main__":
    if sys.argv[1] == "print":
        out, ev = sys.argv[2], json.load(open(sys.argv[3]))
        bbox = {b["name"]: (tuple(b["bbox"]["min"]), tuple(b["bbox"]["max"])) for b in ev["bodies"]}
        for part in PARTS:
            json.dump(script(print_pose(part, bbox)), open(f"{out}/{part}_print.json", "w"), indent=1)
    else:
        out = sys.argv[1]
        check_params(P)
        json.dump(script(mount()), open(f"{out}/mount.json", "w"), indent=1)
        print(f"R_arc {R_arc(P):.1f} mm, R_top {R_top(P):.1f} mm, {len(rivets(P))} rivets, pins at {', '.join(f'{a:g}' for a in pin_angles(P))} deg")
