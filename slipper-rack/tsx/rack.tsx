// ラック (rack): 楕円 (上下が半円) の背板の前に、底が平らな U 字フックと、その底の内側に乗せた円板を置き、
// 円板の中心を軸で背板とつなぐ。上に連結タブ (L 字のキーホール)、下に 2 本のピン。../gen.py の piece("rack") と同じ形。
import { defineParams, edges, type ParamValues } from "solidcraft";
import { PIN_KEYS, Pins, pinFront, TAB_KEYS, Tab } from "./common.tsx";
import { pick } from "./params.ts";

export const params = defineParams(
  pick([...TAB_KEYS, ...PIN_KEYS, "plate_w", "rack_hp", "tab_drop", "sole_t", "sole_margin", "sole_clr", "hook_t", "rod_w",
        "prong_x", "hook_top", "hook_bottom", "corner_r", "stem_d", "clamp_gap", "disc_overlap"]),
);

const BIG = 1000;

/** Y 向きの円柱: 底の中心 (x, y, z) から +Y へ h。Z 向きの円柱を X 軸まわりに -90 度倒す。 */
function CylinderY({ at, d, h }: { at: [number, number, number]; d: number; h: number }) {
  return (
    <translate by={[0, at[1], at[2]]}>
      <rotate x={-90}>
        <cylinder x={at[0]} d={d} h={h} />
      </rotate>
    </translate>
  );
}

/** X, Z が (x, z) の、Y 向きの辺 (押し出した角)。 */
const cornerAt = (x: number, z: number) => edges.parallel("y").and(edges.within([x - 0.01, -BIG, z - 0.01], [x + 0.01, BIG, z + 0.01]));

export default function Rack(p: ParamValues<typeof params>) {
  const { t, plate_w: W, rack_hp: hp } = p;
  // U 字フックの位置: 足裏はピンの頭のすぐ前を通り、U はその前に底の厚さと余裕をとる (gen.py の sole_gap)
  const soleGap = pinFront(p) + p.sole_clr + p.sole_t + p.sole_margin - t;
  const yb = t + soleGap;
  const ht = p.hook_t;
  const rw = p.rod_w;
  const px = p.prong_x;
  const top = p.hook_top;
  const zb = p.hook_bottom;
  const ro = px + rw / 2;
  const ri = px - rw / 2;
  // U 字フックの輪郭 (XZ): 2 本の爪と平らな底
  const u: [number, number][] = [[ro, top], [ro, zb], [-ro, zb], [-ro, top], [-ri, top], [-ri, zb + rw], [ri, zb + rw], [ri, top]];
  const rt = rw / 2 - 0.05; // 爪の先の丸め (ほぼ半円)
  const co = p.corner_r; // 底の外側の角の丸め (内側は rod_w だけ小さい)
  // 真ん中の円板: U の底の内側に乗せてつなぐ。爪との隙間にスリッパの甲の内側の側面を挟む
  const R = ri - p.clamp_gap;
  const zc = zb + rw - p.disc_overlap + R;
  return (
    <part name="Rack">
      <union>
        <Pins p={p}>
          <Tab p={p} hp={hp} tabDrop={p.tab_drop}>
            {/* 背板: 上下が半円の楕円 (gen.py の sketch.slot.overall)。縦の slot は書けないので、長方形と上下の円を
                つなぐ。角の丸めを幅の半分にした roundedRect は、長さ 0 の直線ができて、幅を変えると形が崩れる */}
            <union>
              <extrude plane="XZ" y={t} h={t}>
                <rect x={-W / 2} y={W / 2} w={W} h={hp - W} center={false} />
              </extrude>
              <extrude plane="XZ" y={t} h={t}>
                <circle y={W / 2} d={W} />
              </extrude>
              <extrude plane="XZ" y={t} h={t}>
                <circle y={hp - W / 2} d={W} />
              </extrude>
            </union>
          </Tab>
        </Pins>
        {/* 軸: 背板の前から円板の裏の中心まで */}
        <CylinderY at={[0, t - 0.01, zc]} d={p.stem_d} h={yb - t + 1} />
        {/* U 字フック。多角形の角ごとの丸めは書けないので、押し出してから Y 向きの角を 3D で丸める (同じ形になる)。
            gen.py は前の縁を 1 か所選び、接線でつながる輪郭全体を丸める。ここでは前の面の辺をすべて選ぶ */}
        <fillet r={2} edges={edges.max("y")}>
          <fillet r={rt} edges={cornerAt(ro, top).or(cornerAt(-ro, top)).or(cornerAt(ri, top)).or(cornerAt(-ri, top))}>
            <fillet r={co - rw} edges={cornerAt(ri, zb + rw).or(cornerAt(-ri, zb + rw))}>
              <fillet r={co} edges={cornerAt(ro, zb).or(cornerAt(-ro, zb))}>
                {/* XZ の面 (法線 -Y) を Y = yb + hook_t に置いて hook_t だけ押し出す → Y yb..yb+hook_t */}
                <extrude plane="XZ" y={yb + ht} h={ht}>
                  <polygon points={u} />
                </extrude>
              </fillet>
            </fillet>
          </fillet>
        </fillet>
        <fillet r={1.5} edges={edges.max("y")}>
          <CylinderY at={[0, yb, zc]} d={2 * R} h={ht} />
        </fillet>
      </union>
    </part>
  );
}
