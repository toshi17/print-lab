"""スリッパラック (v16) の SolidCraft スクリプトを生成する。参考の商品の形に寄せた版。
座標: X = 幅, Y = 壁から手前, Z = 上。壁の面は Y=0。単位 mm。部品は立てた向き (Z が上) で印刷する。

形: 楕円 (上下が半円) の背板の前に、底が平らな U 字フックと、その底の内側に乗せた円板を置き、円板の中心を軸で背板とつなぐ。
掛け方: 背板と U 字フックの間に、スリッパをかかとから上から差し込む。U の 2 本の爪が
それぞれの甲の内側に入り、つま先の奥が爪の先に乗って止まる。
甲の内側の側面は、爪と真ん中の円板の間に挟まって、ずれたり傾いたりしにくい。足裏は壁側、甲は手前を向く。
連結: 部品の上端のタブにキーホールが 2 つあり、上の部品の下のピン 2 本を通して drop だけ下げて掛ける。

部品: hanger = 洗面所のタオル掛けの下の段のバーに掛けるフック、rack = スリッパ 1 足を掛けるラック、link = ラックの間の繋ぎ。
組み方: hanger → rack → link → rack → link → rack …
上下のスリッパは重ねられない (上の段の足裏は U の後ろで押さえられて、下の段の甲の前に逃げられない)。

スリッパを掛けるには、爪の先から上に、つま先から甲の入り口までの長さ (冬用で約 15cm) と余裕の空きが要る。
甲を爪にかぶせるまでの間、足裏は背板と U の間にあって傾けられないので、スリッパを立てたまま上から下ろすことになるため。
バーは壁から 8.3cm 前まで出ているので、足裏をその前に通すとラックが深くなる (壁から約 18cm 出る)。
そこで足裏はピンの頭のすぐ前に置き、hanger はバーの下端から 1 段目の爪の先までを first_clear (16cm) 空けて、
スリッパを立てたまま上から下ろせるようにする (sole_front_of_bar = False)。
2 段目より下は上のラックの U が通り道にかかるので、ラックの間隔 (pitch) は下の爪の先から上のラックの U の底まで
insert_clear の空きをとる。"""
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
    # ラック
    rack_hp=130.0,  # ラックの背板の高さ。繋ぎと分け合って、どちらも 175 mm 以内に収める
    sole_t=50.0,    # スリッパの底の厚さ (冬用で 4-5cm と測った値の厚い方)
    sole_margin=2.0,   # 底と U の間の余裕
    sole_clr=0.5,      # 底の後ろとピンの頭の間の余裕
    hook_t=8.0,     # U 字フックの厚さ (Y)。爪を前後に押されても折れない太さ (strength.py)
    rod_w=10.0,     # U 字フックの棒の幅
    rack_build="X", # ラックを刷る向き: 横に寝かせる (積層が X)。爪と背板の曲げが層に沿う
    prong_x=32.0,   # 爪の中心 X (±)
    hook_top=111.0, # 爪の先の高さ (つま先の奥が乗る)
    hook_bottom=31.0,  # U の底 (外側) の高さ。円柱が下の部品のタブに当たらない高さ
    corner_r=16.0,  # U の底の外側の角の丸み (内側は rod_w だけ小さい)
    stem_d=20.0,    # 背板と円板をつなぐ軸の直径 (底の厚いスリッパに合わせて軸が長いので太め)
    clamp_gap=10.0, # 真ん中の円板と爪の内側の隙間 (スリッパの甲の内側の側面をここに挟む。冬用の厚いスリッパで約 1cm)
    disc_overlap=4.0,  # 円板を U の底に食い込ませる量 (つなぎ目の幅が広がり、強くなる)
    # スリッパを掛けるのに要る、爪の先から上の空き = つま先から甲の入り口までの長さ + 余裕
    toe_box=150.0,      # つま先から甲の入り口まで (冬用スリッパで測った値)
    insert_clear=160.0, # 2 段目より下: 爪の先から上のラックの U の底まで
    first_clear=160.0,  # 1 段目: バーの下端から爪の先まで
    sole_front_of_bar=False,  # True: 1 段目の足裏をバーの前に通す (バーの下は短くてよいが、ラックが深くなる)
    # 上の段のスリッパの下端と、下の段のスリッパの上端の間の余裕。
    # 上の段の足裏は U の後ろで押さえられて前に逃げられないので、上下のスリッパは重ねられない
    slipper_len=275.0,  # スリッパの長さ (26cm 用)
    toe_up=4.0,         # 爪の先から、掛けたスリッパの上端まで
    stack_margin=10.0,
    # 繋ぎ
    link_r=10.0,    # 繋ぎの四角い背板の角の丸み
    # タオル掛けの下の段のバー (測った値。断面は完全な四角ではなく誤差もあるので、余裕を 2mm とる)
    bar_gap=63.0,   # バーの裏と壁の隙間
    bar_d=20.0,     # バーの太さ (手前から奥)
    bar_h=15.0,     # バーの高さ (上下)
    bar_clr=2.0,    # バーの周りの余裕
    hanger_w=16.0,  # バーに掛けるフックの幅。左右のスリッパの間 (±21mm より内) に収める
    hanger_r=20.0,  # hanger の背板 (角を丸めた四角) の角の丸み
    lip=8.0,        # 棒の前に下ろす返しの長さ
)

def pin_front(p):
    """ピンの頭の前面 (壁から)。スリッパの底はこの前を通る。"""
    return p["t"] + (p["t"] + 2*p["clr"]) + p["head_len"]

def bar_front(p):
    """バーの前面 (壁から)。"""
    return p["bar_gap"] + p["bar_d"]

def sole_back(p):
    """掛けたスリッパの底の後ろの面 (壁から): ピンの頭の前。sole_front_of_bar ならバーの前。"""
    back = max(pin_front(p), bar_front(p) + p["bar_clr"]) if p["sole_front_of_bar"] else pin_front(p)
    return back + p["sole_clr"]

def sole_gap(p):
    """背板の前面から U 字フックの裏までの隙間: 底の後ろの面から、底の厚さと余裕。"""
    return sole_back(p) + p["sole_t"] + p["sole_margin"] - p["t"]

def link_hp(p):
    """ラックの間隔は、次の大きい方:
    - 下の爪の先から上のラックの U の底 (外側) までを insert_clear にする (下の段にスリッパを掛けられる)
    - 上の段のスリッパの下端が、下の段のスリッパの上端より stack_margin だけ上 (上下で重ならない)"""
    pitch = max(p["insert_clear"] + p["hook_top"] - p["hook_bottom"], p["slipper_len"] + p["stack_margin"])
    return pitch - 2*p["gap"] - p["rack_hp"], pitch

def hanger_geom(p):
    """hanger: 棒の下端、フックの内側の天井、部品の上端 (hanger の下端からの高さ)。"""
    prong = -p["gap"] - (p["rack_hp"] - p["hook_top"])   # 1 段目の爪の先
    bar_bot = prong + p["first_clear"]
    zt = bar_bot + p["bar_h"] + p["bar_clr"]
    return bar_bot, zt, zt + 5

def tab_top(p): return p["gap"] + p["pin_z"] + (p["neck_d"] + p["clr"]*2)/2 + 6  # 背板上端からタブ上端まで

def piece(kind, z0=0.0, p=P, tag=""):
    t, c = p["t"], []
    hp = {"hanger": lambda: hanger_geom(p)[2], "link": lambda: link_hp(p)[0], "rack": lambda: p["rack_hp"]}[kind]()
    n = lambda s: f"{tag}{s}"
    body = n(kind.capitalize())
    W = p["plate_w"]
    c.append(dict(command="sketch.create", params=dict(plane="XZ", name=n("PlateSketch"))))
    if kind == "link":
        # 繋ぎ: 角を丸めた四角
        c += [dict(command="sketch.line", params=dict(points=[[-W/2, -z0], [W/2, -z0], [W/2, -(z0+hp)], [-W/2, -(z0+hp)]], closed=True))]
        c += [dict(command="sketch.fillet", params=dict(a=a_, b=b_, radius=p["link_r"])) for a_, b_ in (("l1", "l2"), ("l2", "l3"), ("l3", "l4"), ("l4", "l1"))]
    elif kind == "hanger":
        # hanger: 角を大きく丸めた四角。上にフックが付く
        r = p["hanger_r"]
        c += [dict(command="sketch.line", params=dict(points=[[-W/2, -z0], [W/2, -z0], [W/2, -(z0+hp)], [-W/2, -(z0+hp)]], closed=True))]
        c += [dict(command="sketch.fillet", params=dict(a=a_, b=b_, radius=r)) for a_, b_ in (("l1", "l2"), ("l2", "l3"), ("l3", "l4"), ("l4", "l1"))]
    else:
        c.append(dict(command="sketch.slot.overall", params=dict(p0=[0, -z0], p1=[0, -(z0+hp)], width=W)))
    c += [dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=t, operation="new", body_name=body, name=n("Plate")))]
    if kind == "hanger":
        c += hanger(z0, p, n, body)
    else:
        c += tab(kind, z0, hp, p, n, body)
    c += pins(z0, p, n, body)
    if kind == "rack":
        c += u_hook(z0, p, n, body)
    return c

def hanger(z0, p, n, body):
    """バーに上から掛けるフック。背板がバーの裏を通り、上で前に折れてバーをまたぎ、前に返しを下ろす。
    棒の裏の隙間は塊で埋めて、がたつきを抑える。幅は左右のスリッパの間に収める。
    hanger は横に寝かせて刷るので、塊の下に斜面は要らない。"""
    t = p["t"]
    bar_bot, zt, ztop = hanger_geom(p)
    w = p["hanger_w"]
    Z = lambda z: z0 + z
    yb0 = p["bar_gap"] - p["bar_clr"]                     # 塊の前面 (棒の裏の手前)
    yf = p["bar_gap"] + p["bar_d"] + p["bar_clr"]          # 返しの裏
    yl = yf + 5                                            # 返しの前
    zlow = bar_bot - 2                                     # 塊の下
    c = []
    prof = [[0, Z(zlow)], [yb0, Z(zlow)], [yb0, Z(zt)], [yf, Z(zt)], [yf, Z(zt - p["lip"])],
            [yl, Z(zt - p["lip"])], [yl, Z(ztop)], [0, Z(ztop)]]
    c += [dict(command="sketch.create", params=dict(plane="YZ", name=n("HangerSketch"))),
          dict(command="sketch.line", params=dict(points=prof, closed=True)),
          dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=w, direction="symmetric", operation="join", targets=[body], name=n("Hanger")))]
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
    c.append(dict(command="solid.fillet", params=dict(edges=[[d*p["tab_w"]/2, (ty0+ty1)/2, top] for d in (-1, 1)], radius=12, name=n("TabRound"))))
    return c

def pins(z0, p, n, body):
    t, c = p["t"], []
    neck_len = t + p["clr"]*2
    for i, x in enumerate((-p["pin_x"], p["pin_x"])):
        c.append(dict(command="solid.cylinder", params=dict(diameter=p["neck_d"], height=neck_len, base=[x, t, z0+p["pin_z"]], axis="Y", operation="join", targets=[body], name=n(f"PinNeck{i}"))))
        c.append(dict(command="solid.cylinder", params=dict(diameter=p["head_d"], height=p["head_len"], base=[x, t+neck_len, z0+p["pin_z"]], axis="Y", operation="join", targets=[body], name=n(f"PinHead{i}"))))
    c.append(dict(command="solid.fillet", params=dict(edges=[[sx*p["pin_x"] + p["head_d"]/2, t+neck_len+p["head_len"], z0+p["pin_z"]] for sx in (-1, 1)], radius=1, name=n("PinRound"))))
    return c

def u_hook(z0, p, n, body):
    t, c = p["t"], []
    yb, ht, rw, px = t + sole_gap(p), p["hook_t"], p["rod_w"], p["prong_x"]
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
    zc = zb + rw - p["disc_overlap"] + R
    c.append(dict(command="solid.cylinder", params=dict(diameter=2*R, height=ht, base=[0, yb, zc], axis="Y", operation="new", body_name=n("DiscBody"), name=n("Disc"))))
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, yb + ht, zc + R]], radius=1.5, name=n("DiscRound"))))
    # 軸: 背板の前から円板の裏の中心まで
    c.append(dict(command="solid.cylinder", params=dict(diameter=p["stem_d"], height=yb - t + 1, base=[0, t - 0.01, zc], axis="Y", operation="join", targets=[body], name=n("Stem"))))
    c.append(dict(command="solid.combine", params=dict(target=body, tools=[n("HookBody"), n("DiscBody")], operation="join", name=n("JoinHook"))))
    return c

def script(cmds): return {"commands": cmds}

def handle_proxy(z_bar_bot, p, tag="H_"):
    """確認用のバー (棒と両端の脚)。"""
    y0 = p["bar_gap"]
    return [dict(command="solid.box", params=dict(length=170, width=p["bar_d"], height=p["bar_h"], corner=[-85, y0, z_bar_bot], operation="new", body_name=f"{tag}Bar")),
            dict(command="solid.box", params=dict(length=12, width=y0, height=p["bar_h"], corner=[-97, 0, z_bar_bot], operation="new", body_name=f"{tag}LegL")),
            dict(command="solid.box", params=dict(length=12, width=y0, height=p["bar_h"], corner=[85, 0, z_bar_bot], operation="new", body_name=f"{tag}LegR"))]

def layout(p=P, racks=2):
    """バーの下端を基準に、各部品の下端の高さを返す: [(kind, tag, z0), ...]。"""
    bar_bot = hanger_geom(p)[0]
    lh, pitch = link_hp(p)
    out, z = [("hanger", "A_", -bar_bot)], -bar_bot
    z -= p["rack_hp"] + p["gap"]
    for i in range(racks):
        out.append(("rack", f"R{i}_", z))
        if i < racks - 1:
            z -= lh + p["gap"]
            out.append(("link", f"L{i}_", z))
            z -= p["rack_hp"] + p["gap"]
    return out

def stack(p=P, racks=2):
    cmds = []
    for kind, tag, z0 in layout(p, racks):
        cmds += piece(kind, z0, p, tag)
    return cmds

def check_params(p):
    if not p["sole_front_of_bar"] and p["first_clear"] < p["insert_clear"]:
        raise SystemExit("first_clear must be at least insert_clear when the sole does not pass in front of the bar")
    if p["insert_clear"] < p["toe_box"] + p["toe_up"] + 5:
        raise SystemExit("insert_clear must leave room for the toe box above the prong")
    # hanger の棒の裏の塊は、下のラックのタブ (掛ける途中は drop だけ高い) より上
    if hanger_geom(p)[0] - 2 < tab_top(p) - p["gap"] + p["drop"]:
        raise SystemExit("first_clear is too small: the hanger's block would hit the rack's tab")

MAX_PART = 175.0   # A1 mini の造形サイズ 180 mm から余白を引いた、1 部品の高さの上限

BED = 180.0   # A1 mini のベッド (正方形)

def print_pose(kind, p=P):
    """印刷用に、部品を刷る向きにしてベッドの真ん中に置くコマンド。
    hanger と rack は X が上になるように寝かせる (Y 軸まわりに 90 度: X が -Z、Z が X へ行く)。"""
    body = kind.capitalize()
    depth = {"hanger": p["bar_gap"] + p["bar_d"] + p["bar_clr"] + 5,
             "rack": p["t"] + sole_gap(p) + p["hook_t"], "link": pin_front(p)}[kind]
    height = {"hanger": hanger_geom(p)[2], "rack": p["rack_hp"] + tab_top(p), "link": link_hp(p)[0] + tab_top(p)}[kind]
    lay_down = kind == "hanger" or (kind == "rack" and p["rack_build"] == "X")
    if lay_down:   # 回した後: X は 0..height、Y は 0..depth、Z は -W/2..W/2
        return [dict(command="solid.move", params=dict(bodies=[body], axis=[0, 1, 0], angle="90 deg", origin=[0, 0, 0],
                                                         translate=[(BED - height)/2, (BED - depth)/2, p["plate_w"]/2]))]
    return [dict(command="solid.move", params=dict(bodies=[body], translate=[BED/2, (BED - depth)/2, 0]))]

if __name__ == "__main__":
    out = sys.argv[1]
    for k in ("hanger", "rack", "link"):
        json.dump(script(print_pose(k)), open(f"{out}/{k}_print.json", "w"), indent=1)
    check_params(P)
    heights = {"hanger": hanger_geom(P)[2], "rack": P["rack_hp"] + tab_top(P), "link": link_hp(P)[0] + tab_top(P)}
    too_tall = {k: v for k, v in heights.items() if v > MAX_PART}
    if too_tall:
        raise SystemExit(f"parts taller than {MAX_PART} mm: {too_tall}")
    for k in ("hanger", "rack", "link"):
        json.dump(script(piece(k)), open(f"{out}/{k}.json", "w"), indent=1)
    json.dump(script(stack() + handle_proxy(0, P)), open(f"{out}/assembly.json", "w"), indent=1)
    lh, pitch = link_hp(P)
    bar_bot, zt, ztop = hanger_geom(P)
    first = -P["first_clear"]
    print(f"pitch {pitch}  heights: hanger {ztop:.1f} rack {P['rack_hp'] + tab_top(P):.1f} link {lh + tab_top(P):.1f}")
    print(f"from the bar bottom: 1st prong {first:.0f}, 2nd prong {first - pitch:.0f} mm")
