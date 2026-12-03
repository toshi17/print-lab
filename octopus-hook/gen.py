"""タコ足フック (v3、組み立て式) の SolidCraft スクリプトを生成する。
座標: 掛けたときの向き。Z = 上、回転の軸が Z 軸、連結の輪の下が Z=0。単位 mm。

形 (参考の商品のサイズ図に合わせた): 上の大きな「?」形のフックをハンガーパイプに掛け、その軸のまわりに、
細長い筒と 4 本の足を持つ胴が回る。足は胴の下から水平に出て、角を丸めて直角に立ち上がる。
下に連結用の輪があり、別のタコ足フックを下に掛けられる。

部品は 3 つで、どれもサポートなしで刷れる向きで刷り、ネジでつなぐ。
- hook: 丸い輪のフック、S 字、まっすぐな軸。軸の先にオスネジ。寝かせて刷る (背中の平らな面を下に)。
  輪の曲げが層に沿う向きになるので、棒を細くできる。
- body: 足の付け根のふくらみ、細長い筒、4 本の足。軸が通る穴がある。下の面と足の下が同じ平面で、そのままベッドに置いて刷る。
- base: 連結の輪と、胴を受けるつば。つばの上からメスネジの穴。輪を下にして立てて刷る。
- hook_bar: hook の代わりに付ける、角棒 (高さ bar_h、奥行き bar_w) 用の四角い「?」形のフック。軸とネジは hook と同じ。
組み方: フックの軸を筒の上から通し、下に出た軸の先に base をねじ込む。軸の先が穴の底に当たって止まり、
そこでつばの上の面が胴の下の面を受ける。胴はつばの上で回る。"""
import json, math, sys

P = dict(
    height=155.0,    # 全体の高さ (商品: 約 15.5 cm)
    # フック (hook)
    rod_d=8.0,       # フックの棒と軸の太さ。寝かせて刷るので曲げは層に沿う向き (strength.py)
    hook_flat=0.8,   # フックの背中 (刷るときの下) を平らに削る深さ
    pipe_d=25.0,     # 掛けるハンガーパイプの太さ (この太さまで)
    pipe_clr=1.0,    # パイプが入口を通るときの余裕
    loop_w=55.0,     # フックの輪の外の幅 (商品のサイズ図から)
    s_rho=10.0,      # S 字の曲げの半径
    tip_deg=195.0,   # フックの先の角度 (輪の中心から見て、右 = 0 度、反時計回り)。商品は約 205 度だが、パイプの入口が狭くなる
    shaft_above=10.0, # 筒の上端から S 字の始まりまで (商品は約 19 mm だが、長くするとパイプの入口が狭くなる)
    # 角棒用のフック (hook_bar): 高さ bar_h、奥行き bar_w の角棒の上に乗る四角い「?」形
    bar_w=15.0,      # 角棒の奥行き (手前から奥)
    bar_h=30.0,      # 角棒の高さ
    bar_clr=1.0,     # 角棒の前後の面との隙間
    bar_lip=10.0,    # 奥の返しを、角棒の上の面から下ろす長さ
    bar_corner=4.8,  # 角の丸みの半径 (棒の中心線)。内側の丸み (これから棒の半径を引いたもの) は bar_clr より小さくする。
                     # 角棒は上の棒に接して乗るので、内側の丸みが大きいと角棒の角が当たる
    bar_s_rho=6.0,   # 角棒の下の S 字の曲げの半径
    bar_s_phi=45.0,  # S 字の傾き (度)
    # ネジ (軸の先のオス、base のメス)
    thread_p=1.5,    # ピッチ
    thread_clr=0.25, # メスネジを片側これだけ大きくする (刷ったネジのはめあい)
    hole_depth=7.5,  # base のネジ穴の深さ。軸の先が底に当たって止まる。メスネジは口から底まで切る (約 5 山。底の手前で止めると、山のない穴にオスネジの先が当たる)、
                     # オスネジはそれより 1.5 mm 長く切る (ねじ込み切ったとき、山のない軸がメスネジに当たらないように)
    # 胴 (body)
    bore_clr=0.4,    # 軸と筒の穴の隙間 (片側)
    node_r=10.0,     # 足の付け根のふくらみの半径
    node_h=6.0,      # ふくらみの円柱の高さ
    node_taper=18.0, # ふくらみの下の面から、筒の太さまで細くなるところまで
    barrel_r=8.0,    # 筒の半径 (商品: 太さ約 16 mm)
    barrel_top=81.0, # 筒の上端の高さ (商品のサイズ図から)
    # 足
    legs=4,
    leg_d=7.0,       # 足の太さ (商品は約 6 mm)
    leg_flat=0.5,    # 足の下 (刷るときのベッド側) を平らに削る深さ
    leg_bend=8.0,    # 足の角の曲げの半径 (中心線)
    leg_reach=46.0,  # 足の立ち上がりの中心の、軸からの距離 (商品: 幅約 10 cm)
    leg_rise=35.0,   # 足の下から先の上まで (商品: 約 3.5 cm)
    # base: 連結の輪とつば
    ring_ro=11.0,    # 輪の外の半径
    ring_ri=6.0,     # 輪の穴の半径 (穴の上は 45 度で尖らせる)
    ring_t=11.0,     # 輪の厚さ
    ring_round=1.2,  # 輪の角の丸み
    flat=0.8,        # 輪の底を、ベッドに乗るように平らに削る深さ
    neck_r=8.0,      # ネジ穴のまわりの首の半径
    flange_r=9.5,    # つばの半径
    flange_t=2.0,    # つばの円柱の部分の厚さ
)

def rnd(pt): return [round(pt[0], 4), round(pt[1], 4)]

# ---- 高さ (掛けたとき) ----
def ring_center_z(p=P): return p["ring_ro"] - p["flat"]

def base_z(p=P):
    """base の首の下端 (輪に埋まる)、ネジ穴の底、つばの上の面 (= 胴の下の面 = 足の下)。"""
    zr = ring_center_z(p)
    z_neck0 = zr + p["ring_ri"]*math.sqrt(2) + 0.5           # 輪の穴の尖った上端より上
    hole_bottom = z_neck0 + 0.5
    return z_neck0, hole_bottom, hole_bottom + p["hole_depth"]

def leg_path(p=P):
    """足の中心線 (r, z): ふくらみから水平に出る直線、角の円弧、立ち上がりの直線。"""
    zf = base_z(p)[2]
    rr = p["leg_d"]/2
    zl, rb = zf + rr - p["leg_flat"], p["leg_bend"]
    rc = p["leg_reach"] - rb
    tip_z = zf + p["leg_rise"] - rr                           # 先の丸めの中心 (先の上が leg_rise)
    return dict(start=(p["rod_d"]/2 + p["bore_clr"] + 1.0, zl), arc_start=(rc, zl), center=(rc, zl + rb),
                arc_end=(p["leg_reach"], zl + rb), tip=(p["leg_reach"], tip_z))

def loop_center_z(p=P): return p["height"] - p["loop_w"]/2

def s_bend(p=P):
    """S 字の傾き phi と直線の長さ L: 横に Rp、縦に V だけ進む。"""
    rp = p["loop_w"]/2 - p["rod_d"]/2
    V = loop_center_z(p) - (p["barrel_top"] + p["shaft_above"])
    rho = p["s_rho"]
    best = None
    for i in range(1, 8900):
        phi = math.radians(i/100)
        L = (rp - 2*rho*(1 - math.cos(phi))) / math.sin(phi)
        if L < 0:
            continue
        err = abs(2*rho*math.sin(phi) + L*math.cos(phi) - V)
        if best is None or err < best[0]:
            best = (err, phi, L)
    if best is None or best[0] > 0.05:
        raise SystemExit("S 字が合わない")
    return best[1], best[2]

def hook_path(p=P):
    """フックの中心線 (x, z)。輪の中心 C、S 字の点、先。"""
    rs = p["rod_d"]/2
    Rp = p["loop_w"]/2 - rs
    z1 = p["barrel_top"] + p["shaft_above"]
    phi, L = s_bend(p)
    rho = p["s_rho"]
    a1_end = (rho - rho*math.cos(phi), z1 + rho*math.sin(phi))
    d = (math.sin(phi), math.cos(phi))
    l_end = (a1_end[0] + L*d[0], a1_end[1] + L*d[1])
    a2_c = (l_end[0] - rho*math.cos(phi), l_end[1] + rho*math.sin(phi))
    zc = loop_center_z(p)
    th = math.radians(p["tip_deg"])
    return dict(Rp=Rp, z1=z1, phi=phi, a1_c=(rho, z1), a1_end=a1_end, l_end=l_end, a2_c=a2_c, right=(Rp, zc), C=(0.0, zc),
                tip=(Rp*math.cos(th), zc + Rp*math.sin(th)))

def opening(p=P):
    """フックの先と、S 字・軸・筒の上の角との隙間 (面から面)。パイプが通る入口の幅。"""
    h = hook_path(p); rs = p["rod_d"]/2
    tx, tz = h["tip"]
    pts = [(0.0, p["barrel_top"] + i) for i in range(0, int(h["z1"] - p["barrel_top"]) + 1)]
    rho, phi = p["s_rho"], h["phi"]
    for i in range(41):
        a = phi*i/40
        pts.append((rho - rho*math.cos(a), h["z1"] + rho*math.sin(a)))
        pts.append((h["a1_end"][0] + (h["l_end"][0]-h["a1_end"][0])*i/40, h["a1_end"][1] + (h["l_end"][1]-h["a1_end"][1])*i/40))
        pts.append((h["a2_c"][0] + rho*math.cos(phi - a), h["a2_c"][1] - rho*math.sin(phi - a)))
    rod = min(math.hypot(tx - x, tz - z) for x, z in pts) - 2*rs
    barrel = math.hypot(tx + p["barrel_r"], tz - p["barrel_top"]) - rs
    return min(rod, barrel)

# 平面: sketch (x, y) = 世界 (x, z) の縦の面。足は角度 a の縦の面 (sketch x = 半径の向き)
def vplane(a_deg=0.0):
    a = math.radians(a_deg)
    return {"origin": [0, 0, 0], "x_dir": [round(math.cos(a), 12), round(math.sin(a), 12), 0], "y_dir": [0, 0, 1]}

def revolve(name, pts, op, body=None, targets=None):
    c = [dict(command="sketch.create", params=dict(plane=vplane(), name=name + "Sketch")),
         dict(command="sketch.line", params=dict(points=[rnd(q) for q in pts], closed=True)),
         dict(command="sketch.finish", params={})]
    prm = dict(axis="Z", operation=op, name=name)
    if body: prm["body_name"] = body
    if targets: prm["targets"] = targets
    c.append(dict(command="solid.revolve", params=prm))
    return c

def thread_name(d, p=P): return f"C{d:g}x{p['thread_p']:g}x60"

# ---- hook ----
def hook(p=P):
    rs = p["rod_d"]/2
    h = hook_path(p)
    z_shaft = base_z(p)[1]                                   # 軸の先 (ネジ穴の底に当たる)
    c = [dict(command="solid.cylinder", params=dict(diameter=p["rod_d"], height=round(h["z1"] - z_shaft, 4), base=[0, 0, round(z_shaft, 4)],
                                                    operation="new", body_name="Hook", name="Shaft"))]
    c += [dict(command="sketch.create", params=dict(plane=vplane(), name="HookPathSketch")),
          dict(command="sketch.line", params=dict(points=[[0, round(h["z1"] - 2, 4)], rnd((0, h["z1"]))])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(h["a1_c"]), start="l1.end", end=rnd(h["a1_end"]), clockwise=True)),
          dict(command="sketch.line", params=dict(points=["a1.end", rnd(h["l_end"])])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(h["a2_c"]), start="l2.end", end=rnd(h["right"]))),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(h["C"]), start="a2.end", end=rnd(h["tip"]))),
          dict(command="sketch.finish", params={}),
          dict(command="solid.pipe", params=dict(path_sketch="HookPathSketch", path=["l1", "a1", "l2", "a2", "a3"], diameter=p["rod_d"],
                                                 operation="join", targets=["Hook"], name="HookRod"))]
    th = math.radians(p["tip_deg"])
    tx, tz = h["tip"]
    return c + hook_finish([round(tx + rs*math.cos(th), 4), 0, round(tz + rs*math.sin(th), 4)], p)

def hook_finish(tip_edge, p=P):
    """フックの先を丸め、軸の先にオスネジを切り、背中を平らにする (hook と hook_bar で同じ)。"""
    rs = p["rod_d"]/2
    z_shaft = base_z(p)[1]
    c = [dict(command="solid.fillet", params=dict(edges=[tip_edge], radius=rs - 0.8, name="TipRound"))]
    # 軸の先のオスネジ。先は面取りして、ねじ込みはじめを入りやすくする
    c.append(dict(command="solid.chamfer", params=dict(edges=[[rs, 0, round(z_shaft, 4)]], distance=0.8, name="ShaftChamfer")))
    c.append(dict(command="solid.thread", params={"face": [rs, 0, round(z_shaft + 2, 4)], "from": [0, 0, round(z_shaft, 4)],
                                                  "designation": thread_name(p["rod_d"], p), "modeled": True,
                                                  "length": p["hole_depth"] + 1.0, "name": "ShaftThread"}))
    # 背中を平らに (刷るときに下になる面。Y の負の側)
    c.append(dict(command="solid.box", params=dict(length=200, width=20, height=300, corner=[-100, round(-rs + p["hook_flat"] - 20, 4), -50],
                                                   operation="cut", targets=["Hook"], name="HookFlat")))
    return c

# ---- hook_bar ----
def bar_geom(p=P):
    """角棒用のフックの中心線 (x, z) と角棒の位置。角棒は x = ±bar_w/2 (軸の真上が真ん中)。
    前 (x の負の側) の脚は、角棒の下の S 字で軸 (x=0) につながる。奥 (x の正の側) は上の面から bar_lip だけ返す。
    掛け方: 角棒を奥の返しの下から入れ、フックを持ち上げて上に乗せる。そのため、角棒の下の面と S 字の間を
    bar_lip + bar_clr 空ける (角棒の幅の範囲で)。"""
    rs = p["rod_d"]/2
    xf = p["bar_w"]/2 + p["bar_clr"] + rs                      # 前と奥の脚の中心
    z1 = p["barrel_top"] + p["shaft_above"]
    rho, phi = p["bar_s_rho"], math.radians(p["bar_s_phi"])
    L = (xf - 2*rho*(1 - math.cos(phi))) / math.sin(phi)
    if L < 0:
        raise SystemExit("角棒用のフックの S 字が合わない")
    a1_c = (-rho, z1)                                          # 上に向かって左に曲がる
    a1_end = (-rho + rho*math.cos(phi), z1 + rho*math.sin(phi))
    d = (-math.sin(phi), math.cos(phi))
    l_end = (a1_end[0] + L*d[0], a1_end[1] + L*d[1])
    a2_c = (l_end[0] + rho*math.cos(phi), l_end[1] + rho*math.sin(phi))   # 右に曲がって、まっすぐ上へ
    z2 = a2_c[1]
    # S 字 (と軸) の、角棒の幅の範囲での一番高いところ (棒の太さを含む)
    half = p["bar_w"]/2 + p["bar_clr"]
    pts = [(0.0, z1)]
    for i in range(61):
        t = phi*i/60
        pts.append((-rho + rho*math.cos(t), z1 + rho*math.sin(t)))
        pts.append((a1_end[0] + L*d[0]*i/60, a1_end[1] + L*d[1]*i/60))
        pts.append((a2_c[0] - rho*math.cos(phi - t), a2_c[1] - rho*math.sin(phi - t)))
    top = -1e9
    for x, z in pts:
        dx = max(0.0, abs(x) - half)
        if dx < rs:
            top = max(top, z + math.sqrt(rs*rs - dx*dx))
    z_bb = top + p["bar_lip"] + p["bar_clr"]                   # 角棒の下の面
    z_bt = z_bb + p["bar_h"]                                   # 角棒の上の面 (上の棒が乗る)
    z_top = z_bt + rs
    return dict(xf=xf, z1=z1, a1_c=a1_c, a1_end=a1_end, l_end=l_end, a2_c=a2_c, z2=z2, s_top=top,
                z_bb=z_bb, z_bt=z_bt, z_top=z_top, z_lip=z_bt - p["bar_lip"], height=z_top + rs)

def hook_bar(p=P):
    rs = p["rod_d"]/2
    g = bar_geom(p)
    xf, zt, rc = g["xf"], g["z_top"], p["bar_corner"]
    z_shaft = base_z(p)[1]
    c = [dict(command="solid.cylinder", params=dict(diameter=p["rod_d"], height=round(g["z1"] - z_shaft, 4), base=[0, 0, round(z_shaft, 4)],
                                                    operation="new", body_name="Hook", name="Shaft"))]
    c += [dict(command="sketch.create", params=dict(plane=vplane(), name="HookPathSketch")),
          dict(command="sketch.line", params=dict(points=[[0, round(g["z1"] - 2, 4)], rnd((0, g["z1"]))])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(g["a1_c"]), start="l1.end", end=rnd(g["a1_end"]))),
          dict(command="sketch.line", params=dict(points=["a1.end", rnd(g["l_end"])])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(g["a2_c"]), start="l2.end", end=rnd((-xf, g["z2"])), clockwise=True)),
          dict(command="sketch.line", params=dict(points=["a2.end", rnd((-xf, zt - rc))])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd((-xf + rc, zt - rc)), start="l3.end", end=rnd((-xf + rc, zt)), clockwise=True)),
          dict(command="sketch.line", params=dict(points=["a3.end", rnd((xf - rc, zt))])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd((xf - rc, zt - rc)), start="l4.end", end=rnd((xf, zt - rc)), clockwise=True)),
          dict(command="sketch.line", params=dict(points=["a4.end", rnd((xf, g["z_lip"]))])),
          dict(command="sketch.finish", params={}),
          dict(command="solid.pipe", params=dict(path_sketch="HookPathSketch", path=["l1", "a1", "l2", "a2", "l3", "a3", "l4", "a4", "l5"],
                                                 diameter=p["rod_d"], operation="join", targets=["Hook"], name="HookRod"))]
    return c + hook_finish([round(xf + rs, 4), 0, round(g["z_lip"], 4)], p)

def bar_proxy(p=P, dz=0.0, dx=0.0, name="Bar"):
    """確認用の角棒 (Y に長い)。dz, dx だけずらせる。"""
    g = bar_geom(p)
    return [dict(command="solid.box", params=dict(length=p["bar_w"], width=120, height=p["bar_h"],
                                                  corner=[round(-p["bar_w"]/2 + dx, 4), -60, round(g["z_bb"] + dz, 4)],
                                                  operation="new", body_name=name))]

# ---- body ----
def body(p=P):
    zf = base_z(p)[2]
    rb = p["rod_d"]/2 + p["bore_clr"]
    R, Rb = p["node_r"], p["barrel_r"]
    prof = [(rb, zf - 1), (R, zf - 1), (R, zf + p["node_h"]), (Rb, zf + p["node_taper"]), (Rb, p["barrel_top"]), (rb, p["barrel_top"])]
    c = revolve("Hub", prof, "new", body="Body")
    c.append(dict(command="solid.chamfer", params=dict(edges=[[Rb, 0, p["barrel_top"]]], distance=1.0, name="BarrelTopChamfer")))
    lp = leg_path(p)
    rr = p["leg_d"]/2
    for i in range(p["legs"]):
        a = 45 + 360*i/p["legs"]
        nm = f"Leg{i}"
        c += [dict(command="sketch.create", params=dict(plane=vplane(a), name=nm + "Sketch")),
              dict(command="sketch.line", params=dict(points=[rnd(lp["start"]), rnd(lp["arc_start"])])),
              dict(command="sketch.arc.center_point", params=dict(center=rnd(lp["center"]), start="l1.end", end=rnd(lp["arc_end"]))),
              dict(command="sketch.line", params=dict(points=["a1.end", rnd(lp["tip"])])),
              dict(command="sketch.finish", params={}),
              dict(command="solid.pipe", params=dict(path_sketch=nm + "Sketch", path=["l1", "a1", "l2"], diameter=p["leg_d"],
                                                     operation="join", targets=["Body"], name=nm))]
        ar = math.radians(a)
        tr, tz = lp["tip"]
        c.append(dict(command="solid.fillet", params=dict(edges=[[round(tr*math.cos(ar) + rr, 4), round(tr*math.sin(ar), 4), round(tz, 4)]],
                                                          radius=rr - 0.8, name=nm + "Tip")))
    # 下を平らに (足の下とふくらみの下がベッドに乗る)、軸の穴を開け直す (足の付け根が穴に入るので)
    c.append(dict(command="solid.box", params=dict(length=200, width=200, height=20, corner=[-100, -100, round(zf - 20, 4)],
                                                   operation="cut", targets=["Body"], name="BodyFlat")))
    c.append(dict(command="solid.cylinder", params=dict(diameter=round(2*rb, 4), height=200, base=[0, 0, round(zf - 50, 4)],
                                                        operation="cut", targets=["Body"], name="Bore")))
    c.append(dict(command="solid.chamfer", params=dict(edges=[[rb, 0, round(zf, 4)]], distance=0.4, name="BoreChamfer")))
    return c

# ---- base ----
def base(p=P):
    c = []
    ro, ri = p["ring_ro"], p["ring_ri"]
    zr = ring_center_z(p)
    s = ri/math.sqrt(2)
    c += [dict(command="sketch.create", params=dict(plane=vplane(), name="RingSketch")),
          dict(command="sketch.circle.center", params=dict(center=[0, zr], radius=ro)),
          dict(command="sketch.arc.center_point", params=dict(center=[0, zr], start=rnd((s, zr + s)), end=rnd((-s, zr + s)), clockwise=True)),
          dict(command="sketch.line", params=dict(points=[rnd((-s, zr + s)), rnd((0, zr + ri*math.sqrt(2))), rnd((s, zr + s))])),
          dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=p["ring_t"], direction="symmetric", operation="new", body_name="Base", name="Ring",
                                                    profiles=[{"point": [0, zr - (ro + ri)/2]}]))]
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, p["ring_t"]/2, zr + ro], [0, -p["ring_t"]/2, zr + ro],
                                                             [0, p["ring_t"]/2, zr - ri], [0, -p["ring_t"]/2, zr - ri]],
                                                      radius=p["ring_round"], name="RingRound")))
    # 首とつば (回転体)。下の円錐は輪の厚さから首の太さまで 45 度、つばの下も 45 度 (サポートなし)
    zn, hb, zf = base_z(p)
    r0, rn, rf = p["ring_t"]/2, p["neck_r"], p["flange_r"]
    z_fc = zf - p["flange_t"] - (rf - rn)
    c += revolve("Neck", [(0, zn), (r0, zn), (rn, zn + (rn - r0)), (rn, z_fc), (rf, zf - p["flange_t"]), (rf, zf), (0, zf)], "join", targets=["Base"])
    # メスネジの穴: オスより片側 thread_clr 大きい
    dm = p["rod_d"] + 2*p["thread_clr"]
    c.append(dict(command="solid.hole", params=dict(position=[0, 0, round(zf, 4)], diameter=round(dm, 4), depth=p["hole_depth"],
                                                    targets=["Base"], name="ThreadHole")))
    c.append(dict(command="solid.thread", params={"face": [round(dm/2, 4), 0, round(zf - 2, 4)], "from": [0, 0, round(zf, 4)],
                                                  "designation": thread_name(round(dm, 4), p), "modeled": True,
                                                  "to_bottom": True, "name": "HoleThread"}))
    c.append(dict(command="solid.chamfer", params=dict(edges=[[rf, 0, round(zf, 4)]], distance=0.6, name="FlangeChamfer")))
    # 輪の底を平らに (ベッドに乗る)
    c.append(dict(command="solid.box", params=dict(length=100, width=100, height=20, corner=[-50, -50, -20], operation="cut",
                                                   targets=["Base"], name="BaseFlat")))
    return c

def script(cmds): return {"commands": cmds}

BED = 180.0

def print_pose(part, p=P, cx=None, cy=None):
    """刷る向きにして、ベッドの (cx, cy) (既定は真ん中) に置くコマンド。"""
    cx = BED/2 if cx is None else cx
    cy = BED/2 if cy is None else cy
    zn, hb, zf = base_z(p)
    if part in ("hook", "hook_bar"):
        # 背中 (Y の負の側の平らな面) を下に: X 軸まわりに +90 度 (Y が Z へ、Z が -Y へ)
        y_lo, z_hi = hb, (p["height"] if part == "hook" else bar_geom(p)["height"])
        return [dict(command="solid.move", params=dict(bodies=["Hook"], axis=[1, 0, 0], angle="90 deg", origin=[0, 0, 0],
                                                       translate=[round(cx, 4), round(cy + (y_lo + z_hi)/2, 4), round(p["rod_d"]/2 - p["hook_flat"], 4)]))]
    if part == "body":
        return [dict(command="solid.move", params=dict(bodies=["Body"], translate=[round(cx, 4), round(cy, 4), round(-zf, 4)]))]
    return [dict(command="solid.move", params=dict(bodies=["Base"], translate=[round(cx, 4), round(cy, 4), 0]))]

PLATE_MARGIN = 6.0   # ベッドの端からの余白
PLATE_GAP = 6.0      # 部品の間

def half_widths(p=P):
    """刷る向きでの、各部品の X の幅の半分。"""
    return {"hook": p["loop_w"]/2, "hook_bar": bar_geom(p)["xf"] + p["rod_d"]/2,
            "body": (p["leg_reach"] + p["leg_d"]/2)/math.sqrt(2), "base": p["ring_ro"]}

def plate_layout(hook_part, p=P):
    """1 枚のプレートにフック、胴、base を左から並べる: {部品: (cx, cy)}。"""
    w = half_widths(p)
    parts = (hook_part, "body", "base")
    total = sum(2*w[k] for k in parts) + PLATE_GAP*(len(parts) - 1)
    if total > BED - 2*PLATE_MARGIN:
        raise SystemExit(f"{hook_part} のプレートに部品が収まらない ({total:.0f} mm)")
    x, out = (BED - total)/2, {}          # 並び全体をベッドの真ん中に
    for k in parts:
        out[k] = (x + w[k], BED/2)
        x += 2*w[k] + PLATE_GAP
    return out

def plate_pose(hook_part, p=P):
    """組んだ状態 (assembly / assembly_bar) の 3 つの部品を、刷る向きで 1 枚のプレートに並べるコマンド。"""
    c = []
    for k, (cx, cy) in plate_layout(hook_part, p).items():
        c += print_pose(k, p, cx, cy)
    return c

PARTS = {"hook": hook, "hook_bar": hook_bar, "body": body, "base": base}

def check_params(p=P):
    o = opening(p)
    need = p["pipe_d"] + p["pipe_clr"]
    if o < need:
        raise SystemExit(f"フックの入口 {o:.1f} mm がパイプ {need:.1f} mm より狭い")
    if 2*p["ring_ri"] < p["rod_d"] + 1:
        raise SystemExit("連結の輪の穴にフックの棒が通らない")
    if p["barrel_r"] - (p["rod_d"]/2 + p["bore_clr"]) < 2.5:
        raise SystemExit("筒の壁が薄い")
    if p["neck_r"] - (p["rod_d"]/2 + p["thread_clr"]) < 2.5:
        raise SystemExit("ネジ穴のまわりの首が薄い")
    if p["height"] - base_z(p)[1] > 175 or bar_geom(p)["height"] - base_z(p)[1] > 175:
        raise SystemExit("フックが造形サイズを超える")
    g = bar_geom(p)
    if p["bar_corner"] - p["rod_d"]/2 >= p["bar_clr"]:
        raise SystemExit("角棒用のフックの内側の角の丸みが大きく、角棒の角が当たる")
    if g["z2"] > g["z_top"] - p["bar_corner"]:
        raise SystemExit("角棒用のフックの前の脚が短すぎる")

if __name__ == "__main__":
    out = sys.argv[1]
    check_params(P)
    for k, f in PARTS.items():
        json.dump(script(f()), open(f"{out}/{k}.json", "w"), indent=1)
        json.dump(script(print_pose(k)), open(f"{out}/{k}_print.json", "w"), indent=1)
    json.dump(script(hook() + body() + base()), open(f"{out}/assembly.json", "w"), indent=1)
    json.dump(script(hook_bar() + body() + base()), open(f"{out}/assembly_bar.json", "w"), indent=1)
    # 1 枚のプレートにまとめて刷る: plate (丸いフック)、plate_bar (角棒用のフック)
    json.dump(script(plate_pose("hook")), open(f"{out}/plate_print.json", "w"), indent=1)
    json.dump(script(plate_pose("hook_bar")), open(f"{out}/plate_bar_print.json", "w"), indent=1)
    h = hook_path(P)
    print(f"opening {opening(P):.1f} mm, S phi {math.degrees(h['phi']):.1f} deg, flange top (leg bottom) z {base_z(P)[2]:.1f}, "
          f"hook length {P['height'] - base_z(P)[1]:.1f}")
    g = bar_geom(P)
    print(f"bar hook: bar bottom z {g['z_bb']:.1f}, top z {g['z_bt']:.1f}, height {g['height']:.1f}, S top {g['s_top']:.1f}")
