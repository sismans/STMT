# -*- mode: python ; coding: utf-8 -*-
# Tek dosyalık (portable) STMT derlemesi: Python, CoolProp, NumPy ve Matplotlib paketin içindedir.
import sys
block_cipher = None
a = Analysis(
    ['src/stim_app.py'],
    pathex=['src'],
    binaries=[],
    datas=[('src/logo.png', '.'), ('src/icon.ico', '.'), ('src/help_tr.html', '.'),
           ('src/help_en.html', '.'), ('src/help_tr_dosyalar', 'help_tr_dosyalar')],
    hiddenimports=['CoolProp.CoolProp', 'matplotlib.backends.backend_tkagg', 'PIL._tkinter_finder', 'PIL.ImageTk'],
    hookspath=[], hooksconfig={}, runtime_hooks=[], excludes=[], noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name='STMT',
    debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
    runtime_tmpdir=None, console=False, disable_windowed_traceback=False,
    icon=['src/icon_fixed.ico'] if sys.platform.startswith('win') else None,
)
