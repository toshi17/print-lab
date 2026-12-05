// バー用フック (hanger): 上のバーに上から掛けるフックと、下のバーの裏の当てをはめるレール、下に 2 本のピン。
// ../gen.py の piece("hanger") と同じ形。
// フック: 背板が上のバーの裏を通り、上で前に折れてバーをまたぎ、前に返しを下ろす。バーの裏の隙間は塊で埋める。
import { defineParams, edges, type ParamValues } from "solidcraft";
import { DOVETAIL_KEYS, dovetail, HANGER_GEOM_KEYS, hangerGeom, PIN_KEYS, Pins } from "./common.tsx";
import { pick } from "./params.ts";

export const params = defineParams(
  pick([...HANGER_GEOM_KEYS, ...DOVETAIL_KEYS, ...PIN_KEYS, "plate_w", "hanger_r", "hanger_w", "upper_gap", "upper_d", "lip",
        "spacer_roof"]),
);

const BIG = 1000;

export default function Hanger(p: ParamValues<typeof params>) {
  const h = hangerGeom(p);
  const W = p.plate_w;
  // フックの断面 (YZ): 上のバーの裏から、天井 (zt) を通って前の返しまで
  const yb0 = p.upper_gap - p.bar_clr;
  const yf = p.upper_gap + p.upper_d + p.bar_clr;
  const yl = yf + 5;
  const zlip = h.zt - p.lip;
  const hook: [number, number][] = [
    [0, h.upperBot - 2], [yb0, h.upperBot - 2], [yb0, h.zt], [yf, h.zt], [yf, zlip], [yl, zlip], [yl, h.top], [0, h.top],
  ];
  // 返しの前の下の縁 (Y = yl, Z = zlip の X 向きの辺)
  const lipEdge = edges.within([-BIG, yl - 0.01, zlip - 0.01], [BIG, yl + 0.01, zlip + 0.01]);
  return (
    <part name="Hanger">
      <Pins p={p}>
        <union>
          <fillet r={2} edges={lipEdge}>
            {/* フックの上の前の角 */}
            <fillet r={4} edges={edges.parallel("x").and(edges.max("y")).and(edges.top())}>
              <union>
                {/* 背板: 角を大きく丸めた四角。XZ の面 (法線 -Y) を Y=t に置いて t だけ押し出す */}
                <extrude plane="XZ" y={p.t} h={p.t}>
                  <roundedRect x={-W / 2} w={W} h={h.top} center={false} r={p.hanger_r} />
                </extrude>
                {/* フック: YZ の面 (法線 +X) を X=-hanger_w/2 に置いて hanger_w だけ押し出す (gen.py の symmetric) */}
                <extrude plane="YZ" x={-p.hanger_w / 2} h={p.hanger_w}>
                  <polygon points={hook} />
                </extrude>
              </union>
            </fillet>
          </fillet>
          {/* 当てをはめる蟻溝のレール (背板の前、当ての高さ)。上端は当ての溝のふたの下。XY の面 (法線 +Z) */}
          <extrude plane="XY" z={h.s0} h={h.s1 - p.spacer_roof - h.s0}>
            <polygon points={dovetail(p)} />
          </extrude>
        </union>
      </Pins>
    </part>
  );
}
