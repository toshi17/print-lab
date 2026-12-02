"""スライスした G-code で、サポートが回る部分の隙間に入っていないか確かめる (build.sh がスライスの後に呼ぶ)。
足の下面の高さより上で、軸から clear_r より内にサポートがあれば止まる。"""
import math, os, re, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import P, leg_z, BED

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    g = zipfile.ZipFile("print/sliced/octopus-hook.gcode.3mf").read("Metadata/plate_1.gcode").decode().splitlines()
    z, typ, bad, n = 0.0, None, [], 0
    zmax = leg_z(P) - P["leg_d"]/2 + 0.05
    for line in g:
        if line.startswith("; Z_HEIGHT:"):
            z = float(line.split(":")[1])
        elif line.startswith("; FEATURE:"):
            typ = line.split(":", 1)[1].strip()
        elif line.startswith("G1") and typ and "upport" in typ and " E" in line:
            m = re.search(r"X([-\d.]+) Y([-\d.]+)", line)
            if m:
                n += 1
                r = math.hypot(float(m[1]) - BED/2, float(m[2]) - BED/2)
                if r < P["clear_r"] and z > zmax:
                    bad.append((round(r, 1), z))
    print(f"サポートの押し出し {n} 回、回る部分のそば (軸から {P['clear_r']:.0f} mm 以内、高さ {zmax:.1f} mm より上) に {len(bad)} 回")
    if bad:
        raise SystemExit(f"サポートが回る部分の隙間に入っている: {bad[:5]}")

if __name__ == "__main__":
    main()
