// 部品どうしで同じ形: ピン、連結タブと L 字のキーホール、蟻溝の断面。gen.py の pins、tab、dovetail と同じ。
// 座標: X = 幅, Y = 壁から手前, Z = 上。壁の面は Y=0、部品の下端は Z=0。単位 mm。
import { edges, type Element } from "solidcraft";
import type { Name } from "./params.ts";

/** 子の要素 (パッケージの Child と同じ。パッケージは Child を外に出していない)。 */
export type Child = Element | Child[] | null | undefined | false | true | string | number;

/** パラメータの値 (部品の関数が受け取るもの)。 */
export type V<K extends Name> = { [N in K]: number };

const BIG = 1000;

/** 連結タブの上端の、背板の上端からの高さ (gen.py の tab_top)。 */
export function tabTop(p: V<"gap" | "pin_z" | "neck_d" | "clr">): number {
  return p.gap + p.pin_z + (p.neck_d + 2 * p.clr) / 2 + 6;
}

/** ピンの頭の前の面の Y (gen.py の pin_front)。 */
export function pinFront(p: V<"t" | "clr" | "head_len">): number {
  return p.t + (p.t + 2 * p.clr) + p.head_len;
}

export const PIN_KEYS = ["t", "clr", "pin_x", "pin_z", "neck_d", "head_d", "head_len"] as const;

/**
 * 背板の前の 2 本のピン (首と頭) を children に足し、頭の前の縁を丸める。
 * Y 向きの円柱は無いので、Z 向きの円柱を X 軸まわりに -90 度倒す (Z → +Y)。
 */
export function Pins({ p, children }: { p: V<(typeof PIN_KEYS)[number]>; children?: Child }) {
  const neckLen = p.t + 2 * p.clr;
  const yf = pinFront(p);
  const r = p.head_d / 2;
  // 頭の前の円 2 つ。circles() と radius() は完全な円を拾わないので (README)、箱で囲んで選ぶ
  const heads = edges.within([-BIG, yf - 0.01, p.pin_z - r - 0.01], [BIG, yf + 0.01, p.pin_z + r + 0.01]);
  return (
    <fillet r={1} edges={heads}>
      {children}
      {[-p.pin_x, p.pin_x].map((x) => (
        <translate by={[0, p.t, p.pin_z]}>
          <rotate x={-90}>
            <cylinder x={x} d={p.neck_d} h={neckLen} />
            <cylinder x={x} z={neckLen} d={p.head_d} h={p.head_len} />
          </rotate>
        </translate>
      ))}
    </fillet>
  );
}

export const TAB_KEYS = ["t", "clr", "gap", "drop", "slide", "detent", "pin_x", "pin_z", "neck_d", "hole_d", "tab_w"] as const;

/**
 * 背板 (children) に連結タブを足し、L 字のキーホールを切り、出っ張りを足して、タブの上の角を丸める。
 * hp: 背板の高さ、drop: タブが背板から前に出る位置 (背板の上端から下へ)。
 */
export function Tab({ p, hp, tabDrop, children }: { p: V<(typeof TAB_KEYS)[number]>; hp: number; tabDrop: number; children?: Child }) {
  const { t, clr } = p;
  // タブ: 背板の上の方から前に出て、上の部品の背板の前に立ち上がる (YZ 断面)
  const ty0 = t + clr;
  const ty1 = t + clr + t;
  const top = hp + tabTop(p);
  const hj = hp - tabDrop;
  const hb = hj - (ty1 - t);
  const tab: [number, number][] = [
    [0, hb], [t, hb], [ty1, hj], [ty1, top], [ty0, top], [ty0, hp + 1], [t, hp + 1], [t, hj + 0.01], [0, hj + 0.01],
  ];
  // L 字のキーホール: 大きい穴 (x - slide, zi) にピンを通し、drop だけ下げ (zf)、slide だけ横にずらして掛ける
  const zf = hp + p.gap + p.pin_z;
  const zi = zf - p.drop;
  const sw = p.neck_d + 2 * clr;
  const s = p.slide;
  const rb = 1; // 出っ張りの円柱の半径
  const xs = [-p.pin_x, p.pin_x];
  // through_all の代わりに、Y=20 から 30 押し出して部品全体を貫く
  const Cut = ({ children }: { children?: Child }) => (
    <extrude plane="XZ" y={20} h={30}>
      {children}
    </extrude>
  );
  return (
    <fillet r={10} edges={edges.parallel("y").and(edges.top())}>
      <union>
        <difference>
          <union>
            {children}
            {/* YZ の面 (法線 +X) を X=-tab_w/2 に置いて tab_w だけ押し出す (gen.py の symmetric) */}
            <extrude plane="YZ" x={-p.tab_w / 2} h={p.tab_w}>
              <polygon points={tab} />
            </extrude>
          </union>
          <Cut>{xs.map((x) => <circle x={x - s} y={zi} d={p.hole_d} />)}</Cut>
          {/* L 字の溝 = 縦の長方形 + 横の長方形 + 曲がり角と端の丸。
              slot は使えない: 縦には向けられず (2D の形を回せない)、sketch.slot.center_to_center は位置に式を受けない */}
          <Cut>{xs.map((x) => <rect x={x - s} y={(zi + zf) / 2} w={sw} h={zf - zi} />)}</Cut>
          <Cut>{xs.map((x) => <rect x={x - s / 2} y={zf} w={s} h={sw} />)}</Cut>
          <Cut>{xs.map((x) => <circle x={x - s} y={zf} d={sw} />)}</Cut>
          <Cut>{xs.map((x) => <circle x={x} y={zf} d={sw} />)}</Cut>
        </difference>
        {/* 横の溝の下の壁に、終わりの手前で小さな出っ張り (ピンが乗り越えて止まる)。Y 向きの円柱 */}
        {xs.map((x) => (
          <translate by={[0, ty0 - 0.005, zf - sw / 2 - rb + p.detent]}>
            <rotate x={-90}>
              <cylinder x={x - sw / 2 - 0.3} r={rb} h={t + 0.01} />
            </rotate>
          </translate>
        ))}
      </union>
    </fillet>
  );
}

export const DOVETAIL_KEYS = ["t", "rail_neck", "rail_head", "rail_d"] as const;

/** レール (と当ての溝) の断面 (X, Y)。根元は背板の前 (Y = t)、先に向かって 45 度で広がり、先は平ら。 */
export function dovetail(p: V<(typeof DOVETAIL_KEYS)[number]>, grow = 0): [number, number][] {
  const nk = p.rail_neck / 2 + grow;
  const hd = p.rail_head / 2 + grow;
  const d = p.rail_d + grow;
  const flare = hd - nk; // 45 度で広がる分 (Y も同じだけ進む)
  const t = p.t;
  return [[-nk, t - 0.01], [nk, t - 0.01], [hd, t + flare], [hd, t + d], [-hd, t + d], [-hd, t + flare]];
}

export const HANGER_GEOM_KEYS = ["gap", "pin_z", "neck_d", "clr", "drop", "spacer_over", "bar_h", "upper_rise", "upper_h", "bar_clr"] as const;

/**
 * hanger の各高さ (hanger の下端から): 下のバー、上のバー、当て、フックの天井、上端 (gen.py の hanger_geom)。
 * 当ての下は、下に掛ける部品のタブ (掛ける途中は drop だけ高い) より上にする。
 */
export function hangerGeom(p: V<(typeof HANGER_GEOM_KEYS)[number]>) {
  const tabZone = tabTop(p) - p.gap + p.drop; // 下の部品のタブが hanger の前に来る高さ
  const s0 = tabZone + 1; // 当ての下
  const lowerBot = s0 + p.spacer_over;
  const lowerTop = lowerBot + p.bar_h;
  const s1 = lowerTop + p.spacer_over; // 当ての上
  const upperTop = lowerTop + p.upper_rise;
  const upperBot = upperTop - p.upper_h;
  const zt = upperTop + p.bar_clr; // フックの内側の天井
  return { lowerBot, lowerTop, upperBot, upperTop, s0, s1, zt, top: zt + 5 };
}
