"""The version of Pagurus, which several files have to state, and the one of Limulus.
release-please changes only the first."""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PROGRAM = ROOT / "packages/pagurus/main.blood"
MANIFEST = ROOT / ".release-please-manifest.json"
NUMBER = r"\d+\.\d+\.\d+"


def current():
    """What `pagurus --version` prints."""
    return re.search(rf'const VERSION: str = "({NUMBER})"', PROGRAM.read_text())[1]


def stated():
    """Each place that has the version, with the version that it has."""
    found = [(PROGRAM, current())]
    for path in sorted(ROOT.glob("packages/*/package.blood")):
        # Without a version, Blood takes 0.1.0.
        version = re.search(rf'(?m)^    version: "({NUMBER})" // x-release-please-version$', path.read_text())
        found.append((path, version and version[1]))
    for path in ROOT / "README.md", ROOT / "docs/site/install.mdx":
        # A comment is <!-- --> in Markdown and {/* */} in MDX.
        for block in re.findall(r"(?s)x-release-please-start-version(.*?)x-release-please-end", path.read_text()):
            found += [(path, version) for version in re.findall(NUMBER, block)]
    # The manifest has the last release, so it's empty before the first.
    if released := json.loads(MANIFEST.read_text()).get("."):
        found.append((MANIFEST, released))
    return [(path.relative_to(ROOT), version) for path, version in found]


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
