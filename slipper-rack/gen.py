"""スリッパラック (v11) の SolidCraft スクリプトを生成する。参考の商品の形に寄せた版。
座標: X = 幅, Y = 扉から手前, Z = 上。扉の面は Y=0。単位 mm。部品は立てた向き (Z が上) で印刷する。

形: 楕円 (上下が半円) の背板の前に、底が平らな U 字フックと、その底の内側に乗せた円板を置き、円板の中心を軸で背板とつなぐ。
掛け方: 背板と U 字フックの間に、スリッパをかかとから上から差し込む。U の 2 本の爪が
それぞれの甲の内側に入り、つま先の奥が爪の先に乗って止まる。
甲の内側の側面は、爪と真ん中の円板の間に挟まって、ずれたり傾いたりしにくい。足裏は扉側、甲は手前を向く。
連結: 部品の上端のタブにキーホールが 2 つあり、上の部品の下のピン 2 本を通して drop だけ下げて掛ける。

部品: top = 1 段目 (上に洗面台の扉の取っ手に掛けるフック)、link = 繋ぎ、rack = 2 段目以降。
扉の取っ手の下が約 50cm しかないので、上下の爪の先の間隔を約 19cm に詰め、上のかかとと下のつま先を約 9cm 重ねる。"""
import json, sys

P = dict(
    t=5.0,          # 背板の厚さ
    plate_w=80.0,   # 背板の幅 (上下は半円)
    gap=12.0,       # 下の部品の背板の上端と、上の部品の下端の隙間 (真ん中で)
    drop=10.0,      # 掛けるときに落とし込む量
    pin_x=18.0,     # ピンとキーホールの X (±)
    pin_z=16.0,     # ピン中心の、部品下端からの高さ
    neck_d=7.0, head_d=12.0, head_len=3.0,
    clr=0.3,        # はめあいの隙間
    hole_d=13.0,    # キーホールの大きい穴
    tab_w=60.0,     # 連結タブの幅
    tab_drop=16.0,  # タブが背板から前に出る位置 (背板の上端から下へ)。楕円の上で幅が足りる高さ
    link_tab_drop=6.0,  # 繋ぎ (四角い背板) のタブが前に出る位置
    # ラック本体
    rack_hp=116.0,
    sole_gap=20.0,  # 背板の前面から U 字フックの裏までの隙間 (スリッパの底が通る)
    hook_t=6.0,     # U 字フックの厚さ (Y)
    rod_w=8.0,      # U 字フックの棒の幅
    prong_x=32.0,   # 爪の中心 X (±)。U の底の半円の中心線の半径も同じ
    hook_top=111.0, # 爪の先の高さ (つま先の奥が乗る)
    hook_bottom=31.0,  # U の底 (外側) の高さ。円柱が下の部品のタブに当たらない高さ
    corner_r=16.0,  # U の底の外側の角の丸み (内側は rod_w だけ小さい)
    stem_d=16.0,    # 背板と円板をつなぐ軸の直径
    clamp_gap=7.0,  # 真ん中の円板と爪の内側の隙間 (スリッパの甲の内側の側面をここに挟む)
    # 繋ぎ (短い。下の部品のタブが、掛けるときに持ち上げても繋ぎのタブに当たらない最小に近い高さ)
    link_hp=48.0,
    link_r=10.0,    # 繋ぎの四角い背板の角の丸み
    # 取っ手 (写真からの読み取り。棒の高さは推定)
    bar_gap=25.0,   # 棒の裏と扉の隙間
    bar_d=10.0,     # 棒の太さ (手前から奥)
    bar_h=15.0,     # 棒の高さ (上下)
    bar_clr=1.0,    # 棒の周りの余裕
    bar_drop=15.0,  # 棒の下端から爪の先までの距離 (つま先が棒に当たらないように)
    hanger_w=36.0,  # 取っ手に掛けるフックの幅
    lip=8.0,        # 棒の前に下ろす返しの長さ
)

def top_geom(p):
    """1 段目: 棒の位置と背板の高さ (部品の下端からの高さ)。"""
    bar_bot = p["hook_top"] + p["bar_drop"]
    zt = bar_bot + p["bar_h"] + p["bar_clr"]      # フックの内側の天井
    return bar_bot, zt, zt + 5                     # 5 = 天井の厚さ

def tab_top(p): return p["gap"] + p["pin_z"] + (p["neck_d"] + p["clr"]*2)/2 + 6  # 背板上端からタブ上端まで

def piece(kind, z0=0.0, p=P, tag=""):
    t, c = p["t"], []
    hp = top_geom(p)[2] if kind == "top" else p[f"{kind}_hp"]
    n = lambda s: f"{tag}{s}"
    body = n(kind.capitalize())
    W = p["plate_w"]
    c.append(dict(command="sketch.create", params=dict(plane="XZ", name=n("PlateSketch"))))
    if kind == "link":
        # 繋ぎ: 角を丸めた四角 (短いので楕円にできない)
        c += [dict(command="sketch.line", params=dict(points=[[-W/2, -z0], [W/2, -z0], [W/2, -(z0+hp)], [-W/2, -(z0+hp)]], closed=True))]
        c += [dict(command="sketch.fillet", params=dict(a=a_, b=b_, radius=p["link_r"])) for a_, b_ in (("l1", "l2"), ("l2", "l3"), ("l3", "l4"), ("l4", "l1"))]
    else:
        # 背板: 上下が半円の楕円
        c.append(dict(command="sketch.slot.overall", params=dict(p0=[0, -z0], p1=[0, -(z0+hp)], width=W)))
    c += [dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=t, operation="new", body_name=body, name=n("Plate")))]
    if kind == "top":
        c += hanger(z0, p, n, body)
    else:
        c += tab(kind, z0, hp, p, n, body)
    c += pins_and_hook(kind, z0, p, n, body)
    return c

def hanger(z0, p, n, body):
    """取っ手の棒に上から掛けるフック。背板が棒の裏を通り、上で前に折れて棒をまたぎ、前に返しを下ろす。
    棒の裏の隙間は 45 度の下面を持つ塊で埋めて、がたつきを抑える。"""
    t = p["t"]
    bar_bot, zt, ztop = top_geom(p)
    yb0 = p["bar_gap"] - p["bar_clr"]                     # 塊の前面 (棒の裏の手前)
    yf = p["bar_gap"] + p["bar_d"] + p["bar_clr"]          # 返しの裏
    yl = yf + 5                                            # 返しの前
    zlow = z0 + bar_bot - 2 - (yb0 - t)                    # 塊の下 (45 度で背板へ)
    Z = lambda z: z0 + z
    prof = [[0, zlow], [t, zlow], [yb0, Z(bar_bot - 2)], [yb0, Z(zt)], [yf, Z(zt)], [yf, Z(zt - p["lip"])],
            [yl, Z(zt - p["lip"])], [yl, Z(ztop)], [0, Z(ztop)]]
    c = [dict(command="sketch.create", params=dict(plane="YZ", name=n("HangerSketch"))),
         dict(command="sketch.line", params=dict(points=prof, closed=True)),
         dict(command="sketch.finish", params={}),
         dict(command="solid.extrude", params=dict(distance=p["hanger_w"], direction="symmetric", operation="join", targets=[body], name=n("Hanger")))]
    # 角を丸める: 上の前の角、返しの下の前の角、幅方向の上の角
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, yl, Z(ztop)]], radius=4, name=n("HangerRound"))))
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, yl, Z(zt - p["lip"])]], radius=2, name=n("LipRound"))))
    return c

def tab(kind, z0, hp, p, n, body):
    t, c = p["t"], []
    # 連結タブ: 背板の上の方から前に出て、上の部品の背板の前に立ち上がる
    ty0, ty1 = t + p["clr"], t + p["clr"] + t
    top = z0 + hp + tab_top(p)
    hj = z0 + hp - (p["link_tab_drop"] if kind == "link" else p["tab_drop"])
    hb = hj - (ty1 - t)
    prof = [[0, hb], [t, hb], [ty1, hj], [ty1, top], [ty0, top], [ty0, z0+hp+1], [t, z0+hp+1], [t, hj+0.01], [0, hj+0.01]]
    c += [dict(command="sketch.create", params=dict(plane="YZ", name=n("TabSketch"))),
          dict(command="sketch.line", params=dict(points=prof, closed=True)),
          dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=p["tab_w"], direction="symmetric", operation="join", targets=[body], name=n("Tab")))]
    # キーホール
    zf = z0 + hp + p["gap"] + p["pin_z"]
    zi = zf - p["drop"]
    sw = p["neck_d"] + 2*p["clr"]
    for nm, draw in (("Keyhole", lambda x: dict(command="sketch.circle.center", params=dict(center=[x, -zi], diameter=p["hole_d"]))),
                     ("KeySlot", lambda x: dict(command="sketch.slot.center_to_center", params=dict(p0=[x, -zi], p1=[x, -zf], width=sw)))):
        c.append(dict(command="sketch.create", params=dict(plane="XZ", name=n(nm+"Sketch"))))
        c += [draw(x) for x in (-p["pin_x"], p["pin_x"])]
        c += [dict(command="sketch.finish", params={}),
              dict(command="solid.extrude", params=dict(through_all=True, direction="symmetric", operation="cut", targets=[body], name=n(nm)))]
    # タブの上の角を丸める
    c.append(dict(command="solid.fillet", params=dict(edges=[[d*p["tab_w"]/2, (ty0+ty1)/2, top] for d in (-1, 1)], radius=12, name=n("TabRound"))))
    return c

def pins_and_hook(kind, z0, p, n, body):
    t, c = p["t"], []
    # ピン
    neck_len = t + p["clr"]*2
    for i, x in enumerate((-p["pin_x"], p["pin_x"])):
        c.append(dict(command="solid.cylinder", params=dict(diameter=p["neck_d"], height=neck_len, base=[x, t, z0+p["pin_z"]], axis="Y", operation="join", targets=[body], name=n(f"PinNeck{i}"))))
        c.append(dict(command="solid.cylinder", params=dict(diameter=p["head_d"], height=p["head_len"], base=[x, t+neck_len, z0+p["pin_z"]], axis="Y", operation="join", targets=[body], name=n(f"PinHead{i}"))))
    c.append(dict(command="solid.fillet", params=dict(edges=[[sx*p["pin_x"] + p["head_d"]/2, t+neck_len+p["head_len"], z0+p["pin_z"]] for sx in (-1, 1)], radius=1, name=n("PinRound"))))
    if kind in ("rack", "top"):
        yb, ht, rw, px = t + p["sole_gap"], p["hook_t"], p["rod_w"], p["prong_x"]
        top_z = z0 + p["hook_top"]
        zb = z0 + p["hook_bottom"]
        ro, ri = px + rw/2, px - rw/2
        # U 字フック: 2 本の爪と、角を丸めた平らな底 (XZ スケッチ: y = -z)
        S = lambda x, z: [x, -z]
        pts = [S(ro, top_z), S(ro, zb), S(-ro, zb), S(-ro, top_z), S(-ri, top_z), S(-ri, zb+rw), S(ri, zb+rw), S(ri, top_z)]
        rt, co = rw/2 - 0.05, p["corner_r"]
        fil = [("l1", "l2", co), ("l2", "l3", co), ("l5", "l6", co - rw), ("l6", "l7", co - rw),
               ("l3", "l4", rt), ("l4", "l5", rt), ("l7", "l8", rt), ("l8", "l1", rt)]
        c += [dict(command="sketch.create", params=dict(plane="XZ", offset=str(yb), name=n("HookSketch"))),
              dict(command="sketch.line", params=dict(points=pts, closed=True))]
        c += [dict(command="sketch.fillet", params=dict(a=a_, b=b_, radius=r)) for a_, b_, r in fil]
        c += [dict(command="sketch.finish", params={}),
              dict(command="solid.extrude", params=dict(distance=ht, operation="new", body_name=n("HookBody"), name=n("Hook")))]
        c.append(dict(command="solid.fillet", params=dict(edges=[[px, yb + ht, top_z]], radius=2, name=n("HookRound"))))
        # 真ん中の円板: U と同じ面に置き、U の底の内側に乗せてつなぐ。爪との隙間にスリッパの甲の内側の側面を挟む
        R = ri - p["clamp_gap"]
        zc = zb + rw - 2 + R            # 円板の下を U の底に 2mm 食い込ませる
        c.append(dict(command="solid.cylinder", params=dict(diameter=2*R, height=ht, base=[0, yb, zc], axis="Y", operation="new", body_name=n("DiscBody"), name=n("Disc"))))
        c.append(dict(command="solid.fillet", params=dict(edges=[[0, yb + ht, zc + R]], radius=1.5, name=n("DiscRound"))))
        # 軸: 背板の前から円板の裏の中心まで
        c.append(dict(command="solid.cylinder", params=dict(diameter=p["stem_d"], height=yb - t + 1, base=[0, t - 0.01, zc], axis="Y", operation="join", targets=[body], name=n("Stem"))))
        c.append(dict(command="solid.combine", params=dict(target=body, tools=[n("HookBody"), n("DiscBody")], operation="join", name=n("JoinHook"))))
    return c

def script(cmds): return {"commands": cmds}

def handle_proxy(z_bar_bot, p, tag="H_"):
    """確認用の取っ手 (棒と脚)。"""
    y0 = p["bar_gap"]
    return [dict(command="solid.box", params=dict(length=170, width=p["bar_d"], height=p["bar_h"], corner=[-85, y0, z_bar_bot], operation="new", body_name=f"{tag}Bar")),
            dict(command="solid.box", params=dict(length=12, width=y0, height=p["bar_h"], corner=[-97, 0, z_bar_bot], operation="new", body_name=f"{tag}LegL")),
            dict(command="solid.box", params=dict(length=12, width=y0, height=p["bar_h"], corner=[85, 0, z_bar_bot], operation="new", body_name=f"{tag}LegR"))]

def stack(p=P, drop_link=0.0, drop_rack=0.0):
    """1 段目 + 繋ぎ + 2 段目を組んだ位置で並べる (drop_*: 掛けるときに持ち上げた状態)。"""
    pl, pr = p["link_hp"] + p["gap"], p["rack_hp"] + p["gap"]
    return (piece("top", 0, tag="A_") + piece("link", -pl + drop_link, tag="B_")
            + piece("rack", -pl - pr + drop_rack, tag="C_"))

if __name__ == "__main__":
    out = sys.argv[1]
    for k in ("top", "link", "rack"):
        json.dump(script(piece(k)), open(f"{out}/{k}.json", "w"), indent=1)
    json.dump(script(stack() + handle_proxy(top_geom(P)[0], P)), open(f"{out}/assembly.json", "w"), indent=1)
    pitch = P["link_hp"] + P["gap"] + P["rack_hp"] + P["gap"]
    bar_bot, zt, ztop = top_geom(P)
    print("pitch", pitch, "heights: top", ztop, "link", P["link_hp"] + tab_top(P), "rack", P["rack_hp"] + tab_top(P))
    print("bar top above 1st prong tip:", bar_bot + P["bar_h"] - P["hook_top"], "mm")
