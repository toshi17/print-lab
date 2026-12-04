// slipper-rack の繋ぎ (link) を TSX で書いたもの。../gen.py の piece("link") と同じ形を作る (compare.py で確かめる)。
// 座標: X = 幅, Y = 壁から手前, Z = 上。壁の面は Y=0。単位 mm。
import { defineParams, edges, type ParamValues } from "solidcraft";

const mm = (d: number, comment: string) => ({ type: "number", default: d, unit: "mm", comment }) as const;

export const params = defineParams({
  t: mm(4.5, "背板の厚さ"),
  plate_w: mm(60, "背板の幅"),
  link_h: mm(131, "繋ぎの背板の高さ (gen.py の link_hp: ラックの間隔から決まる)"),
  link_r: mm(10, "繋ぎの四角い背板の角の丸み"),
  gap: mm(12, "下の部品の背板の上端と、上の部品の下端の隙間"),
  drop: mm(10, "掛けるときに落とし込む量"),
  slide: mm(9.5, "落とし込んだ後に横へずらす量 (L 字の溝)"),
  detent: mm(0.3, "横の溝の終わりの手前の小さな出っ張り"),
  pin_x: mm(10, "ピンの X (±)"),
  pin_z: mm(16, "ピン中心の、部品下端からの高さ"),
  neck_d: mm(7, "ピンの首の太さ"),
  head_d: mm(12, "ピンの頭の太さ"),
  head_len: mm(3, "ピンの頭の長さ"),
  clr: mm(0.3, "はめあいの隙間"),
  hole_d: mm(13, "キーホールの大きい穴"),
  tab_w: mm(58, "連結タブの幅 (L 字の溝が収まる幅)"),
  link_tab_drop: mm(6, "タブが前に出る位置 (背板の上端から下へ)"),
});

export default function Link(p: ParamValues<typeof params>) {
  const { t, plate_w: W, link_h: hp, clr } = p;
  // 連結タブ: 背板の上の方から前に出て、上の部品の背板の前に立ち上がる (YZ 断面)
  const ty0 = t + clr;
  const ty1 = t + clr + t;
  const top = hp + p.gap + p.pin_z + (p.neck_d + 2 * clr) / 2 + 6;
  const hj = hp - p.link_tab_drop;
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
  const neckLen = t + 2 * clr;
  const xs = [-p.pin_x, p.pin_x];

  return (
    <part name="Link">
      {/* 本当は edges.circles("y").and(edges.radius(p.head_d / 2)) で選びたいが、model.edges の円周の長さが
          2πr より少し短く報告されるので、circles() と radius() は完全な円を拾わない。手前の面にはピンの頭の円しかない */}
      <fillet r={1} edges={edges.max("y")}>
        <fillet r={10} edges={edges.parallel("y").and(edges.top())}>
          <union>
            <difference>
              <union>
                {/* 背板: XZ の面 (法線 -Y) を Y=t に置いて t だけ押し出す → Y 0..t */}
                <extrude plane="XZ" y={t} h={t}>
                  <roundedRect x={-W / 2} w={W} h={hp} center={false} r={p.link_r} />
                </extrude>
                {/* タブ: YZ の面 (法線 +X) を X=-tab_w/2 に置いて tab_w だけ押し出す (gen.py の symmetric) */}
                <extrude plane="YZ" x={-p.tab_w / 2} h={p.tab_w}>
                  <polygon points={tab} />
                </extrude>
              </union>
              {/* through_all の代わりに、Y=20 から 30 押し出して部品全体を貫く */}
              <extrude plane="XZ" y={20} h={30}>
                {xs.map((x) => <circle x={x - s} y={zi} d={p.hole_d} />)}
              </extrude>
              {/* L 字の溝 = 縦の長方形 + 横の長方形 + 曲がり角と端の丸。
                  slot は使えない: 縦には向けられず (2D の形を回せない)、sketch.slot.center_to_center は位置に式を受けない */}
              <extrude plane="XZ" y={20} h={30}>
                {xs.map((x) => <rect x={x - s} y={(zi + zf) / 2} w={sw} h={zf - zi} />)}
              </extrude>
              <extrude plane="XZ" y={20} h={30}>
                {xs.map((x) => <rect x={x - s / 2} y={zf} w={s} h={sw} />)}
              </extrude>
              <extrude plane="XZ" y={20} h={30}>
                {xs.map((x) => <circle x={x - s} y={zf} d={sw} />)}
              </extrude>
              <extrude plane="XZ" y={20} h={30}>
                {xs.map((x) => <circle x={x} y={zf} d={sw} />)}
              </extrude>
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
        {/* ピン: Z 向きの円柱を X 軸まわりに -90 度回すと +Y 向きになる。首と頭で 1 本 */}
        {xs.map((x) => (
          <translate by={[0, t, p.pin_z]}>
            <rotate x={-90}>
              <cylinder x={x} d={p.neck_d} h={neckLen} />
              <cylinder x={x} z={neckLen} d={p.head_d} h={p.head_len} />
            </rotate>
          </translate>
        ))}
      </fillet>
    </part>
  );
}
