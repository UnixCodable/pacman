"""Build and archive a platform-specific itch.io game package."""

import platform
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
PACKAGE_DIR = DIST / "Pacman"
SPEC = ROOT / "pacman.spec"

PACKAGE_README = """\
PAC-MAN: GHOSTS! MORE GHOSTS!

To run on linux : unpack zip, launch CLI and run at project root : ./Pacman
Controls: arrow keys move; Escape pauses or resumes.

To use a different game configuration, edit config.json before starting,
or launch the executable with a JSON configuration file path.
Highscores and interface settings are saved beside the game.
"""


def build() -> None:
    """Run PyInstaller using the root-level application spec."""
    command = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--distpath",
        str(DIST),
        "--workpath",
        str(ROOT / "build" / "pyinstaller"),
        str(SPEC),
    ]
    subprocess.run(command, cwd=ROOT, check=True)


def archive() -> Path:
    """Write the built game directory to a platform-named ZIP archive."""
    if not PACKAGE_DIR.is_dir():
        raise FileNotFoundError(
            f"PyInstaller did not create the expected directory: {PACKAGE_DIR}"
        )

    readme_path = PACKAGE_DIR / "README.txt"
    readme_path.write_text(PACKAGE_README, encoding="utf-8")

    archive_path = DIST / (
        f"Pacman-{sys.platform}-{platform.machine().lower()}.zip"
    )
    with zipfile.ZipFile(
        archive_path,
        mode="w",
        compression=zipfile.ZIP_DEFLATED,
    ) as package:
        for path in sorted(PACKAGE_DIR.rglob("*")):
            if path.is_file():
                package.write(path, path.relative_to(DIST))

    return archive_path


def main() -> int:
    """Build the executable folder and its upload-ready ZIP archive."""
    try:
        build()
        archive_path = archive()
    except (FileNotFoundError, subprocess.CalledProcessError) as error:
        print(f"Packaging failed: {error}", file=sys.stderr)
        return 1

    print(f"Package created: {archive_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
