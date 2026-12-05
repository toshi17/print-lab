"""スリッパラック (v17) の SolidCraft スクリプトを生成する。参考の商品の形に寄せた版。
座標: X = 幅, Y = 壁から手前, Z = 上。壁の面は Y=0。単位 mm。部品は立てた向き (Z が上) で印刷する。

形: 楕円 (上下が半円) の背板の前に、底が平らな U 字フックと、その底の内側に乗せた円板を置き、円板の中心を軸で背板とつなぐ。
掛け方: 背板と U 字フックの間に、スリッパをかかとから上から差し込む。U の 2 本の爪が
それぞれの甲の内側に入り、つま先の奥が爪の先に乗って止まる。
甲の内側の側面は、爪と真ん中の円板の間に挟まって、ずれたり傾いたりしにくい。足裏は壁側、甲は手前を向く。
連結: 部品の上端のタブにキーホールが 2 つあり、上の部品の下のピン 2 本を通して drop だけ下げて掛ける。

部品: hanger = 洗面所のタオル掛けに掛けるフック、rack = スリッパ 1 足を掛けるラック、link = 繋ぎ。
組み方: hanger → link → rack → link → rack …

hanger はタオル掛けの上下 2 本のバーで押さえる。上のバーに上から掛けて重さを支え、下のバーの裏には当て (spacer) を入れる。
スリッパは壁から前に出ているので、その重さでラックの上が壁から離れようとし、hanger の下を手前に引く。
当てが下のバーの裏に当たってそれを止める。当てが受けるのは縦の面なので、hanger が少し浮いても効く。
当ては別の部品にする。hanger の背板は両方のバーの裏を通るので、上のバーの裏 (25mm) を通れない大きな当ては付けられない。
取り付け: hanger をタオル掛けの上から、バーの裏に沿って下ろして上のバーに掛ける。次に当てを上下のバーの間から差し込み、
背板の蟻溝のレールに上からはめて下ろす。当ての溝は上がふさがっていて、レールの上端に乗って止まる。
上下のスリッパは重ねられない (上の段の足裏は U の後ろで押さえられて、下の段の甲の前に逃げられない)。

スリッパを掛けるには、爪の先から上に、つま先から甲の入り口までの長さ (冬用で約 15cm) と余裕の空きが要る。
甲を爪にかぶせるまでの間、足裏は背板と U の間にあって傾けられないので、スリッパを立てたまま上から下ろすことになるため。
下のバーは壁から 8.3cm 前まで出ているので、足裏をその前に通すとラックが深くなる (壁から約 18cm 出る)。
そこで足裏はピンの頭のすぐ前に置き、下のバーの下端から 1 段目の爪の先までを insert_clear 以上空けて、
スリッパを立てたまま上から下ろせるようにする。hanger を上のバーまで伸ばすとこの空きで 175mm を超えるので、
hanger と 1 段目のラックの間に繋ぎを 1 つ入れる。
2 段目より下は上のラックの U が通り道にかかるので、ラックの間隔 (pitch) は下の爪の先から上のラックの U の底まで
insert_clear の空きをとる。"""
import json, sys

P = dict(
    t=4.5,          # 背板の厚さ。幅 60mm でラックの背板の曲げの余裕を 1.5 倍より大きく保つ (strength.py)
    plate_w=60.0,   # 背板の幅 (上下は半円)。U (爪 ±24、外側 58mm) が収まる幅
    gap=12.0,       # 下の部品の背板の上端と、上の部品の下端の隙間 (真ん中で)
    drop=10.0,      # 掛けるときに落とし込む量
    slide=9.5,      # 落とし込んだ後に横へずらす量 (L 字の溝)。溝の幅より長くして、ピンの下を溝の壁でふさぐ
    detent=0.3,     # 横の溝の終わりの手前の小さな出っ張り (カチッと止まる)
    pin_x=10.0,     # ピンの X (±)。L 字の溝で上下を押さえるので、間隔は安定には効かない
    pin_z=16.0,     # ピン中心の、部品下端からの高さ
    neck_d=7.0, head_d=12.0, head_len=3.0,
    clr=0.3,        # はめあいの隙間
    hole_d=13.0,    # キーホールの大きい穴
    tab_w=58.0,     # 連結タブの幅 (L 字の溝が収まる幅)
    tab_drop=23.0,  # タブが背板から前に出る位置 (背板の上端から下へ)。楕円の上で幅が足りる高さ
    link_tab_drop=6.0,  # 繋ぎ (四角い背板) のタブが前に出る位置
    # ラック
    rack_hp=130.0,  # ラックの背板の高さ。繋ぎと分け合って、どちらも 175 mm 以内に収める
    sole_t=50.0,    # スリッパの底の厚さ (冬用で 4-5cm と測った値の厚い方)
    sole_margin=2.0,   # 底と U の間の余裕
    sole_clr=0.5,      # 底の後ろとピンの頭の間の余裕
    hook_t=8.0,     # U 字フックの厚さ (Y)。爪を前後に押されても折れない太さ (strength.py)
    rod_w=10.0,     # U 字フックの棒の幅
    rack_build="X", # ラックを刷る向き: 横に寝かせる (積層が X)。爪と背板の曲げが層に沿う
    prong_x=24.0,   # 爪の中心 X (±)。円板 (軸の外に 1mm 以上) と、甲の側面を挟む隙間で決まる下限
    hook_top=111.0, # 爪の先の高さ (つま先の奥が乗る)
    hook_bottom=31.0,  # U の底 (外側) の高さ。円柱が下の部品のタブに当たらない高さ
    corner_r=16.0,  # U の底の外側の角の丸み (内側は rod_w だけ小さい)
    stem_d=16.0,    # 背板と円板をつなぐ軸の直径
    clamp_gap=10.0, # 真ん中の円板と爪の内側の隙間 (スリッパの甲の内側の側面をここに挟む。冬用の厚いスリッパで約 1cm)
    disc_overlap=4.0,  # 円板を U の底に食い込ませる量 (つなぎ目の幅が広がり、強くなる)
    # スリッパを掛けるのに要る、爪の先から上の空き = つま先から甲の入り口までの長さ + 余裕
    toe_box=150.0,      # つま先から甲の入り口まで (冬用スリッパで測った値)
    insert_clear=160.0, # 2 段目より下: 爪の先から上のラックの U の底まで
    sole_front_of_bar=False,  # True: 足裏を下のバーの前に通す (ラックが深くなる)
    # 上の段のスリッパの下端と、下の段のスリッパの上端の間の余裕。
    # 上の段の足裏は U の後ろで押さえられて前に逃げられないので、上下のスリッパは重ねられない
    slipper_len=275.0,  # スリッパの長さ (26cm 用)
    toe_up=4.0,         # 爪の先から、掛けたスリッパの上端まで
    stack_margin=10.0,
    # 繋ぎ
    short_link_reduction=35.0, # 最上段の繋ぎを短くする量（段間には使わない）
    link_r=10.0,    # 繋ぎの四角い背板の角の丸み
    # タオル掛けの下の段のバー
    bar_gap=65.0,   # 旧当ての先端 (61 mm) + 実物で空いていた約 4 mm
    bar_d=20.0,     # 下のバーの太さ (手前から奥)
    bar_h=15.0,     # 下のバーの高さ (上下)
    bar_clr=2.0,    # 上のバーの天井側と、底を下のバーの前に通す場合の余裕
    # 上の段のバー (測った値)
    upper_gap=25.0, # 上のバーの裏と壁の隙間
    upper_d=19.0,   # 上のバーの太さ
    upper_h=14.0,   # 上のバーの高さ
    upper_rise=61.0,  # 旧設計の 45 mm + 実物での下方向のずれ 16 mm
    upper_depth_clr=1.0,  # 上のバーとフックの前後の余裕 (片側)
    spacer_over=1.0,  # 下のバーの裏の当てを、バーの上下にはみ出させる量
    spacer_clear=0.5, # 下のバーの裏へ差し込むための前後の余裕
    spacer_w=44.0,    # 当ての幅 (X)。フックと当ては 1 段目のスリッパより 20cm 以上上にあるので、スリッパの間に収めなくてよい
    spacer_roof=2.0,  # 当ての溝の上のふた (これがレールの上端に乗る)
    rail_neck=6.0, rail_head=14.0, rail_d=6.0,  # 背板の前の蟻溝のレール: 根元の幅、先の幅、出っ張り (45 度の斜面)
    slot_clr=0.3,     # レールと当ての溝の隙間
    hanger_w=52.0,  # バーに掛けるフックの幅。上のバーには何も掛けないので背板の幅近くまで広くとり、傾きやねじれを抑える
    hanger_r=20.0,  # hanger の背板 (角を丸めた四角) の角の丸み
    lip=14.0,       # 上のバーの前に下ろす返しの長さ。バーの下端より下に出すと、当てを差し込む通り道をふさぐ
)

RACK_TILTED = dict(P, hook_back_tilt=5.0, tilted_hook_offset=2.0)
RACK_TILTED_10 = dict(RACK_TILTED, hook_back_tilt=10.0)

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

def link_plate_height(kind, p):
    height, _ = link_hp(p)
    return height - p["short_link_reduction"] if kind == "link_short" else height


def tab_top(p): return p["gap"] + p["pin_z"] + (p["neck_d"] + p["clr"]*2)/2 + 6  # 背板上端からタブ上端まで

def hanger_geom(p):
    """hanger の各高さ (hanger の下端から): 下のバー、上のバー、当て、フックの天井、上端。
    当てのレール側の下端は、取り付け途中の連結タブより上にする。"""
    tab_zone = tab_top(p) - p["gap"] + p["drop"]           # 下の部品のタブが hanger の前に来る高さ
    s0 = tab_zone + 1                                       # 当てのレール側の下端
    lower_bot = s0 + p["spacer_over"]
    lower_top = lower_bot + p["bar_h"]
    s1 = s0 + p["bar_h"] + 2*p["spacer_over"]                    # 当ての上
    upper_top = lower_top + p["upper_rise"]
    upper_bot = upper_top - p["upper_h"]
    zt = upper_top + p["bar_clr"]                           # フックの内側の天井
    return dict(lower_bot=lower_bot, lower_top=lower_top, upper_bot=upper_bot, upper_top=upper_top,
                s0=s0, s1=s1, zt=zt, top=zt + 5)


def piece(kind, z0=0.0, p=P, tag=""):
    if kind == "spacer":
        return spacer(z0, p, lambda s: f"{tag}{s}")
    t, c = p["t"], []
    hp = {
        "hanger": lambda: hanger_geom(p)["top"],
        "rack": lambda: p["rack_hp"],
        "link": lambda: link_plate_height(kind, p),
        "link_short": lambda: link_plate_height(kind, p),
    }[kind]()
    n = lambda s: f"{tag}{s}"
    body = n(kind.capitalize())
    W = p["plate_w"]
    c.append(dict(command="sketch.create", params=dict(plane="XZ", name=n("PlateSketch"))))
    if kind in ("link", "link_short"):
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
    """上のバーに上から掛けるフックと、下のバーの裏の当て。
    フック: 背板が上のバーの裏を通り、上で前に折れてバーをまたぎ、前に返しを下ろす。バーの裏の隙間は塊で埋める。
    当て: 背板から下のバーの裏まで届く塊。ラックが前に倒れようとする力を、下のバーの裏で受ける。
    幅は広くとる (上のバーには何も掛けない)。hanger は横に寝かせて刷るので、塊の下に斜面は要らない。"""
    t = p["t"]
    h = hanger_geom(p)
    w = p["hanger_w"]
    Z = lambda z: z0 + z
    c = []
    # フック (上のバー)
    yb0 = p["upper_gap"] - p["upper_depth_clr"]
    yf = p["upper_gap"] + p["upper_d"] + p["upper_depth_clr"]
    yl = yf + 5
    zt, ztop = h["zt"], h["top"]
    prof = [[0, Z(h["upper_bot"] - 2)], [yb0, Z(h["upper_bot"] - 2)], [yb0, Z(zt)], [yf, Z(zt)], [yf, Z(zt - p["lip"])],
            [yl, Z(zt - p["lip"])], [yl, Z(ztop)], [0, Z(ztop)]]
    c += [dict(command="sketch.create", params=dict(plane="YZ", name=n("HangerSketch"))),
          dict(command="sketch.line", params=dict(points=prof, closed=True)),
          dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=w, direction="symmetric", operation="join", targets=[body], name=n("Hanger")))]
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, yl, Z(ztop)]], radius=4, name=n("HangerRound"))))
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, yl, Z(zt - p["lip"])]], radius=2, name=n("LipRound"))))
    # 当てをはめる蟻溝のレール (背板の前、当ての高さ)。上端は当ての溝のふたの下
    c += rail(z0 + h["s0"], z0 + h["s1"] - p["spacer_roof"], p, n, body, "Rail")
    return c

def dovetail(p, grow=0.0):
    """レール (と当ての溝) の断面 (X, Y)。根元は背板の前 (Y = t)、先に向かって 45 度で広がり、先は平ら。"""
    t, nk, hd, d = p["t"], p["rail_neck"]/2 + grow, p["rail_head"]/2 + grow, p["rail_d"] + grow
    flare = hd - nk                       # 45 度で広がる分 (Y も同じだけ進む)
    return [[-nk, t - 0.01], [nk, t - 0.01], [hd, t + flare], [hd, t + d], [-hd, t + d], [-hd, t + flare]]

def rail(za, zb, p, n, body, name):
    pts = dovetail(p)
    return [dict(command="sketch.create", params=dict(plane="XY", offset=str(za), name=n(name + "Sketch"))),
            dict(command="sketch.line", params=dict(points=pts, closed=True)),
            dict(command="sketch.finish", params={}),
            dict(command="solid.extrude", params=dict(distance=zb - za, operation="join", targets=[body], name=n(name)))]

def spacer(z0, p, n, *, key_slot=False):
    """下のバーの裏に入る当て。背板のレールに上からはめる。溝は下が開き、上はふさがっている。
    hanger の下端を z0 とした高さで置く (取り付けた位置)。"""
    h = hanger_geom(p)
    body = n("Spacer")
    w, t = p["spacer_w"], p["t"]
    y0, y1 = t + p["clr"], p["bar_gap"] - p["spacer_clear"]
    za, zb = z0 + h["s0"], z0 + h["s1"]
    c = [dict(command="solid.box", params=dict(length=w, width=y1 - y0, height=zb - za, corner=[-w/2, y0, za], operation="new", body_name=body, name=n("SpacerBlock")))]
    slot = dovetail(p, p["slot_clr"])
    c += [dict(command="sketch.create", params=dict(plane="XY", offset=str(za - 1), name=n("SlotSketch"))),
          dict(command="sketch.line", params=dict(points=[[x, y if y > t else t - 1] for x, y in slot], closed=True)),
          dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=(zb - p["spacer_roof"]) - (za - 1), operation="cut", targets=[body], name=n("Slot")))]
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, y1, zb]], radius=3, name=n("SpacerRound"))))
    if key_slot:
        c += spacer_key_slot(z0, p, body)
    return c

def tab(kind, z0, hp, p, n, body):
    t, c = p["t"], []
    # 連結タブ: 背板の上の方から前に出て、上の部品の背板の前に立ち上がる
    ty0, ty1 = t + p["clr"], t + p["clr"] + t
    top = z0 + hp + tab_top(p)
    hj = z0 + hp - (p["link_tab_drop"] if kind in ("link", "link_short") else p["tab_drop"])
    hb = hj - (ty1 - t)
    prof = [[0, hb], [t, hb], [ty1, hj], [ty1, top], [ty0, top], [ty0, z0+hp+1], [t, z0+hp+1], [t, hj+0.01], [0, hj+0.01]]
    c += [dict(command="sketch.create", params=dict(plane="YZ", name=n("TabSketch"))),
          dict(command="sketch.line", params=dict(points=prof, closed=True)),
          dict(command="sketch.finish", params={}),
          dict(command="solid.extrude", params=dict(distance=p["tab_w"], direction="symmetric", operation="join", targets=[body], name=n("Tab")))]
    # L 字のキーホール: 大きい穴にピンを通し、drop だけ下げ、slide だけ横にずらして掛ける。
    # 横にずらした後はピンが溝の壁で上下から押さえられ、片側だけにスリッパを掛けても回らず、抜けない。
    zf = z0 + hp + p["gap"] + p["pin_z"]               # 掛け終わったときのピン中心
    zi = zf - p["drop"]
    sw = p["neck_d"] + 2*p["clr"]
    s = p["slide"]
    for nm, draw in (("Keyhole", lambda x: dict(command="sketch.circle.center", params=dict(center=[x - s, -zi], diameter=p["hole_d"]))),
                     ("KeyDrop", lambda x: dict(command="sketch.slot.center_to_center", params=dict(p0=[x - s, -zi], p1=[x - s, -zf], width=sw))),
                     ("KeySlide", lambda x: dict(command="sketch.slot.center_to_center", params=dict(p0=[x - s, -zf], p1=[x, -zf], width=sw)))):
        c.append(dict(command="sketch.create", params=dict(plane="XZ", name=n(nm+"Sketch"))))
        c += [draw(x) for x in (-p["pin_x"], p["pin_x"])]
        c += [dict(command="sketch.finish", params={}),
              dict(command="solid.extrude", params=dict(through_all=True, direction="symmetric", operation="cut", targets=[body], name=n(nm)))]
    # 横の溝の下の壁に、終わりの手前で小さな出っ張り (ピンが乗り越えて止まる)
    r_b = 1.0
    for i, x in enumerate((-p["pin_x"], p["pin_x"])):
        c.append(dict(command="solid.cylinder", params=dict(diameter=2*r_b, height=t + 0.01, base=[x - sw/2 - 0.3, t + p["clr"] - 0.005, zf - sw/2 - r_b + p["detent"]],
                                                            axis="Y", operation="join", targets=[body], name=n(f"Detent{i}"))))
    c.append(dict(command="solid.fillet", params=dict(edges=[[d*p["tab_w"]/2, (ty0+ty1)/2, top] for d in (-1, 1)], radius=10, name=n("TabRound"))))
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
    if angle := p.get("hook_back_tilt", 0):
        # U の内側の底を軸に傾け、爪の先端を壁に寄せる。
        c.append(dict(command="solid.move", params=dict(
            bodies=[n("HookBody")], axis=[1, 0, 0], angle=f"{angle} deg",
            origin=[0, yb, zb + rw])))
        # 傾けて差し込んだ底が連結タブに当たらないように前へ逃がす。
        c.append(dict(command="solid.move", params=dict(
            bodies=[n("HookBody")], translate=[0, p["tilted_hook_offset"], 0])))
    # 真ん中の円板: U と同じ面に置き、U の底の内側に乗せてつなぐ。爪との隙間にスリッパの甲の内側の側面を挟む
    R = ri - p["clamp_gap"]
    zc = zb + rw - p["disc_overlap"] + R
    c.append(dict(command="solid.cylinder", params=dict(diameter=2*R, height=ht, base=[0, yb, zc], axis="Y", operation="new", body_name=n("DiscBody"), name=n("Disc"))))
    c.append(dict(command="solid.fillet", params=dict(edges=[[0, yb + ht, zc + R]], radius=1.5, name=n("DiscRound"))))
    # 軸: 背板の前から円板の裏の中心まで
    c.append(dict(command="solid.cylinder", params=dict(diameter=p["stem_d"], height=yb - t + 1, base=[0, t - 0.01, zc], axis="Y", operation="join", targets=[body], name=n("Stem"))))
    c.append(dict(command="solid.combine", params=dict(target=body, tools=[n("HookBody"), n("DiscBody")], operation="join", name=n("JoinHook"))))
    return c

TIP_CAP_OVERHANG = 30.0
TIP_CAP_DEPTH = 14.0
TIP_CAP_HEIGHT = 16.0
TIP_CAP_CLEARANCE = 0.15  # 爪の各側のすき間 (mm)


def tip_caps(p=RACK_TILTED_10, *, mounted=False, lift=0.0, upright_arm=False):
    """左右の爪先に上からかぶせるキャップ。左右とも外側にだけ張り出す。"""
    half_w, half_d = p["rod_w"] / 2, p["hook_t"] / 2
    wall = 2.0
    pocket_w = half_w + TIP_CAP_CLEARANCE
    pocket_d = half_d + TIP_CAP_CLEARANCE
    outer_w, outer_d = half_w + wall, half_d + wall
    arm_depth = half_d if upright_arm else outer_d
    arm_height = 10.0 if upright_arm else TIP_CAP_HEIGHT - TIP_CAP_DEPTH + 1
    sleeve_height = TIP_CAP_HEIGHT if upright_arm else TIP_CAP_DEPTH
    cmds = []
    for side, sign in (("Left", -1), ("Right", 1)):
        name = f"TipCap{side}"
        x = sign * p["prong_x"]
        inner = x if upright_arm else x - sign * outer_w
        outer = x + sign * (half_w + TIP_CAP_OVERHANG)
        x_min, x_max = sorted((inner, outer))
        cmds.append(dict(command="solid.box", params=dict(
            length=2 * outer_w, width=2 * outer_d, height=sleeve_height,
            corner=[x - outer_w, -outer_d, 0], operation="new", body_name=name)))
        cmds += [
            dict(command="sketch.create", params=dict(plane="XY", offset=str(TIP_CAP_HEIGHT - arm_height))),
            dict(command="sketch.line", params=dict(
                points=[[x_min, -arm_depth], [x_max, -arm_depth], [x_max, arm_depth], [x_min, arm_depth]], closed=True)),
        ]
        cmds += [dict(command="sketch.fillet", params=dict(a=a, b=b, radius=2.5))
                 for a, b in (("l1", "l2"), ("l2", "l3"), ("l3", "l4"), ("l4", "l1"))]
        cmds += [
            dict(command="sketch.finish", params={}),
            dict(command="solid.extrude", params=dict(
                distance=arm_height, operation="join", targets=[name])),
            dict(command="solid.box", params=dict(
                length=2 * pocket_w, width=2 * pocket_d, height=TIP_CAP_DEPTH + 1,
                corner=[x - pocket_w, -pocket_d, -1], operation="cut", targets=[name])),
        ]
        if mounted:
            hook_y = p["t"] + sole_gap(p)
            seat = p["hook_top"] - TIP_CAP_DEPTH + 0.25 + lift
            cmds.append(dict(command="solid.move", params=dict(
                bodies=[name], translate=[0, hook_y + half_d, seat])))
            if angle := p.get("hook_back_tilt", 0):
                cmds += [
                    dict(command="solid.move", params=dict(
                        bodies=[name], axis=[1, 0, 0], angle=f"{angle} deg",
                        origin=[0, hook_y, p["hook_bottom"] + p["rod_w"]])),
                    dict(command="solid.move", params=dict(
                        bodies=[name], translate=[0, p["tilted_hook_offset"], 0])),
                ]
    return cmds


LIFT_CLIP_WIDTH = 18.0
LIFT_CLIP_PLAY = 1.0     # hanger がバーに乗ったときの、下の爪とバーの間
LIFT_CLIP_TOP_CLEAR = 0.4 # 上の爪と hanger の天面の間


def lift_clip(p=P, *, z0=0.0, flexed=False):
    """バーの下から上げ、上の爪を hanger の天面に掛ける抜け止め。"""
    h = hanger_geom(p)
    bar_front = p["upper_gap"] + p["upper_d"]
    front = bar_front + p["upper_depth_clr"] + 5
    # hanger がバーに乗ると、設計上の天井のすき間だけ下へ下がる。
    toe_top = h["upper_bot"] + p["bar_clr"] - LIFT_CLIP_PLAY
    toe_bottom = toe_top - 4
    toe_y = bar_front - p["upper_d"]/2
    latch = h["top"] + LIFT_CLIP_TOP_CLEAR
    arm_in, arm_out = front + 0.35, front + 1.95
    catch_y = front - 5.5
    pts = [
        [toe_y, toe_top - 0.7], [toe_y + 0.7, toe_top],
        [arm_in - 1, toe_top], [arm_in, toe_top + 1], [arm_in, latch],
        [catch_y, latch], [catch_y, latch + 1.2],
        [arm_in, latch + 3], [arm_out + 2, latch + 3],
        [arm_out + 2, latch + 1.5], [arm_out, latch + 0.5],
        [arm_out, toe_bottom + 1], [arm_out - 1, toe_bottom],
        [toe_y, toe_bottom],
    ]
    if flexed:
        # 取り付け時、上端を手前に引いた状態の近似。下の爪はそのまま。
        pts = [[y + 6.2 * (max(0.0, z - toe_top) / (latch - toe_top))**2, z]
               for y, z in pts]
    return [
        dict(command="sketch.create", params=dict(plane="YZ", name="LiftClipSketch")),
        dict(command="sketch.line", params=dict(points=[[y, z + z0] for y, z in pts], closed=True)),
        dict(command="sketch.finish", params={}),
        dict(command="solid.extrude", params=dict(
            distance=LIFT_CLIP_WIDTH, direction="symmetric", operation="new", body_name="LiftClip")),
    ]


SPACER_KEY_PLAY = 1.0
SPACER_KEY_CLEAR = 0.25


def spacer_key_geom(z0, p):
    """キー上面の高さと、断面の奥・段差・当て前面・バー中央の Y 座標。"""
    h = hanger_geom(p)
    front = p["bar_gap"] - p["spacer_clear"]
    top = z0 + h["lower_bot"] + p["bar_clr"] - SPACER_KEY_PLAY
    return top, front - 9.5, front - 3, front, p["bar_gap"] + p["bar_d"]/2


def spacer_key_slot(z0, p, body):
    top, back, step, front, _ = spacer_key_geom(z0, p)
    w, clr = p["spacer_w"], SPACER_KEY_CLEAR
    # 溝の下に 3 mm の受けを残す。壁側のタブを避けるため当ての前端だけを延ばす。
    foot_bottom = top - 6 - clr - 3
    foot_back = back - 6
    return [
        dict(command="solid.box", params=dict(
            length=w, width=front - foot_back, height=z0 + hanger_geom(p)["s0"] - foot_bottom + 0.1,
            corner=[-w/2, foot_back, foot_bottom], operation="join", targets=[body])),
        dict(command="solid.box", params=dict(
            length=w + 2, width=step - back + 2*clr, height=6 + 2*clr,
            corner=[-w/2 - 1, back - clr, top - 6 - clr], operation="cut", targets=[body])),
        dict(command="solid.box", params=dict(
            length=w + 2, width=front - step + clr + 1, height=3.5 + 2*clr,
            corner=[-w/2 - 1, step - clr, top - 3.5 - clr], operation="cut", targets=[body])),
    ]


def spacer_key(z0=0.0, p=P, *, shift=0.0, flexed=False):
    """右から差し込むキー。先端のばね爪が反対側に出ると横抜けを止める。"""
    top, back, step, front, reach = spacer_key_geom(z0, p)
    edge = p["spacer_w"]/2
    x0, handle = -edge - 4, edge + 0.25
    left = x0 + shift
    name = "SpacerKey"
    cmds = [
        dict(command="solid.box", params=dict(
            length=handle - x0 + 0.1, width=step - back, height=6,
            corner=[left, back, top - 6], operation="new", body_name=name)),
        dict(command="solid.box", params=dict(
            length=handle - x0 + 0.1, width=front - step + 0.1, height=3.5,
            corner=[left, step - 0.1, top - 3.5], operation="join", targets=[name])),
        dict(command="solid.box", params=dict(
            length=24, width=reach - front + 0.1, height=3.5,
            corner=[shift - 12, front - 0.1, top - 3.5], operation="join", targets=[name])),
        dict(command="solid.box", params=dict(
            length=9, width=front - back + 2, height=6,
            corner=[handle + shift, back - 1, top - 6], operation="join", targets=[name])),
    ]
    if not flexed:
        # 先端からは斜面で入り、抜く向きには肩が当ての左側に当たる。
        cmds += [
            dict(command="sketch.create", params=dict(plane="XY", offset=str(top - 5.5))),
            dict(command="sketch.line", params=dict(points=[
                [left + 0.2, back + 0.15], [-edge - 0.4 + shift, back - 1.1],
                [-edge - 0.4 + shift, back + 0.15]], closed=True)),
            dict(command="sketch.finish", params={}),
            dict(command="solid.extrude", params=dict(distance=5, operation="join", targets=[name])),
        ]
    cmds.append(dict(command="solid.box", params=dict(
        length=16, width=1.3, height=8,
        corner=[left - 1, back + 1.65, top - 7], operation="cut", targets=[name])))
    return cmds


def script(cmds): return {"commands": cmds}

def handle_proxy(z_bar_bot, p, tag="H_"):
    """確認用のタオル掛け: 下のバー (下端が z_bar_bot) と上のバー、それぞれの両端の脚。"""
    lt = z_bar_bot + p["bar_h"]
    ub = lt + p["upper_rise"] - p["upper_h"]
    c = []
    for nm, y0, d, z, hh in (("Bar", p["bar_gap"], p["bar_d"], z_bar_bot, p["bar_h"]), ("Upper", p["upper_gap"], p["upper_d"], ub, p["upper_h"])):
        c += [dict(command="solid.box", params=dict(length=170, width=d, height=hh, corner=[-85, y0, z], operation="new", body_name=f"{tag}{nm}")),
              dict(command="solid.box", params=dict(length=12, width=y0, height=hh, corner=[-97, 0, z], operation="new", body_name=f"{tag}{nm}LegL")),
              dict(command="solid.box", params=dict(length=12, width=y0, height=hh, corner=[85, 0, z], operation="new", body_name=f"{tag}{nm}LegR"))]
    return c

def layout(p=P, racks=2, *, short_top=False):
    """下のバーの下端を基準に、各部品の下端の高さを返す: [(kind, tag, z0), ...]。
    hanger → link → rack → link → rack …"""
    lh, _ = link_hp(p)
    top_link = "link_short" if short_top else "link"
    z = -hanger_geom(p)["lower_bot"]
    out = [("hanger", "A_", z), ("spacer", "A_", z)]
    z -= link_plate_height(top_link, p) + p["gap"]
    out.append((top_link, "LA_", z))
    z -= p["rack_hp"] + p["gap"]
    for i in range(racks):
        out.append(("rack", f"R{i}_", z))
        if i < racks - 1:
            z -= lh + p["gap"]
            out.append(("link", f"L{i}_", z))
            z -= p["rack_hp"] + p["gap"]
    return out

def first_prong(p=P, *, short_top=False):
    """下のバーの下端から 1 段目の爪の先まで (下向きを正)。"""
    z0 = [z for k, t, z in layout(p, 1, short_top=short_top) if k == "rack"][0]
    return -(z0 + p["hook_top"])

def stack(p=P, racks=2, *, short_top=False):
    cmds = []
    for kind, tag, z0 in layout(p, racks, short_top=short_top):
        cmds += piece(kind, z0, p, tag)
    return cmds

def spacer_window(p):
    """当てを差し込む高さの範囲 (当ての下端、下のバーの上端から): (レールの上端を越える高さ, 上のバーの下をくぐれる上限)。"""
    h = hanger_geom(p)
    rail_top = h["s1"] - p["spacer_roof"]
    return (max(0.0, rail_top - h["lower_top"]),
            h["upper_bot"] - (h["s1"] - h["s0"]) - h["lower_top"])

def check_params(p):
    half = p["pin_x"] + p["slide"] + p["hole_d"]/2 + 3     # L 字の溝の一番外 + 壁 3mm
    if half > p["tab_w"]/2:
        raise SystemExit(f"the tab ({p['tab_w']} mm) is too narrow for the L-shaped keyholes ({2*half} mm)")
    r = p["plate_w"]/2
    if p["tab_drop"] < r and (r*r - (r - p["tab_drop"])**2) ** 0.5 < p["tab_w"]/2:
        raise SystemExit("the tab is wider than the oval plate where it leaves it (raise tab_drop)")
    sw = p["neck_d"] + 2*p["clr"]
    if 2*p["pin_x"] - p["hole_d"] < 2 or 2*p["pin_x"] - p["slide"] - sw < 2:
        raise SystemExit("the two L-shaped keyholes are too close (raise pin_x)")
    if p["insert_clear"] < p["toe_box"] + p["toe_up"] + 5:
        raise SystemExit("insert_clear must leave room for the toe box above the prong")
    if not p["sole_front_of_bar"] and first_prong(p, short_top=True) < p["insert_clear"]:
        raise SystemExit("the first prong is too close under the lower bar to hang a slipper")
    if p["lip"] > p["upper_h"] + p["bar_clr"]:
        raise SystemExit("the lip reaches below the upper bar and blocks the way the spacer slides in")
    lo, hi = spacer_window(p)
    if lo >= hi:
        raise SystemExit(f"the spacer cannot be slid in between the bars onto its rail: window {lo}..{hi} mm above the lower bar")
    if max(p["hanger_w"], p["spacer_w"]) > p["plate_w"]:
        raise SystemExit("the hook or the spacer is wider than the hanger's back plate")

MAX_PART = 175.0   # A1 mini の造形サイズ 180 mm から余白を引いた、1 部品の高さの上限

BED = 180.0   # A1 mini のベッド (正方形)

def print_pose(kind, p=P):
    """印刷用に、部品を刷る向きにしてベッドの真ん中に置くコマンド。
    hanger と rack は X が上になるように寝かせる (Y 軸まわりに 90 度: X が -Z、Z が X へ行く)。"""
    body = kind.capitalize()
    if kind == "spacer":   # 溝のふたを下にして刷る (X 軸まわりに 180 度)
        h = hanger_geom(p)
        y0, y1 = p["t"] + p["clr"], p["bar_gap"] - p["spacer_clear"]
        return [dict(command="solid.move", params=dict(bodies=[body], axis=[1, 0, 0], angle="180 deg", origin=[0, 0, 0],
                                                         translate=[BED/2, BED/2 + (y0 + y1)/2, h["s1"]]))]
    depth = {"hanger": max(p["upper_gap"] + p["upper_d"] + p["upper_depth_clr"] + 5, p["bar_gap"] - p["bar_clr"]),
             "rack": p["t"] + sole_gap(p) + p["hook_t"], "link": pin_front(p), "link_short": pin_front(p)}[kind]
    height = {"hanger": hanger_geom(p)["top"], "rack": p["rack_hp"] + tab_top(p), "link": link_plate_height("link", p) + tab_top(p), "link_short": link_plate_height("link_short", p) + tab_top(p)}[kind]
    lay_down = kind == "hanger" or (kind == "rack" and p["rack_build"] == "X")
    if lay_down:   # 回した後: X は 0..height、Y は 0..depth、Z は -W/2..W/2
        return [dict(command="solid.move", params=dict(bodies=[body], axis=[0, 1, 0], angle="90 deg", origin=[0, 0, 0],
                                                         translate=[(BED - height)/2, (BED - depth)/2, p["plate_w"]/2]))]
    return [dict(command="solid.move", params=dict(bodies=[body], translate=[BED/2, (BED - depth)/2, 0]))]

if __name__ == "__main__":
    out = sys.argv[1]
    for k in ("hanger", "spacer", "rack", "link", "link_short"):
        json.dump(script(print_pose(k)), open(f"{out}/{k}_print.json", "w"), indent=1)
    check_params(P)
    heights = {"hanger": hanger_geom(P)["top"], "rack": P["rack_hp"] + tab_top(P), "link": link_plate_height("link", P) + tab_top(P), "link_short": link_plate_height("link_short", P) + tab_top(P)}
    too_tall = {k: v for k, v in heights.items() if v > MAX_PART}
    if too_tall:
        raise SystemExit(f"parts taller than {MAX_PART} mm: {too_tall}")
    for k in ("hanger", "spacer", "rack", "link", "link_short"):
        json.dump(script(piece(k)), open(f"{out}/{k}.json", "w"), indent=1)
    json.dump(script(stack() + handle_proxy(0, P)), open(f"{out}/assembly.json", "w"), indent=1)
    json.dump(script(stack(short_top=True) + handle_proxy(0, P)), open(f"{out}/assembly_short.json", "w"), indent=1)
    for suffix, params in (("tilted", RACK_TILTED), ("tilted_10", RACK_TILTED_10)):
        json.dump(script(piece("rack", p=params)), open(f"{out}/rack_{suffix}.json", "w"), indent=1)
        json.dump(script(print_pose("rack", params)), open(f"{out}/rack_{suffix}_print.json", "w"), indent=1)
        json.dump(script(stack(params) + handle_proxy(0, P)), open(f"{out}/assembly_{suffix}.json", "w"), indent=1)
    caps_print = [dict(command="solid.move", params=dict(
        bodies=["TipCapLeft", "TipCapRight"], axis=[1, 0, 0], angle="180 deg",
        translate=[BED/2, BED/2, TIP_CAP_HEIGHT]))]
    for name, commands in (
        ("tip_caps_30", tip_caps()),
        ("tip_caps_30_print", caps_print),
        ("tip_caps_30_upright", tip_caps(upright_arm=True)),
        ("tip_caps_30_upright_print", caps_print),
        ("rack_tilted_10_caps_upright", piece("rack", p=RACK_TILTED_10) + tip_caps(mounted=True, upright_arm=True)),
        ("rack_tilted_10_caps", piece("rack", p=RACK_TILTED_10) + tip_caps(mounted=True)),
    ):
        json.dump(script(commands), open(f"{out}/{name}.json", "w"), indent=1)
    clip_hanger_z = -hanger_geom(P)["lower_bot"] - P["bar_clr"]
    clip_print = [dict(command="solid.move", params=dict(
        bodies=["LiftClip"], axis=[0, 1, 0], angle="90 deg",
        translate=[BED/2 - hanger_geom(P)["upper_bot"], BED/2 - P["upper_gap"] - P["upper_d"], LIFT_CLIP_WIDTH/2]))]
    for name, commands in (
        ("lift_clip", lift_clip()),
        ("lift_clip_print", clip_print),
        ("hanger_with_lift_clip", piece("hanger", clip_hanger_z) + lift_clip(z0=clip_hanger_z) + handle_proxy(0, P)),
    ):
        json.dump(script(commands), open(f"{out}/{name}.json", "w"), indent=1)
    key_top, key_back, _, _, key_reach = spacer_key_geom(0, P)
    key_print = [dict(command="solid.move", params=dict(
        bodies=["SpacerKey"], axis=[1, 0, 0], angle="180 deg",
        translate=[BED/2, BED/2 + (key_back + key_reach)/2, key_top]))]
    lock = spacer(0, P, str, key_slot=True)
    lock_print = print_pose("spacer")
    key = spacer_key()
    kit_print = lock + key + lock_print + key_print + [
        dict(command="solid.move", params=dict(bodies=["Spacer"], translate=[-40, 0, 0])),
        dict(command="solid.move", params=dict(bodies=["SpacerKey"], translate=[40, 0, 0])),
    ]
    for name, commands in (
        ("spacer_lock", lock),
        ("spacer_lock_print", lock_print),
        ("spacer_key", key),
        ("spacer_lock_kit_print", kit_print),
        ("spacer_key_print", key_print),
        ("hanger_with_spacer_lock", piece("hanger", clip_hanger_z)
         + spacer(clip_hanger_z, P, str, key_slot=True) + spacer_key(clip_hanger_z) + handle_proxy(0, P)
         + [dict(command="appearance.assign", params=dict(bodies=["SpacerKey"], color="#dc783d"))]),
    ):
        json.dump(script(commands), open(f"{out}/{name}.json", "w"), indent=1)
    lh, pitch = link_hp(P)
    ztop = hanger_geom(P)["top"]
    first = -first_prong(P)
    print(f"pitch {pitch}  heights: hanger {ztop:.1f} rack {P['rack_hp'] + tab_top(P):.1f} link {lh + tab_top(P):.1f}")
    print(f"from the lower bar bottom: 1st prong {first:.0f}, 2nd prong {first - pitch:.0f} mm; spacer window {spacer_window(P)} mm above the lower bar")
