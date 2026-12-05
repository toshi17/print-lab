// 当て (spacer): hanger の背板のレールに上からはめて、下のバーの裏に入る塊。溝は下が開き、上はふさがっている。
// ../gen.py の piece("spacer") と同じ形で、hanger の下端を Z=0 とした取り付けた位置に置く。
import { defineParams, edges, type ParamValues } from "solidcraft";
import { DOVETAIL_KEYS, dovetail, HANGER_GEOM_KEYS, hangerGeom } from "./common.tsx";
import { pick } from "./params.ts";

export const params = defineParams(
  pick([...HANGER_GEOM_KEYS, ...DOVETAIL_KEYS, "spacer_w", "spacer_roof", "slot_clr", "bar_gap"]),
);

export default function Spacer(p: ParamValues<typeof params>) {
  const h = hangerGeom(p);
  const w = p.spacer_w;
  const y0 = p.t + p.clr; // 背板の前から
  const y1 = p.bar_gap - p.bar_clr; // 下のバーの裏の手前まで
  const za = h.s0;
  const zb = h.s1;
  // 溝: レールの断面を slot_clr だけ太らせ、背板側 (Y <= t) は塊の外まで伸ばす
  const slot = dovetail(p, p.slot_clr).map(([x, y]): [number, number] => [x, y > p.t ? y : p.t - 1]);
  return (
    <part name="Spacer">
      {/* 上の手前の角を丸める */}
      <fillet r={3} edges={edges.parallel("x").and(edges.max("y")).and(edges.top())}>
        <difference>
          <box at={[-w / 2, y0, za]} w={w} d={y1 - y0} h={zb - za} />
          {/* XY の面 (法線 +Z) を溝の下 (za - 1) に置き、ふたの下まで押し出して切る */}
          <extrude plane="XY" z={za - 1} h={zb - p.spacer_roof - (za - 1)}>
            <polygon points={slot} />
          </extrude>
        </difference>
      </fillet>
    </part>
  );
}
