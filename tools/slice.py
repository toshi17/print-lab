"""Bambu Studio の CLI で、モデルの print/ の 3MF を A1 mini 用にスライスする。

使い方: python3 tools/slice.py <モデルのフォルダ>   (例: python3 tools/slice.py slipper-rack)
- <モデル>/print/slice.json に部品ごとの設定を書く: {"rack": {"support": true}, "hanger": {}}
  部品の設定には filament (プリセットの名前) と process (プロセスの値の上書き、例 {"wall_loops": "3"}) も書ける。
  "_default" に書いた設定は全部の部品に効く: {"_default": {"filament": "Generic PETG @BBL A1M"}, "plate": {}}
- 結果: <モデル>/print/sliced/<部品>.gcode.3mf (Bambu Studio でそのまま開いてプリンタに送れる) と
  <モデル>/print/slice_result.json (印刷時間とフィラメントの重さ)
- bambu-studio は PATH から探す。リソース (プリセット) は BAMBU_RESOURCES か、bambu-studio の隣の resources。
プリセット: Bambu Lab A1 mini 0.4 nozzle / 0.20mm Standard @BBL A1M / Bambu PLA Basic @BBL A1M (filament で変えられる)。
サポートを付ける部品はツリー (自動)。部品は 3MF の向きのまま置く (--orient 0)。"""
import glob, json, os, shutil, subprocess, sys, tempfile

MACHINE = "Bambu Lab A1 mini 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL A1M"
FILAMENT = "Bambu PLA Basic @BBL A1M"

def resources():
    if os.environ.get("BAMBU_RESOURCES"):
        return os.environ["BAMBU_RESOURCES"]
    exe = os.path.realpath(shutil.which("bambu-studio") or "")
    for cand in ("/opt/bambu-studio/resources", "/tmp/claude-0/bambu-dl/squashfs-root/resources",
                 os.path.join(os.path.dirname(exe), "..", "resources")):
        if os.path.isdir(os.path.join(cand, "profiles", "BBL")):
            return cand
    raise SystemExit("Bambu Studio の resources が見つからない (BAMBU_RESOURCES で指定する)")

def preset(kind, name, extra=None):
    """inherits をたどって 1 つの JSON にまとめたプリセット。"""
    idx = {}
    for f in glob.glob(os.path.join(resources(), "profiles", "BBL", kind, "**", "*.json"), recursive=True):
        try:
            d = json.load(open(f))
        except (OSError, ValueError):
            continue
        if "name" in d:
            idx[d["name"]] = d
    def flat(n):
        d = idx[n]
        base = flat(d["inherits"]) if d.get("inherits") else {}
        base.update({k: v for k, v in d.items() if k != "inherits"})
        return base
    d = flat(name)
    d.update(extra or {})
    d.setdefault("from", "system")
    return d

def slice_part(model_dir, part, cfg, tmp):
    paths = {}
    process_extra = {"enable_support": "1", "support_type": "tree(auto)"} if cfg.get("support") else {"enable_support": "0"}
    process_extra.update(cfg.get("process", {}))
    for kind, name, extra in (("machine", MACHINE, None), ("process", PROCESS, process_extra), ("filament", cfg.get("filament", FILAMENT), None)):
        paths[kind] = os.path.join(tmp, f"{kind}.json")
        json.dump(preset(kind, name, extra), open(paths[kind], "w"))
    out = os.path.join(tmp, part)
    os.makedirs(out, exist_ok=True)
    sliced = os.path.join(model_dir, "print", "sliced")
    os.makedirs(sliced, exist_ok=True)
    cmd = ["bambu-studio", "--slice", "0", "--orient", "0", "--arrange", "0",
           "--load-settings", f"{paths['machine']};{paths['process']}", "--load-filaments", paths["filament"],
           "--datadir", os.path.join(tmp, "data"), "--outputdir", out,
           "--export-3mf", f"{part}.gcode.3mf", os.path.abspath(os.path.join(model_dir, "print", f"{part}.3mf"))]
    subprocess.run(cmd, capture_output=True, text=True, timeout=1800, env={**os.environ, "LC_ALL": "C"})
    r = json.load(open(os.path.join(out, "result.json")))
    if r.get("return_code") != 0:
        raise SystemExit(f"{part}: {r.get('error_string')}")
    shutil.copy(os.path.join(out, f"{part}.gcode.3mf"), os.path.join(sliced, f"{part}.gcode.3mf"))
    p = r["sliced_plates"][0]
    f = p["filaments"][0]
    return {"minutes": round(p["main_predication"] / 60), "grams": round(f["total_used_g"], 1),
            "support_grams": round(f["total_used_g"] - f["main_used_g"], 1), "support": bool(cfg.get("support"))}

def main(model_dir):
    cfg = json.load(open(os.path.join(model_dir, "print", "slice.json")))
    default = cfg.pop("_default", {})
    res = {"printer": MACHINE, "process": PROCESS, "filament": default.get("filament", FILAMENT), "parts": {}}
    if default.get("process"):
        res["process_overrides"] = default["process"]
    with tempfile.TemporaryDirectory() as tmp:
        for part, c in cfg.items():
            c = {**default, **c, "process": {**default.get("process", {}), **c.get("process", {})}}
            res["parts"][part] = slice_part(model_dir, part, c, tmp)
            v = res["parts"][part]
            print(f"{part}: {v['minutes']//60}h{v['minutes']%60:02d}m, {v['grams']} g (support {v['support_grams']} g)")
    json.dump(res, open(os.path.join(model_dir, "print", "slice_result.json"), "w"), ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
