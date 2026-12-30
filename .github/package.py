"""Read only the local builder's ZIP and emit a checked, install-ready patch."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import hashlib
import os
import re
import sys
import tempfile

src = Path("input.zip")
actual = "sha256:" + hashlib.sha256(src.read_bytes()).hexdigest()
if actual != os.environ["INPUT_DIGEST"]:
    raise SystemExit("输入包与 GitHub 记录的 SHA-256 不一致")
print("Input", actual)
files = {}
with ZipFile(src) as archive:
    if sum(item.file_size for item in archive.infolist()) > 512 * 1024**2:
        raise ValueError("输入包异常，请检查是否混入了原版文件")
    for item in archive.infolist():
        if item.is_dir():
            continue
        name = item.filename.replace("\\", "/")
        if name in files or not item.file_size:
            raise ValueError(name)
        files[name] = archive.read(item)

sys.path.insert(0, str(Path("Localization").resolve()))
from rvdata import File, scripts

dest = "dist/Laetitia-zh-CN.zip"
required = {"Data/Scripts.rvdata2", "Game.ini", "Credits/Credits.txt"}
if not required <= files.keys() or not any(re.fullmatch(r"Data/Map\d+\.rvdata2", key) for key in files):
    raise ValueError("缺少补丁文件")
for name, data in files.items():
    if name in ("Game.ini", "Credits/Credits.txt"):
        continue
    if not re.fullmatch(r"Data/(?:Actors|Armors|Classes|CommonEvents|Enemies|Items|MapInfos|Map\d+|Scripts|Skills|States|System|Troops|Weapons|Animations|Tilesets)\.rvdata2", name):
        raise ValueError("非预期文件 " + name)
    if data[:2] != b"\x04\x08":
        raise ValueError("不是有效的 RGSS3 数据 " + name)
if "莱蒂西娅的堕落" not in files["Game.ini"].decode("utf16"):
    raise ValueError("未找到中文标题")
if not any("module LaetitiaCN" in text for _, _, _, text in scripts(File(files["Data/Scripts.rvdata2"]))):
    raise ValueError("未找到简中脚本")
output = dict(files)

output["LICENSE-zh.txt"] = Path("LICENSE").read_bytes()
output["安装说明.txt"] = Path("dist/notes.md").read_bytes()
with ZipFile(dest, "x", ZIP_DEFLATED, compresslevel=9) as z:
    for name in sorted(output):
        z.writestr(name, output[name])
with ZipFile(dest) as z:
    assert set(z.namelist()) == output.keys()
    for name, data in output.items():
        assert z.read(name) == data
print(dest, len(output), "files verified")
