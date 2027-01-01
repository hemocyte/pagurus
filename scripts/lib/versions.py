"""The version of Pagurus, which several files have to state, and the one of Limulus.
Birgus changes only the first."""
import pathlib, re, tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PROGRAM = ROOT / "packages/pagurus/main.blood"
NUMBER = r"\d+\.\d+\.\d+(?:-[a-z]+\.\d+)?"


def current():
    """What `pagurus --version` prints."""
    return re.search(rf'const VERSION: str = "({NUMBER})"', PROGRAM.read_text())[1]


def stated():
    """Each place that birgus.toml names, with the version that it has."""
    found = []
    for entry in tomllib.loads((ROOT / "birgus.toml").read_text())["files"]:
        if entry.get("stable") and "-" in current():
            continue  # In a prerelease, these still have the last stable version.
        for path in sorted(ROOT.glob(entry["path"])):
            for text in entry["text"] if isinstance(entry["text"], list) else [entry["text"]]:
                before, after = map(re.escape, text.split("{version}"))
                versions = re.findall(f"{before}({NUMBER}){after}", path.read_text())
                found += [(path.relative_to(ROOT), version) for version in versions or [None]]
    return found


def limulus():
    """Each place that names a version of Limulus, with that version. They all have to be the same,
    because its packages belong together."""
    found = []
    for path in sorted(ROOT.glob("packages/*/package.blood")):
        found += [(path, tag) for tag in re.findall(r'limulus\.git", tag: "v(.*?)"', path.read_text())]
    lock = ROOT / "package.lock"
    for block in re.findall(r"(?s)LockedDep \{.*?\n    \}", lock.read_text()):
        if "limulus.git" in block:
            found += [(lock, tag) for tag in re.findall(r'(?:version: "|refs/tags/v)(.*?)"', block)]
    return [(path.relative_to(ROOT), version) for path, version in found]


def toolchain():
    """The version of Blood that Pagurus is built with."""
    return re.search(r'toolchain: "(.*?)"', (ROOT / "workspace.blood").read_text())[1]
