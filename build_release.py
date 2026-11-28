"""Build from the source snapshot; never download a ramdisk."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    os.chdir(ROOT)
    rd = Path('resources/universal_ramdisk.bin')
    if not rd.is_file() or not rd.stat().st_size:
        raise SystemExit('Missing local input: resources/universal_ramdisk.bin (see README.md)')
    if sys.platform != 'win32':
        raise SystemExit('Windows x64 required')
    dest = Path('dist/TwrpMaker')
    if dest.exists():
        raise SystemExit('dist/TwrpMaker already exists; use a clean source directory')
    subprocess.run([sys.executable, 'build/make_icon.py'], check=True)
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--clean', '--noupx', '--onedir',
                    '--windowed', '--name', 'TwrpMaker', '--workpath', 'buildwork',
                    '--specpath', '.', '--distpath', 'dist', '--icon', 'build/icon.ico',
                    '--version-file', 'build/version.txt', '--collect-data', 'customtkinter',
                    '--collect-data', 'tkinterdnd2', '--hidden-import', 'PIL._tkinter_finder',
                    '--add-data', str(rd) + os.pathsep + 'resources', 'TwrpMaker.pyw'], check=True)
    for name in ('README.md', 'LICENSE', 'THIRD_PARTY.md'):
        shutil.copyfile(name, dest / name)
    print(dest / 'TwrpMaker.exe')


if __name__ == '__main__':
    main()
