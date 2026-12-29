"""Compose Android UI from the desktop source and explicit mobile overlays.

Generated assets are not tracked. This build stage needs only Python's standard
library, and can be run separately from Gradle for browser integration tests.
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MOBILE = ROOT / "android" / "ui"
DEFAULT_OUTPUT = ROOT / "dist" / "Android" / "assets"


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected exactly one mobile override target: {old[:100]!r}")
    return text.replace(old, new, 1)


def edit(path, old, new):
    text = path.read_text(encoding="utf-8")
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(replace_once(text, old, new))


def mobile_help(path):
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("const HELP_DATA=") or not raw.rstrip().endswith(";"):
        raise ValueError("Unexpected generated Help format")
    data = json.loads(raw[len("const HELP_DATA="):].rstrip()[:-1])
    config = json.loads((MOBILE / "help-overrides.json").read_text(encoding="utf-8"))
    output = {}
    for lang in ("en", "fa"):
        spec = config[lang]
        titles = [topic["title"] for topic in data[lang]]
        required = set(spec["overrides"]) | set(spec["exclude"])
        if any(titles.count(title) != 1 for title in required):
            raise ValueError(f"Missing or ambiguous mobile Help override in {lang}")
        topics = []
        for topic in data[lang]:
            title = topic["title"]
            if title in spec["exclude"]:
                continue
            item = {key: value.replace("ه ی", "ه‌ی") for key, value in topic.items()} if lang == "fa" else dict(topic)
            item.update(spec["overrides"].get(title, {}))
            topics.append(item)
        output[lang] = topics
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write("const HELP_DATA=" + json.dumps(output, ensure_ascii=False, separators=(",", ":")) + ";\n")


def compose(output=DEFAULT_OUTPUT):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="mechfem-mobile-") as temporary:
        ui = Path(temporary) / "ui"
        subprocess.run([sys.executable, str(ROOT / "windows" / "compose.py"), "--output", str(ui)], check=True)
        for name in ("studio.html", "english.html"):
            edit(ui / name, '<script src="appearance.js"></script></head>', '<script src="android-bridge.js"></script><script src="appearance.js"></script><link rel="stylesheet" href="android-mobile.css"></head>')
            edit(ui / name, '</body>', '<script src="android-mobile.js"></script></body>')
        edit(ui / "appearance.js", '"پیروی از تنظیمات ویندوز","Follow Windows preferences"', '"پیروی از تنظیمات اندروید","Follow system preferences"')
        edit(ui / "desktop.js", '"بسته OCR زبان انگلیسی ویندوز در دسترس نیست.","Windows English OCR is unavailable."', '"تشخیص متن انگلیسی روی گوشی در دسترس نیست.","On-device English OCR is unavailable."')
        edit(ui / "help.js", '''    $("helpTopics").querySelector('[aria-current="true"]')?.scrollIntoView({block:"nearest",inline:"nearest"});
    $("helpSearch").focus({preventScroll:true});''', '''    if(window.mechfemMobileGuideOpen){
      window.mechfemMobileGuideOpen(Boolean(topic));
    }else{
      $("helpTopics").querySelector('[aria-current="true"]')?.scrollIntoView({block:"nearest",inline:"nearest"});
      $("helpSearch").focus({preventScroll:true});
    }''')
        edit(ui / "photo.js", '.replaceAll("Size"," ")', '.split("Size").join(" ")')
        mobile_help(ui / "help-data.js")
        for name in ("android-bridge.js", "android-mobile.css", "android-mobile.js"):
            shutil.copyfile(MOBILE / name, ui / name)
        # Only the dedicated generated UI directory is replaced, and only after
        # composition has finished successfully, so stale output cannot ship.
        dest = output / "ui"
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(ui, dest)
        shutil.copyfile(ROOT / "LICENSE", output / "LICENSE")
    print(f"Android assets composed: {len(list((output / 'ui').iterdir()))} UI files")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    compose(parser.parse_args().output)
