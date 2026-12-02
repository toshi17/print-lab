"""タコ足フック (v1) の SolidCraft スクリプトを生成する。
座標: Z = 上 (ベッドの面が Z=0)、回転の軸が Z 軸。単位 mm。刷る向きのまま (掛けたときと同じ向き) で作る。

形: 上の「?」形のフックをハンガーパイプに掛け、その軸のまわりに、4 本の足を持つ胴が回る。
足は胴から 45 度で斜め下へ出て、底で丸く曲がって上に立ち上がる (U の底に物を掛ける)。
フックの軸の下には連結用の輪があり、別のタコ足フックを下に掛けられる。

部品は 2 つの体 (Hook と Body) で、はめ込んだ状態で一度に刷る (print in place)。
- Hook: 下から 輪 → 首 → つば (上下が 45 度の円錐) → 軸 → S 字 → 輪の形のフック。輪の下がベッドに乗る。
- Body: 胴 (筒) と 4 本の足。胴の下の面はつばの上の円錐に隙間 gap で向き合い、掛けたときはここに乗って回る。
  足の U の底がベッドに乗る。
サポートなしで刷れるように、下向きの面は 45 度以上にしている:
- つばの上下、胴の下は 45 度の円錐。胴の下の一番低い円は、4 本の足が下から支える (足の間は短いブリッジ)。
- フックの輪の頂上は丸めずに 45 度の 2 本の直線で尖らせる (パイプはこの V に乗る)。
- フックの先だけは宙に浮く島になるので、ベッドからサポートを立てる (slice.json)。"""
import json, math, sys

P = dict(
    gap=0.5,         # 回る部分の隙間 (面に垂直に)。45 度の面では高さで gap*√2
    # フック (Hook)
    rod_d=11.0,      # フックの棒と軸の太さ。輪の横の曲げが層をはがす向きなので太め (strength.py)
    pipe_d=25.0,     # 掛けるハンガーパイプの太さ (この太さまで)
    pipe_clr=1.5,    # パイプが入口を通るときの余裕
    loop_ri=16.0,    # フックの輪の内側の半径 (円の部分)
    s_rho=14.0,      # S 字の曲げの半径
    s_phi=45.0,      # S 字の傾き (度)。45 度より寝かせるとサポートが要る
    tip_deg=162.0,   # フックの先の角度 (輪の中心から見て、右 = 0 度、反時計回り)
    shaft_above=4.0, # 胴の上端から S 字の始まりまで
    # 連結の輪
    ring_ro=11.5,    # 外の半径
    ring_ri=6.0,     # 穴の半径 (穴の上は 45 度で尖らせる)
    ring_t=11.0,     # 厚さ (首の太さと同じ)
    ring_round=1.5,  # 角の丸み
    flat=0.8,        # 輪と足の底を、ベッドに乗るように平らに削る深さ
    # つば
    flange_r=10.0,   # つばの半径
    flange_band=2.0, # つばの真ん中の円柱の部分の高さ
    # 胴 (Body)
    hub_r=12.0,      # 胴の外の半径
    hub_top=60.0,    # 胴の上端の高さ
    hub_v_r=9.0,     # 胴の下の、一番低い円の半径
    # 足
    legs=4,
    leg_d=10.0,      # 足の太さ
    leg_bend=7.0,    # 足の底の曲げの半径 (中心線)
    leg_top=45.0,    # 足の先の高さ (ベッドから)
)

def flange_z(p=P):
    """つばの下の円錐の下端 (輪の上端)、つばの円錐の上端の高さ。"""
    z0 = 2*p["ring_ro"] - p["flat"]           # 輪の上端
    rs = p["rod_d"]/2
    z1 = z0 + (p["flange_r"] - rs) + p["flange_band"] + (p["flange_r"] - rs)
    return z0, z1

def hub_cone_c(p=P):
    """胴の下の内側の円錐: z = c - r (つばの上の円錐から gap だけ離す)。"""
    z0, _ = flange_z(p)
    rs = p["rod_d"]/2
    top_band = z0 + (p["flange_r"] - rs) + p["flange_band"]   # つばの円柱の上端
    return top_band + p["flange_r"] + p["gap"]*math.sqrt(2)

def leg_path(p=P):
    """足の中心線 (r, z): 胴から 45 度で下る直線、底の円弧、立ち上がりの直線。"""
    c = hub_cone_c(p)
    rr = p["leg_d"]/2
    zb = p["leg_bend"] + rr - p["flat"]          # 円弧の中心の高さ (底の中心線が rr - flat)
    s = p["leg_bend"]/math.sqrt(2)
    a_start_z = zb - s
    a_start_r = c - a_start_z                      # 直線 z = c - r の上
    rc = a_start_r + s
    r0 = p["hub_v_r"] - 3.0                        # 足の始まり (胴の中)
    return dict(start=(r0, c - r0), arc_start=(a_start_r, a_start_z), center=(rc, zb),
                arc_end=(rc + p["leg_bend"], zb), tip=(rc + p["leg_bend"], p["leg_top"] - rr))

def hook_path(p=P):
    """フックの中心線 (x, z)。輪の中心 C、S 字の点、輪の頂点、先。"""
    rs = p["rod_d"]/2
    Rp = p["loop_ri"] + rs
    z1 = p["hub_top"] + p["shaft_above"]
    phi = math.radians(p["s_phi"]); rho = p["s_rho"]
    L = (Rp - 2*rho*(1 - math.cos(phi))) / math.sin(phi)
    if L < 0:
        raise SystemExit("S 字が長すぎる")
    # 1 つ目の円弧: (0, z1) から右に曲がる (中心 (rho, z1))
    a1_end = (rho - rho*math.cos(phi), z1 + rho*math.sin(phi))
    d = (math.sin(phi), math.cos(phi))
    l_end = (a1_end[0] + L*d[0], a1_end[1] + L*d[1])
    a2_c = (l_end[0] - rho*math.cos(phi), l_end[1] + rho*math.sin(phi)) # 2 つ目は左に曲がる
    zc = a2_c[1]
    C = (0.0, zc)
    th = math.radians(p["tip_deg"])
    return dict(Rp=Rp, z1=z1, a1_c=(rho, z1), a1_end=a1_end, l_end=l_end, a2_c=a2_c, right=(Rp, zc), C=C,
                q1=(Rp*math.cos(math.pi/4), zc + Rp*math.sin(math.pi/4)), apex=(0.0, zc + Rp*math.sqrt(2)),
                q2=(-Rp*math.cos(math.pi/4), zc + Rp*math.sin(math.pi/4)), tip=(Rp*math.cos(th), zc + Rp*math.sin(th)))

def opening(p=P):
    """フックの先と、S 字・軸・胴の上の角との隙間 (面から面)。パイプが通る入口の幅。"""
    h = hook_path(p); rs = p["rod_d"]/2
    tx, tz = h["tip"]
    pts = [(0.0, z) for z in [p["hub_top"] + i for i in range(0, int(h["z1"] - p["hub_top"]) + 1)]]
    rho, phi = p["s_rho"], math.radians(p["s_phi"])
    for i in range(41):
        a = phi*i/40
        pts.append((rho - rho*math.cos(a), h["z1"] + rho*math.sin(a)))
        pts.append((h["a1_end"][0] + (h["l_end"][0]-h["a1_end"][0])*i/40, h["a1_end"][1] + (h["l_end"][1]-h["a1_end"][1])*i/40))
        pts.append((h["a2_c"][0] + rho*math.cos(phi - a), h["a2_c"][1] - rho*math.sin(phi - a)))
    rod = min(math.hypot(tx - x, tz - z) for x, z in pts) - 2*rs
    hub = math.hypot(tx + p["hub_r"], tz - p["hub_top"]) - rs
    return min(rod, hub)

# 平面: sketch (x, y) = 世界 (x, z) の縦の面。足は角度 a の縦の面 (sketch x = 半径の向き)
def vplane(a_deg=0.0):
    a = math.radians(a_deg)
    return {"origin": [0, 0, 0], "x_dir": [round(math.cos(a), 12), round(math.sin(a), 12), 0], "y_dir": [0, 0, 1]}

def rnd(pt): return [round(pt[0], 4), round(pt[1], 4)]

def revolve(name, pts, op, body=None, targets=None):
    c = [dict(command="sketch.create", params=dict(plane=vplane(), name=name + "Sketch")),
         dict(command="sketch.line", params=dict(points=[rnd(q) for q in pts], closed=True)),
         dict(command="sketch.finish", params={})]
    prm = dict(axis="Z", operation=op, name=name)
    if body: prm["body_name"] = body
    if targets: prm["targets"] = targets
    c.append(dict(command="solid.revolve", params=prm))
    return c

def hook(p=P):
    rs = p["rod_d"]/2
    c = []
    # 連結の輪 (XZ の面、Y に厚さ)。穴の上は 45 度で尖らせる
    ro, ri = p["ring_ro"], p["ring_ri"]
    zr = ro - p["flat"]
    s = ri/math.sqrt(2)
    c += [dict(command="sketch.create", params=dict(plane=vplane(), name="RingSketch")),
          dict(command="sketch.circle.center", params=dict(center=[0, zr], radius=ro)),
          dict(command="sketch.arc.center_point", params=dict(center=[0, zr], start=rnd((s, zr + s)), end=rnd((-s, zr + s)), clockwise=True)),
          dict(command="sketch.line", params=dict(points=[rnd((-s, zr + s)), rnd((0, zr + ri*math.sqrt(2))), rnd((s, zr + s))])),
          dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=p["ring_t"], direction="symmetric", operation="new", body_name="Hook", name="Ring",
                                                    profiles=[{"point": [0, zr - (ro + ri)/2]}]))]
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, p["ring_t"]/2, zr + ro], [0, -p["ring_t"]/2, zr + ro],
                                                             [0, p["ring_t"]/2, zr - ri], [0, -p["ring_t"]/2, zr - ri]],
                                                      radius=p["ring_round"], name="RingRound")))
    # 首とつば (回転体)
    z0, z1 = flange_z(p)
    R = p["flange_r"]
    zb0 = z0 + (R - rs)
    zb1 = zb0 + p["flange_band"]
    zn = zr + ri*math.sqrt(2) + 0.5       # 首の下端: 輪の穴の尖った上端より上 (穴をふさがない)
    c += revolve("Flange", [(0, zn), (rs, zn), (rs, z0), (R, zb0), (R, zb1), (rs, z1), (0, z1)], "join", targets=["Hook"])
    # 軸と S 字と輪の右半分 (1 本のパイプ)
    h = hook_path(p)
    zs = z1 - 2
    c += [dict(command="sketch.create", params=dict(plane=vplane(), name="HookPathSketch")),
          dict(command="sketch.line", params=dict(points=[[0, round(zs, 4)], rnd((0, h["z1"]))])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(h["a1_c"]), start=rnd((0, h["z1"])), end=rnd(h["a1_end"]), clockwise=True)),
          dict(command="sketch.line", params=dict(points=["a1.end", rnd(h["l_end"])])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(h["a2_c"]), start="l2.end", end=rnd(h["right"]))),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(h["C"]), start="a2.end", end=rnd(h["q1"]))),
          dict(command="sketch.line", params=dict(points=["a3.end", rnd(h["apex"]), rnd(h["q2"])])),
          dict(command="sketch.arc.center_point", params=dict(center=rnd(h["C"]), start="l4.end", end=rnd(h["tip"]))),
          dict(command="sketch.finish", params={}),
          dict(command="solid.pipe", params=dict(path_sketch="HookPathSketch", path=["l1", "a1", "l2", "a2", "a3", "l3", "l4", "a4"], diameter=p["rod_d"],
                                                 operation="join", targets=["Hook"], name="HookRod"))]
    # フックの先を丸める (足の先と同じ)
    th = math.radians(p["tip_deg"])
    tx, tz = h["tip"]
    c.append(dict(command="solid.fillet", params=dict(edges=[[round(tx + rs*math.cos(th), 4), 0, round(tz + rs*math.sin(th), 4)]],
                                                      radius=rs - 1, name="TipRound")))
    return c

def clearance_profile(p=P):
    """胴と足から削る、回る部分の逃げ (回転体): 軸の穴と、つばの上の円錐の下。"""
    rs = p["rod_d"]/2
    cz = hub_cone_c(p)
    rcut = p["flange_r"] + 1.2
    z0, _ = flange_z(p)
    return [(0, z0 - 2), (rcut, z0 - 2), (rcut, cz - rcut), (rs + p["gap"], cz - rs - p["gap"]), (rs + p["gap"], 300), (0, 300)]

def body(p=P):
    rs = p["rod_d"]/2
    cz = hub_cone_c(p)
    rb = rs + p["gap"]
    rv = p["hub_v_r"]; zv = cz - rv
    R = p["hub_r"]
    c = revolve("Hub", [(rb, cz - rb), (rv, zv), (R, zv + (R - rv)), (R, p["hub_top"]), (rb, p["hub_top"])], "new", body="Body")
    c.append(dict(command="solid.chamfer", params=dict(edges=[[R, 0, p["hub_top"]]], distance=1.5, name="HubTopChamfer")))
    lp = leg_path(p)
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
        # 先は丸める (同じ太さの球を付けると、球と円柱が接する線で作れない)
        c.append(dict(command="solid.fillet", params=dict(edges=[[round(tr*math.cos(ar) + p["leg_d"]/2, 4), round(tr*math.sin(ar), 4), round(tz, 4)]],
                                                          radius=p["leg_d"]/2 - 1, name=nm + "Tip")))
    c += revolve("Clearance", clearance_profile(p), "cut", targets=["Body"])
    return c

def flatten(p=P):
    """輪と足の底を平らにする (Z<0 を削る)。"""
    return [dict(command="solid.box", params=dict(length=300, width=300, height=20, corner=[-150, -150, -20], operation="cut",
                                                  targets=["Hook", "Body"], name="Flatten"))]

def script(cmds): return {"commands": cmds}

BED = 180.0

def print_pose():
    return [dict(command="solid.move", params=dict(bodies=["Hook", "Body"], translate=[BED/2, BED/2, 0]))]

def check_params(p=P):
    o = opening(p)
    need = p["pipe_d"] + p["pipe_clr"]
    if o < need:
        raise SystemExit(f"フックの入口 {o:.1f} mm がパイプ {need:.1f} mm より狭い")
    if 2*p["ring_ri"] < p["rod_d"] + 1:
        raise SystemExit("連結の輪の穴にフックの棒が通らない")

if __name__ == "__main__":
    out = sys.argv[1]
    check_params(P)
    json.dump(script(hook() + body() + flatten()), open(f"{out}/octopus-hook.json", "w"), indent=1)
    json.dump(script(print_pose()), open(f"{out}/octopus-hook_print.json", "w"), indent=1)
    h = hook_path(P); lp = leg_path(P)
    print(f"opening {opening(P):.1f} mm, top {h['apex'][1] + P['rod_d']/2:.1f}, "
          f"leg tip r {lp['tip'][0] + P['leg_d']/2:.1f}, hub cone c {hub_cone_c(P):.2f}")
