// 繋ぎ (link): 角を丸めた四角の背板、上に連結タブ (L 字のキーホール)、下に 2 本のピン。../gen.py の piece("link") と同じ形。
import { defineParams, type ParamValues } from "solidcraft";
import { Pins, Tab } from "./common.tsx";
import { pick } from "./params.ts";

export const params = defineParams(
  pick(["t", "clr", "plate_w", "link_h", "link_r", "link_tab_drop", "tab_w", "gap", "drop", "slide", "detent",
        "pin_x", "pin_z", "neck_d", "head_d", "head_len", "hole_d"]),
);

export default function Link(p: ParamValues<typeof params>) {
  const { t, plate_w: W, link_h: hp } = p;
  return (
    <part name="Link">
      <Pins p={p}>
        <Tab p={p} hp={hp} tabDrop={p.link_tab_drop}>
          {/* 背板: XZ の面 (法線 -Y) を Y=t に置いて t だけ押し出す → Y 0..t */}
          <extrude plane="XZ" y={t} h={t}>
            <roundedRect x={-W / 2} w={W} h={hp} center={false} r={p.link_r} />
          </extrude>
        </Tab>
      </Pins>
    </part>
  );
}
