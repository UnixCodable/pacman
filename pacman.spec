from pathlib import Path

ROOT = Path(SPECPATH)
ASSETS = ROOT / "src" / "interface" / "assets"
asset_data = [
    (
        str(path),
        (Path("src/interface/assets") / path.relative_to(ASSETS)).parent.as_posix(),
    )
    for path in ASSETS.rglob("*")
    if path.is_file()
]

a = Analysis(
    [str(ROOT / "pac-man.py")],
    pathex=[str(ROOT)],
    binaries=[],
    datas=[
        (str(ROOT / "config.json"), "."),
        *asset_data,
    ],
    hiddenimports=["mazegenerator"],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="Pacman",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    contents_directory=".",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="Pacman",
)
