"""Package reviewed text only. Stable output independent of checkout folder or clock."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_STORED
from hashlib import sha256

ROOT = Path(__file__).resolve().parent
NAME = 'XUMO-TwrpMaker-source'
VERSION = '1.3.0'
FILES = '''.gitignore LICENSE README.md THIRD_PARTY.md TwrpMaker.py TwrpMaker.pyw
app/__init__.py app/version.py app/core/__init__.py app/core/bootimg.py
app/core/builder.py app/core/errors.py app/core/ramdisk.py app/core/theme.py
app/ui/__init__.py app/ui/main_window.py build/make_icon.py build/version.txt
build_release.py package_source.py requirements.txt resources/README.md'''.split()


def main():
    stream = BytesIO()
    with ZipFile(stream, 'w', compression=ZIP_STORED) as archive:
        for name in sorted(FILES):
            path = ROOT / name
            if path.resolve() != path or not path.is_file():
                raise SystemExit('Missing or linked source: ' + name)
            data = path.read_bytes()
            data.decode('utf-8')
            info = ZipInfo(NAME + '/' + name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    blob = stream.getvalue()
    result = ROOT.parent / (NAME + '_v' + VERSION + '.zip')
    try:
        with result.open('xb') as f:
            f.write(blob)
    except FileExistsError:
        if result.read_bytes() != blob:
            raise SystemExit('A different ZIP already exists; refusing to overwrite')
    print(result.name, len(FILES), 'files;', 'SHA-256:', sha256(blob).hexdigest())


if __name__ == '__main__':
    main()
