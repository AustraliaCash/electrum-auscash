# -*- mode: python -*-

from PyInstaller.utils.hooks import collect_data_files, collect_submodules, collect_dynamic_libs

import os
import sys
cmdline_name = os.environ.get("ELECTRUM_CMDLINE_NAME")
if not cmdline_name:
    for i, x in enumerate(sys.argv):
        if x == '--name':
            cmdline_name = sys.argv[i+1]
            break
if not cmdline_name:
    raise Exception('no ELECTRUM_CMDLINE_NAME or --name supplied')

home = 'C:\\auscash\\'

# see https://github.com/pyinstaller/pyinstaller/issues/2005
hiddenimports = []
# electrum_ltc is a compatibility namespace that dynamically redirects imports
# to auscash.*. PyInstaller must bundle both names: GUI modules import the
# legacy electrum_ltc paths, while the implementation lives under auscash.
auscash_submodules = collect_submodules('auscash')
hiddenimports += auscash_submodules
# Modules imported through the electrum_ltc compatibility bridge at GUI startup.
# Keep these explicit: PyInstaller's submodule discovery can omit modules whose
# imports are only reached through the legacy namespace bridge.
hiddenimports += [
    'auscash.base_wizard',
    'auscash.slip39',
    'auscash.qrreader',
    'auscash.qrreader.abstract_base',
    'auscash.qrreader.zbar',
]
# The desktop QR camera implementation is loaded lazily by the Qt GUI.
hiddenimports += collect_submodules('auscash.gui.qt.qrreader', on_error='raise')
hiddenimports += [
    'electrum_ltc' + module_name[len('auscash'):]
    for module_name in auscash_submodules
]
# Add legacy aliases for the QR reader modules explicitly as well.
hiddenimports += [
    'electrum_ltc.qrreader',
    'electrum_ltc.qrreader.abstract_base',
    'electrum_ltc.qrreader.zbar',
]
hiddenimports += collect_submodules('pkg_resources')  # workaround for https://github.com/pypa/setuptools/issues/1963
hiddenimports += collect_submodules('trezorlib')
hiddenimports += collect_submodules('safetlib')
hiddenimports += collect_submodules('btchip')
hiddenimports += collect_submodules('keepkeylib')
hiddenimports += collect_submodules('websocket')
hiddenimports += collect_submodules('ckcc')
hiddenimports += collect_submodules('bitbox02')
hiddenimports += ['auscash.plugins.jade.jade']
hiddenimports += ['auscash.plugins.jade.jadepy.jade']
hiddenimports += ['_scrypt', 'PyQt5.QtPrintSupport', 'PyQt5.QtSvg']  # needed by Revealer


binaries = []

# Workaround for "Retro Look":
binaries += [b for b in collect_dynamic_libs('PyQt5') if 'qwindowsvista' in b[0]]

binaries += [('C:/tmp/libsecp256k1-0.dll', '.')]
binaries += [('C:/tmp/libusb-1.0.dll', '.')]
binaries += [('C:/tmp/libzbar-0.dll', '.')]

datas = [
    (home+'auscash/*.json', 'auscash'),
    (home+'auscash/lnwire/*.csv', 'auscash/lnwire'),
    (home+'auscash/wordlist/english.txt', 'auscash/wordlist'),
    (home+'auscash/wordlist/slip39.txt', 'auscash/wordlist'),
    (home+'auscash/locale', 'auscash/locale'),
    (home+'auscash/plugins', 'auscash/plugins'),
    (home+'auscash/gui/icons', 'auscash/gui/icons'),
]
datas += collect_data_files('trezorlib')
datas += collect_data_files('safetlib')
datas += collect_data_files('btchip')
datas += collect_data_files('keepkeylib')
datas += collect_data_files('ckcc')
datas += collect_data_files('bitbox02')

# We don't put these files in to actually include them in the script but to make the Analysis method scan them for imports
a = Analysis([home+'run_auscash',
              home+'auscash/gui/qt/main_window.py',
              home+'auscash/gui/qt/qrreader/qtmultimedia/camera_dialog.py',
              home+'auscash/gui/text.py',
              home+'auscash/util.py',
              home+'auscash/wallet.py',
              home+'auscash/simple_config.py',
              home+'auscash/bitcoin.py',
              home+'auscash/blockchain.py',
              home+'auscash/dnssec.py',
              home+'auscash/commands.py',
              home+'auscash/plugins/cosigner_pool/qt.py',
              home+'auscash/plugins/trezor/qt.py',
              home+'auscash/plugins/safe_t/client.py',
              home+'auscash/plugins/safe_t/qt.py',
              home+'auscash/plugins/keepkey/qt.py',
              home+'auscash/plugins/ledger/qt.py',
              home+'auscash/plugins/coldcard/qt.py',
              home+'auscash/plugins/jade/qt.py',
              #home+'packages/requests/utils.py'
              ],
             binaries=binaries,
             datas=datas,
             #pathex=[home+'lib', home+'gui', home+'plugins'],
             hiddenimports=hiddenimports,
             hookspath=[])


# http://stackoverflow.com/questions/19055089/pyinstaller-onefile-warning-pyconfig-h-when-importing-scipy-or-scipy-signal
for d in a.datas:
    if 'pyconfig' in d[0]:
        a.datas.remove(d)
        break

# Strip out parts of Qt that we never use. Reduces binary size by tens of MBs. see #4815
qt_bins2remove=('qt5web', 'qt53d', 'qt5game', 'qt5designer', 'qt5quick',
                'qt5location', 'qt5test', 'qt5xml', r'pyqt5\qt\qml\qtquick')
print("Removing Qt binaries:", *qt_bins2remove)
for x in a.binaries.copy():
    for r in qt_bins2remove:
        if x[0].lower().startswith(r):
            a.binaries.remove(x)
            print('----> Removed x =', x)

qt_data2remove=(r'pyqt5\qt\translations\qtwebengine_locales',)
print("Removing Qt datas:", *qt_data2remove)
for x in a.datas.copy():
    for r in qt_data2remove:
        if x[0].lower().startswith(r):
            a.datas.remove(x)
            print('----> Removed x =', x)

# not reproducible (see #7739):
print("Removing *.dist-info/ from datas:")
for x in a.datas.copy():
    if ".dist-info\\" in x[0].lower():
        a.datas.remove(x)
        print('----> Removed x =', x)


# hotfix for #3171 (pre-Win10 binaries)
a.binaries = [x for x in a.binaries if not x[1].lower().startswith(r'c:\windows')]

pyz = PYZ(a.pure)


#####
# "standalone" exe with all dependencies packed into it

exe_standalone = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name=os.path.join('build\\pyi.win32\\auscash', cmdline_name + ".exe"),
    debug=False,
    strip=None,
    upx=False,
    icon=home+'auscash/gui/icons/auscash.ico',
    console=False)
    # console=True makes an annoying black box pop up, but it does make Electrum output command line commands, with this turned off no output will be given but commands can still be used

exe_portable = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas + [('is_portable', 'README.md', 'DATA')],
    name=os.path.join('build\\pyi.win32\\auscash', cmdline_name + "-portable.exe"),
    debug=False,
    strip=None,
    upx=False,
    icon=home+'auscash/gui/icons/auscash.ico',
    console=False)

#####
# exe and separate files that NSIS uses to build installer "setup" exe

exe_inside_setup_noconsole = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name=os.path.join('build\\pyi.win32\\auscash', cmdline_name),
    debug=False,
    strip=None,
    upx=False,
    icon=home+'auscash/gui/icons/auscash.ico',
    console=False)

exe_inside_setup_console = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name=os.path.join('build\\pyi.win32\\auscash', cmdline_name+"-debug"),
    debug=True,
    strip=None,
    upx=False,
    icon=home+'auscash/gui/icons/auscash.ico',
    console=True)

coll = COLLECT(
    exe_inside_setup_noconsole,
    exe_inside_setup_console,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=None,
    upx=True,
    debug=False,
    icon=home+'auscash/gui/icons/auscash.ico',
    console=False,
    name=os.path.join('dist', 'auscash'))
