"""ビカクシダの着生板 (盾形) の SolidCraft スクリプトを生成する。
座標: 壁に掛けた向きで X = 幅、Y = 上、Z = 壁から手前の逆 (表が Z=0、板の裏が Z=T、壁側が Z=T+rib_h)。
縦と横のつなぎ目の交点が原点。単位 mm。

形: 幅 W、高さ H の盾。上辺は直線、側辺は Ls だけまっすぐ下りてから、側辺に接する弧で下端へ。
表の真ん中の楕円に六角穴を抜いて水苔を載せ、楕円の外のピンにテグスを掛けて押さえる。
裏は外周のリブ、楕円を囲む輪のリブ、その外の格子のリブで、壁から rib_h 浮かせる。
4 分割: 縦は中心、横は上から Ytop。突き合わせ面のダボで位置を合わせ、裏の十字の連結板に M3 皿ボルトで留める。
ナットは連結板の壁側の六角の凹みに入れる。

部品: plate_tr / plate_tl / plate_br / plate_bl = 板 (表を下にして刷る)、cross = 十字の連結板、
pins = テグス用のピン pin_count 本とダボ 8 本 (1 枚にまとめて刷る)。"""
import json, math, sys

P = dict(
    # 外形
    W=220.0,        # 幅
    H=270.0,        # 高さ
    Ls=150.0,       # 側辺のまっすぐな部分 (上から)
    Ytop=135.0,     # 上辺から横のつなぎ目まで
    T=6.0,          # 板厚
    Rc=10.0,        # 上の角の丸み
    # 水苔を載せる楕円と六角穴
    ell_a=75.0, ell_b=95.0,   # 楕円の半径 (横、縦)
    hex_af=8.0, hex_web=3.0,  # 六角穴の対辺、穴の間の壁
    # テグス用のピンと穴
    pin_a=82.0, pin_b=102.0,  # ピンを並べる楕円の半径
    pin_count=24,             # 4 の倍数。つなぎ目にかからないよう半分の角度ずらす
    pin_hole=5.2, pin_depth=5.0,
    pin_d=5.0, pin_head=9.0, pin_shaft=11.0, pin_len=14.0,  # 軸、傘、軸の長さ、全長 (傘の下は 45°)
    # 水抜き
    drain_x=10.0, drain_y=124.0, drain_d=4.0,  # つなぎ目から、原点から下へ、径
    # 裏のリブ
    rib_w=4.0, rib_h=10.0,
    rib_x=(40.0, 80.0), rib_y=(45.0, 90.0),     # 格子の位置 (±)
    # 十字の連結板と M3 皿ボルト
    arm_w=24.0, arm_len=170.0, arm_t=10.0,
    bolt_d=70.0,      # 中心からボルトまで (ボルトはつなぎ目から arm_w/4)
    bolt_clear=3.4, nut_af=5.8, nut_depth=2.6,
    # ダボ
    dowel_hole=3.2, dowel_depth=6.0, dowel_d=3.0,
    dowel_v=(30.0, 115.0), dowel_h=(30.0, 95.0),  # 縦と横のつなぎ目に沿った位置 (±)
    # キーホール (裏の台座の中)
    key_x=55.0, key_y=105.0, key_head=8.0, key_neck=4.0, key_slot=10.0, key_floor=2.0, key_neck_t=3.0,
    key_boss_w=20.0, key_boss_h=28.0,
)
MAX_PART = 175.0
BED = 180.0
PARTS = ("plate_tr", "plate_tl", "plate_br", "plate_bl", "cross", "pins")
LENGTHS = [k for k, v in P.items() if isinstance(v, float)]

def S(_cmd, **params): return dict(command=_cmd, params=params)
def script(cmds): return {"commands": cmds}
def R_arc(p): return (p["W"]**2/4 + (p["H"] - p["Ls"])**2) / p["W"]

def pin_angles(p):
    n = p["pin_count"] // 4
    return [(90.0 / n) * (k + 0.5) for k in range(n)]

def points_sketch(name, pts, offset=None):
    """原点からの寸法 (式) で位置を決めた点だけのスケッチ。pts = [(x, y, 式x, 式y)]。"""
    c = [S("sketch.create", plane="XY", name=name, **({"offset": offset} if offset else {}))]
    for i, (x, y, ex, ey) in enumerate(pts, 1):
        c.append(S("sketch.point", point=[round(x, 4), round(y, 4)]))
        c.append(S("sketch.dimension", entities=["origin", f"p{i}"], type="horizontal", value=ex))
        c.append(S("sketch.dimension", entities=["origin", f"p{i}"], type="vertical", value=ey))
    return c + [S("sketch.finish")]

def bolt_points(p):
    pts = []
    for sx in (1, -1):
        for sy in (1, -1):
            pts.append((sx*p["arm_w"]/4, sy*p["bolt_d"], "arm_w/4", "bolt_d"))
            pts.append((sx*p["bolt_d"], sy*p["arm_w"]/4, "bolt_d", "arm_w/4"))
    return pts

def shield(p, body, z0, h, o, tag):
    """外形を o だけ内側にずらした盾の柱 (z0 から高さ h)。o の式は名前で渡す (例 "rib_w")。"""
    r = "R_arc" if o == "0" else f"R_arc - {o}"
    c = [S("solid.cylinder", radius=r, height=h, base=["W/2 - R_arc", "Ytop - Ls", z0], operation="new", body_name=body, name=f"{tag}ArcR"),
         S("solid.cylinder", radius=r, height=h, base=["R_arc - W/2", "Ytop - Ls", z0], operation="intersect", targets=[body], name=f"{tag}ArcL")]
    if o == "0":
        c.append(S("solid.box", length="W", width="Ls", height=h, center=[0, "Ytop - Ls/2", f"{z0} + ({h})/2"],
                   operation="join", targets=[body], name=f"{tag}Top"))
    else:
        c.append(S("solid.box", length=f"W - 2*{o}", width=f"Ls - {o}", height=h, center=[0, f"Ytop - (Ls + {o})/2", f"{z0} + ({h})/2"],
                   operation="join", targets=[body], name=f"{tag}Top"))
    return c

def mount(p=P):
    c = []
    for k in LENGTHS:
        c.append(S("parameters.add", name=k, expression=f"{p[k]} mm"))
    for i, v in enumerate(p["rib_x"], 1): c.append(S("parameters.add", name=f"rib_x{i}", expression=f"{v} mm"))
    for i, v in enumerate(p["rib_y"], 1): c.append(S("parameters.add", name=f"rib_y{i}", expression=f"{v} mm"))
    for i, v in enumerate(p["dowel_v"], 1): c.append(S("parameters.add", name=f"dowel_v{i}", expression=f"{v} mm"))
    for i, v in enumerate(p["dowel_h"], 1): c.append(S("parameters.add", name=f"dowel_h{i}", expression=f"{v} mm"))
    c.append(S("parameters.add", name="R_arc", expression="(W*W/4 + (H-Ls)*(H-Ls))/W"))
    c.append(S("parameters.add", name="dowel_len", expression="2*dowel_depth - 1 mm"))
    W, H, Yt, T, rw, rh = p["W"], p["H"], p["Ytop"], p["T"], p["rib_w"], p["rib_h"]

    # 板
    c += shield(p, "Board", 0, "T", "0", "Board")
    c.append(S("solid.fillet", edges=[[W/2, Yt, T/2], [-W/2, Yt, T/2], [0, Yt - H, T/2]], radius="Rc", name="Corners"))

    # 六角穴: 楕円から、つなぎ目の両側 arm_w/2 (連結板の腕の下) を除いたところ
    ea, eb = p["ell_a"], p["ell_b"]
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
    pins = []
    for sx in (1, -1):
        for sy in (1, -1):
            for ph in pin_angles(p):
                r = math.radians(ph)
                pins.append((sx*p["pin_a"]*math.cos(r), sy*p["pin_b"]*math.sin(r), f"pin_a*cos({ph} deg)", f"pin_b*sin({ph} deg)"))
    c += points_sketch("PinPts", pins)
    c += points_sketch("BoltPts", bolt_points(p))
    c += points_sketch("DrainPts", [(sx*p["drain_x"], -p["drain_y"], "drain_x", "drain_y") for sx in (1, -1)])
    c += [S("solid.hole", sketch="PinPts", diameter="pin_hole", depth="pin_depth", name="PinHoles"),
          S("solid.hole", sketch="BoltPts", type="countersink", clearance="M3", head="ISO 10642", name="BoltHoles"),
          S("solid.hole", sketch="DrainPts", diameter="drain_d", name="Drains")]

    # 裏のリブ: 外周の帯 + 格子 (外形の内側だけ) + 楕円の輪。楕円の中と連結板の下は空ける
    c += shield(p, "Ribs", "T", "rib_h", "0", "RibOuter")
    c.append(S("solid.fillet", edges=[[W/2, Yt, T + rh/2], [-W/2, Yt, T + rh/2]], radius="Rc", name="RibOuterCorners"))
    c += shield(p, "Inner", "T", "rib_h", "rib_w", "RibInner")
    c.append(S("solid.fillet", edges=[[W/2 - rw, Yt - rw, T + rh/2], [-(W/2 - rw), Yt - rw, T + rh/2]], radius="Rc - rib_w", name="RibInnerCorners"))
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
            operation="cut", targets=["Ribs"], name="ArmClearH")]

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
    for i, (x, y, ex, ey) in enumerate(bolt_points(p), 1):
        c.append(S("solid.cylinder", diameter="bolt_clear", height="arm_t + 2 mm",
                   base=[("" if x > 0 else "-") + ex, ("" if y > 0 else "-") + ey, "T - 1 mm"], operation="cut", targets=["Cross"], name=f"CrossBolt{i}"))

    # ピン (立てて刷る: 軸、45° の傘、頭) とダボ。板の横に置く
    px = W/2 + 40
    c += [S("solid.cylinder", diameter="pin_d", height="pin_shaft", base=[px, 0, 0], operation="new", body_name="Pin", name="PinShaft"),
          S("solid.cone", diameter="pin_d", top_diameter="pin_head", height="(pin_head - pin_d)/2", base=[px, 0, "pin_shaft"],
            operation="join", targets=["Pin"], name="PinCone"),
          S("solid.cylinder", diameter="pin_head", height="pin_len - pin_shaft - (pin_head - pin_d)/2", base=[px, 0, "pin_shaft + (pin_head - pin_d)/2"],
            operation="join", targets=["Pin"], name="PinCap"),
          S("solid.cylinder", diameter="dowel_d", height="dowel_len", base=[px, 30, 0], operation="new", body_name="Dowel", name="DowelBody"),
          S("solid.chamfer", edges=[[px + p["dowel_d"]/2, 30, 0], [px + p["dowel_d"]/2, 30, 2*p["dowel_depth"] - 1]], distance=0.5, body="Dowel", name="DowelChamfer")]
    return c

def print_pose(part, p=P):
    """印刷用に、部品を刷る向き (板は表を下、連結板は板側を下) にしてベッドの真ん中に置き、3MF に書き出すコマンド。"""
    hw, top, bot = p["W"]/2, p["Ytop"], p["H"] - p["Ytop"]
    if part.startswith("plate_"):
        body = "Plate_" + part[-2:].upper()
        x0 = 0 if part.endswith("r") else -hw          # 部品の左端
        y0 = 0 if part[-2] == "t" else -bot           # 部品の下端
        h = top if part[-2] == "t" else bot
        return [S("solid.move", bodies=[body], translate=[(BED - hw)/2 - x0, (BED - h)/2 - y0, 0]),
                S("file.export", path=f"print/{part}.3mf", bodies=[body])]
    if part == "cross":
        return [S("solid.move", bodies=["Cross"], translate=[BED/2, BED/2, -p["T"]]),
                S("file.export", path="print/cross.3mf", bodies=["Cross"])]
    # ピンは 6 列、ダボは 1 列に並べる
    px = p["W"]/2 + 40
    cols, pitch = 6, p["pin_head"] + 5
    rows = p["pin_count"] // cols
    x0 = BED/2 - (cols - 1)*pitch/2
    y0 = BED/2 - (rows - 1)*pitch/2 + 10
    dp = p["dowel_d"] + 5
    c = [S("solid.move", bodies=["Pin"], translate=[x0 - px, y0, 0]),
         S("solid.pattern.rectangular", bodies=["Pin"], dir1=[1, 0, 0], count1=cols, spacing1=pitch, dir2=[0, 1, 0], count2=rows, spacing2=pitch),
         S("solid.move", bodies=["Dowel"], translate=[BED/2 - 3.5*dp - px, y0 - 20 - 30, 0]),
         S("solid.pattern.rectangular", bodies=["Dowel"], dir1=[1, 0, 0], count1=8, spacing1=dp)]
    bodies = ["Pin"] + [f"Pin ({i})" for i in range(2, p["pin_count"] + 1)] + ["Dowel"] + [f"Dowel ({i})" for i in range(2, 9)]
    return c + [S("file.export", path="print/pins.3mf", bodies=bodies)]

def check_params(p):
    hw = p["W"]/2
    parts = {"plate (top)": (hw, p["Ytop"]), "plate (bottom)": (hw, p["H"] - p["Ytop"]), "cross": (p["arm_len"], p["arm_len"])}
    too_big = {k: v for k, v in parts.items() if max(v) > MAX_PART}
    if too_big:
        raise SystemExit(f"parts larger than {MAX_PART} mm: {too_big}")
    if p["pin_count"] % 4:
        raise SystemExit("pin_count must be a multiple of 4")
    seam = p["pin_a"] * math.cos(math.radians(pin_angles(p)[-1])) - p["pin_hole"]/2
    if seam < 6:
        raise SystemExit(f"a pin hole comes {seam:.1f} mm from the seam (keep 6 mm)")
    if p["pin_a"] - p["pin_hole"]/2 < p["ell_a"] + 1 or p["pin_b"] - p["pin_hole"]/2 < p["ell_b"] + 1:
        raise SystemExit("pin holes overlap the hex field")

if __name__ == "__main__":
    out = sys.argv[1]
    check_params(P)
    json.dump(script(mount()), open(f"{out}/mount.json", "w"), indent=1)
    for part in PARTS:
        json.dump(script(print_pose(part)), open(f"{out}/{part}_print.json", "w"), indent=1)
    print(f"R_arc {R_arc(P):.2f} mm, pins at {', '.join(f'{a:g}' for a in pin_angles(P))} deg (each quarter)")
