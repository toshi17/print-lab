"""3MF の物体 (Hook と Body) を、1 つの物体の部品にまとめる (build.sh が呼ぶ)。
はめ込んだまま刷る 2 つの体を別々の物体で置くと、Bambu Studio は互いの G-code が近すぎる (衝突) と判断して止まる。
1 つの物体の部品にすれば、同じ物体の中の形として層ごとにまとめて刷る (間の隙間はそのまま)。
使い方: python3 merge3mf.py <file.3mf> <物体の名前>"""
import re, shutil, sys, tempfile, zipfile

def main(path, name):
    with zipfile.ZipFile(path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    key = next(n for n in files if n.lower().endswith(".model"))
    xml = files[key].decode()
    ids = re.findall(r'<item objectid="(\d+)"[^>]*/>', xml)
    if len(ids) < 2:
        return
    new = str(max(int(i) for i in re.findall(r'<object id="(\d+)"', xml)) + 1)
    comps = "".join(f'<component objectid="{i}"/>' for i in ids)
    obj = f'<object id="{new}" type="model" name="{name}"><components>{comps}</components></object>'
    xml = xml.replace("</resources>", obj + "</resources>")
    xml = re.sub(r'(\s*<item objectid="\d+"[^>]*/>)+', f'<item objectid="{new}"/>', xml, count=1)
    files[key] = xml.encode()
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".3mf").name
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in files.items():
            z.writestr(n, d)
    shutil.move(tmp, path)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
