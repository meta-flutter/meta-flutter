# SPDX-License-Identifier: MIT
#
# Start every Flutter app bundle in the image under a headless Weston and
# check that it keeps running, logs no Dart error and draws something.  An
# app that exits 0 on its own with no error, such as a self-checking
# integration test, passes too.
#
# Writes flutter-apps.json and one screenshot per app to
# ${WORKDIR}/flutter-apps/ of the image recipe.
#
# FLUTTER_APPS_EMBEDDER: embedder command, the bundle directory is appended
# (default "homescreen -b", ivi-homescreen).
# FLUTTER_APPS_SETTLE: seconds to wait before checking (default 15).
# FLUTTER_APPS_SKIP: install suffixes of apps not to start, such as ones that
# need a GPU or a DRM/KMS backend.  Reported as skipped.
# FLUTTER_APPS_ENV: VAR=value pairs added to every app's environment, such
# as FIREBASE_EMULATOR_HOST=10.0.2.2 for the host under slirp.
#
# Needs weston with the headless backend, weston-examples for
# weston-screenshooter, and an embedder.  No GPU: weston renders with pixman
# and mesa falls back to software GL.  For example, in local.conf:
#
#   IMAGE_CLASSES += "testimage"
#   TEST_SUITES = "ping ssh flutter_apps"
#   TEST_RUNQEMUPARAMS = "kvm nographic slirp"
#   EXTRA_IMAGE_FEATURES += "allow-empty-password empty-root-password allow-root-login"
#   PACKAGECONFIG:append:pn-weston = " headless"
#   CORE_IMAGE_EXTRA_INSTALL += "ivi-homescreen weston-examples packagegroup-flutter-samples"
#   # The test reads these from the image's testdata.json, written with the
#   # rootfs; without this a change to them needs a rootfs rebuild by hand.
#   write_image_test_data[vardeps] += "FLUTTER_APPS_EMBEDDER FLUTTER_APPS_SETTLE FLUTTER_APPS_SKIP FLUTTER_APPS_ENV"
#
#   bitbake core-image-weston && bitbake -c testimage core-image-weston

import json
import os
import re
import struct
import time
import zlib

from oeqa.runtime.case import OERuntimeTestCase
from oeqa.core.decorator.depends import OETestDepends
from oeqa.runtime.decorator.package import OEHasPackage

RUNTIME = '/run/flutter-apps'
ENV = f'XDG_RUNTIME_DIR={RUNTIME} WAYLAND_DISPLAY=wayland-test'

# Lines that mean the app is broken even if the process is still up.
ERRORS = (
    'Unhandled Exception',
    'EXCEPTION CAUGHT BY',
    'MissingPluginException',
    'Unable to load asset',
    'Failed to load',
    'Segmentation fault',
    'Aborted',
    'Another exception was thrown',
)

# A release build has no error widget, so an app that catches an error and
# prints it, or the framework's own report after the first, shows only as a
# print: "flutter: UnimplementedError: ...", "flutter: Error: ...".
PRINTED_ERROR = re.compile(r'flutter: \w*(?:Error|Exception)[:(]')


def error_lines(text):
    return [l for l in text.splitlines()
            if any(e in l for e in ERRORS) or PRINTED_ERROR.search(l)][:10]


def png_pixels(path):
    """RGB(A) bytes of an 8-bit truecolor PNG, filters undone."""
    with open(path, 'rb') as f:
        data = f.read()
    pos, idat, width = 8, b'', None
    while pos < len(data):
        n, kind = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if kind == b'IHDR':
            width, height, depth, ctype = struct.unpack('>IIBB', body[:10])
            if depth != 8 or ctype not in (2, 6):
                raise ValueError(f'unsupported PNG: depth {depth} type {ctype}')
            bpp = 3 if ctype == 2 else 4
        elif kind == b'IDAT':
            idat += body
        pos += 12 + n
    raw = zlib.decompress(idat)
    stride = width * bpp
    out = bytearray()
    prev = bytearray(stride)
    i = 0
    for _ in range(height):
        ftype = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c = prev[x - bpp] if x >= bpp else 0
            if ftype == 1:
                line[x] = (line[x] + a) & 0xff
            elif ftype == 2:
                line[x] = (line[x] + b) & 0xff
            elif ftype == 3:
                line[x] = (line[x] + (a + b) // 2) & 0xff
            elif ftype == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if pa <= pb and pa <= pc else b if pb <= pc else c
                line[x] = (line[x] + pr) & 0xff
        out += line
        prev = line
    return bytes(out), bpp


def distinct_colors(path, limit=64):
    pix, bpp = png_pixels(path)
    seen = set()
    for i in range(0, len(pix), bpp * 7):
        seen.add(pix[i:i + 3])
        if len(seen) >= limit:
            break
    return len(seen)


class FlutterAppsTest(OERuntimeTestCase):

    @classmethod
    def setUpClass(cls):
        cls.out = os.path.join(cls.td.get('WORKDIR', '.'), 'flutter-apps')
        os.makedirs(cls.out, exist_ok=True)
        cls.embedder = cls.td.get('FLUTTER_APPS_EMBEDDER') or 'homescreen -b'
        cls.settle = int(cls.td.get('FLUTTER_APPS_SETTLE') or 15)
        cls.skip = set((cls.td.get('FLUTTER_APPS_SKIP') or '').split())
        cls.env = ' '.join([ENV] + (cls.td.get('FLUTTER_APPS_ENV') or '').split())

    def _weston(self):
        self.target.run('systemctl stop weston.service weston.socket 2>/dev/null; '
                        f'pkill -x weston; rm -rf {RUNTIME}; mkdir -m 0700 -p {RUNTIME}')
        self.target.run(f'{ENV} weston --backend=headless --renderer=pixman '
                        '--width=1280 --height=800 --socket=wayland-test --debug '
                        '--shell=kiosk </dev/null >/tmp/weston.log 2>&1 &')
        for _ in range(20):
            status, _ = self.target.run(f'test -S {RUNTIME}/wayland-test')
            if status == 0:
                return
            time.sleep(0.5)
        _, log = self.target.run('cat /tmp/weston.log')
        self.fail(f'weston did not start:\n{log}')

    def _bundles(self):
        status, out = self.target.run(
            'for d in /usr/share/flutter/*/*/release; do '
            '[ -d "$d/data/flutter_assets" ] && echo "$d"; done')
        return sorted(line for line in out.splitlines() if line.startswith('/'))

    def _run_one(self, bundle):
        app = bundle.split('/')[4]
        log = f'/tmp/{app}.log'
        r = {'app': app, 'bundle': bundle}
        # The subshell records the exit code, so an app that finishes its own
        # checks and exits 0, as some integration tests do, is told apart from
        # one that crashed.  It starts in the bundle directory, where an app
        # that loads a native library from lib/ over FFI finds it.
        self.target.run(f'rm -f /tmp/{app}.rc; (cd {bundle} && {self.env} {self.embedder} '
                        f'{bundle} </dev/null >{log} 2>&1 & echo $! > /tmp/{app}.pid; '
                        f'wait $!; echo $? > /tmp/{app}.rc) >/dev/null 2>&1 &')
        time.sleep(self.settle)
        status, _ = self.target.run(f'kill -0 $(cat /tmp/{app}.pid)')
        r['alive'] = status == 0
        r['exit'] = None
        if not r['alive']:
            status, rc = self.target.run(f'cat /tmp/{app}.rc')
            if status == 0 and rc.strip().isdigit():
                r['exit'] = int(rc.strip())
            # A SIGKILL leaves nothing in the app's log; the kernel may say why.
            _, dmesg = self.target.run('dmesg | tail -n 20')
            r['dmesg'] = dmesg.splitlines()
        self.target.run(f'rm -f /tmp/wayland-screenshot-*.png; '
                        f'cd /tmp && {ENV} weston-screenshooter')
        status, shot = self.target.run('ls /tmp/wayland-screenshot-*.png | head -n 1')
        if status == 0 and shot.strip():
            local = os.path.join(self.out, f'{app}.png')
            self.target.copyFrom(shot.strip(), local)
            try:
                r['colors'] = distinct_colors(local)
            except Exception as e:
                r['colors'] = None
                r['png_error'] = str(e)
        else:
            r['colors'] = None
        self.target.run(f'kill $(cat /tmp/{app}.pid) 2>/dev/null; sleep 1; '
                        f'kill -9 $(cat /tmp/{app}.pid) 2>/dev/null')
        _, text = self.target.run(f'cat {log}')
        with open(os.path.join(self.out, f'{app}.log'), 'w') as f:
            f.write(text)
        r['errors'] = error_lines(text)
        drew = (r['colors'] or 0) > 1
        r['ok'] = not r['errors'] and (r['alive'] and drew or r['exit'] == 0)
        return r

    @OETestDepends(['ssh.SSHTest.test_ssh'])
    @OEHasPackage(['weston'])
    def test_flutter_apps(self):
        self._weston()
        bundles = self._bundles()
        self.assertTrue(bundles, 'no Flutter app bundles in the image')
        results = []
        for bundle in bundles:
            if bundle.split('/')[4] in self.skip:
                results.append({'app': bundle.split('/')[4], 'bundle': bundle,
                                'skipped': True, 'ok': True})
                self.logger.info('SKIP %s', bundle.split('/')[4])
                continue
            r = self._run_one(bundle)
            results.append(r)
            self.logger.info('%s %s alive=%s exit=%s colors=%s errors=%d',
                             'PASS' if r['ok'] else 'FAIL', r['app'], r['alive'],
                             r['exit'], r['colors'], len(r['errors']))
        with open(os.path.join(self.out, 'flutter-apps.json'), 'w') as f:
            json.dump(results, f, indent=1)
        failed = [r['app'] for r in results if not r['ok']]
        self.assertFalse(failed, f'{len(failed)} of {len(results)} apps failed: '
                                 f'{", ".join(failed)}')
