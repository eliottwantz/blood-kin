#!/usr/bin/env python3
"""Writes kin/src/icons.blood from a checkout of https://github.com/pierrecomputer/vscode-icons.

    python3 -I scripts/icons.py PATH_TO_CHECKOUT
"""
import json
import re
import shutil
import sys
from pathlib import Path

src = Path(sys.argv[1])
root = Path(__file__).resolve().parent.parent
themes = json.loads((src / "zed/icon_themes/pierre-icons-complete.json").read_text())["themes"]
theme = next(t for t in themes if t["appearance"] == "dark")

paths = {name: Path(icon["path"]).name for name, icon in theme["file_icons"].items()}
folder = Path(theme["directory_icons"]["collapsed"]).name
folder_open = Path(theme["directory_icons"]["expanded"]).name
default = paths["default"]
used = {paths[n] for n in [*theme["file_stems"].values(), *theme["file_suffixes"].values()]}
# The first three have fixed places, which kin/src/icons.blood names.
files = [default, folder, folder_open] + sorted(used - {default, folder, folder_open})


def svg(name):
    """One icon on one line. Blood's SVG reader takes no <style>, so its fills go on the shapes."""
    text = (src / "zed/icons" / name).read_text().strip()
    fills = dict(re.findall(r"\.([\w-]+)\{fill:(#[0-9a-fA-F]+)\}", "".join(re.findall(r"<style>(.*?)</style>", text))))
    text = re.sub(r"<style>.*?</style>", "", text)
    for cls, fill in fills.items():
        text = re.sub(
            rf'<(\w+)([^>]*?) class="{cls}"',
            lambda m: f"<{m[1]}" + re.sub(r' fill="[^"]*"', "", m[2]) + f' fill="{fill}"',
            text,
        )
    text = re.sub(r' class="[^"]*"', "", text)
    assert "<style" not in text and "'" not in text and "$" not in text and "\\" not in text, name
    return text.replace('"', "'").replace("\n", " ")


def table(name, about, entries):
    rows = "\n".join(f'    ("{k}", {files.index(paths[v])})' for k, v in sorted(entries.items()))
    return f"/// {about}\nconst {name}: [(str, u64); {len(entries)}] = [\n{rows}\n]\n"


lower = {k.lower(): v for k, v in theme["file_stems"].items()}
suffixes = {k.lower(): v for k, v in theme["file_suffixes"].items()}
out = f"""/// Pierre's file icons. scripts/icons.py writes this file, so change that instead.
///
/// Copyright (c) 2026 The Pierre Computer Company, MIT License: assets/pierre-icons/LICENSE.md
namespace kin

/// Every icon as SVG. The first three are a file, a closed folder and an open one.
pub const ICONS: [str; {len(files)}] = [
""" + "\n".join(f'    "{svg(f)}"' for f in files) + "\n]\n\n"
out += table("ICON_NAMES", "Whole file names, in lower case, and their icon.", lower) + "\n"
out += table("ICON_ENDS", "What comes after a dot of the name, in lower case, and its icon.", suffixes)
out += """
/// The icon of a file, by its name: a whole name first, then its longest known ending.
pub fn icon_of(name: str) -> u64 {
    let n = name.lower()
    for x in ICON_NAMES { if x.0 == n { return x.1 } }
    let from: u64 = 0
    while from < n.len() {
        let end = n[from..].clone()
        for x in ICON_ENDS { if x.0 == end { return x.1 } }
        from = (n.find_from(".", from) ?? return 0) + 1
    }
    0
}
"""
(root / "kin/src/icons.blood").write_text(out)
(root / "assets/pierre-icons").mkdir(parents=True, exist_ok=True)
shutil.copy(src / "LICENSE.md", root / "assets/pierre-icons/LICENSE.md")
print(f"{len(files)} icons, {len(out)} bytes")
