#!/usr/bin/env python3
"""Build the release zips. Usage: package.py <version> <out dir>"""
import os, sys, zipfile

REPO = 'https://github.com/Rhiyo/infinity-engine-ee-coop-achievements'
CONSOLE = '''Achievements a save earned before the mod was installed: once everyone is connected, the host
opens the console (Ctrl+Space) and enters
    C:SetGlobal("CAF_REANNOUNCE","GLOBAL",1)
See the README on GitHub if the console doesn't open.'''

SIMPLE = {
    'bgee-sod': ("Baldur's Gate: Enhanced Edition with Siege of Dragonspear", 'sod'),
    'bgee': ("Baldur's Gate: Enhanced Edition without Siege of Dragonspear", 'bg1'),
    'bg2ee': ("Baldur's Gate II: Enhanced Edition", 'bg2'),
    'iwdee': ("Icewind Dale: Enhanced Edition", 'iwd'),
}


def write(path, files, readme):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        dirs = sorted({os.path.dirname(a) + '/' for a, _ in files if os.path.dirname(a)})
        for d in dirs:
            z.writestr(zipfile.ZipInfo(d), b'')
        for arc, src in files:
            z.write(src, arc)
        z.writestr('coopach-README.txt', readme.replace('\n', '\r\n'))
    print('wrote', path)


def main():
    version, out = sys.argv[1], sys.argv[2]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.makedirs(out, exist_ok=True)
    for key, (title, folder) in SIMPLE.items():
        src = os.path.join(root, 'prebuilt', folder, 'override')
        names = sorted(os.listdir(src))
        files = [('override/' + n, os.path.join(src, n)) for n in names]
        listed = ' and '.join('override/' + n for n in names)
        readme = (f'Co-op achievements for every player: {title} (v{version})\n\n'
                  'Only the host needs this.\n\n'
                  "Extract into the game folder (Steam: right-click the game > Manage > Browse local files),\n"
                  f'so you get {listed}. To uninstall, delete {"that file" if len(names) == 1 else "those files"}.\n\n'
                  f'If another mod already changed {" or ".join(names)}, use the WeiDU zip instead.\n\n'
                  f'{CONSOLE}\n\n{REPO}\n')
        write(os.path.join(out, f'coopach-{key}-{version}.zip'), files, readme)
    mod = os.path.join(root, 'coopach_bg')
    files = [('coopach_bg/' + n, os.path.join(mod, n)) for n in sorted(os.listdir(mod))]
    readme = (f'Co-op achievements for every player: WeiDU installer (v{version})\n\n'
              "For Baldur's Gate: EE (with or without Siege of Dragonspear), Baldur's Gate II: EE, EET and\n"
              'Icewind Dale: EE, including already-modded games. Only the host needs this.\n\n'
              '1. Extract into the game folder.\n'
              '2. Download WeiDU (https://github.com/WeiDUorg/weidu/releases), put it in the game folder\n'
              '   and rename it setup-coopach_bg (setup-coopach_bg.exe on Windows).\n'
              '3. Run it and choose Install. Run it again to uninstall.\n\n'
              f'{CONSOLE}\n\n{REPO}\n')
    write(os.path.join(out, f'coopach-weidu-{version}.zip'), files, readme)


if __name__ == '__main__':
    main()
