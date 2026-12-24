# meta-flutter

Yocto Layer for Google Flutter related projects.

Maintainer: Joel Winarske <joel.winarske@linux.com>

Send patches as pull requests against the branch for your release.

### Discord Server https://discord.gg/cBkecwT65Q

### Recommended development flow

* Create a flutter workspace using [flutter_workspace.py](https://github.com/meta-flutter/workspace-automation/blob/main/flutter_workspace.py)
* Debug and validate application running on your host machine using ivi-homescreen, flutter-auto, AGL QEMU, or Linux GTK.
* Create Yocto Recipe for your Flutter application using one of the pre-existing recipes as your template.
* Add your apps recipe and your selected embedder to IMAGE_INSTALL in your conf/local.conf file.
* Image device

### Supported build hosts

x86-64 and aarch64. Flutter publishes its Linux SDK archive for x86-64 only,
so on an aarch64 host the SDK's bundled Dart and host engine tools are
replaced with the ones Flutter publishes per engine revision; the sha256 of
those lives in conf/include/host-sdk.json and the roll records it. CI runs on
x86-64 only, so aarch64 is supported but not continuously tested.

### Supported Flutter Application types

* Flutter Application
* Flutter Web Application

### Flutter Application recipe variables

| Variable                             | Description|
|--------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------|
| `FLUTTER_APPLICATION_PATH`           | This is the path relative to the root of the repository. Override in your application recipe.|
| `FLUTTER_PREBUILD_CMD`               | If set will run before Flutter build step.|
| `PUB_CACHE_EXTRA_ARCHIVE_CMD`        | Command that is run prior to archive step of pub cache fetch. e.g. melos bootstrap.|
| `PUB_CACHE_EXTRA_ARCHIVE_PATH`       | Appends a path to `$PATH` which affects `PUB_CACHE_EXTRA_ARCHIVE_CMD`|
| `APP_AOT_EXTRA`                      | Allows passing dart defines to AOT step. e.g. `-DFLUTTER_APP_FLAVOR=prod`.|
| `APP_AOT_ENTRY_FILE`                 | Allows overriding the entry file. Default is `main.dart`.|
| `APP_GEN_SNAPSHOT_FLAGS`             | Additional flags to pass to gen_snapshot. Default is `--obfuscate`.|
| `FLUTTER_APP_RUNTIME_MODES`          | Allows overriding modes that install app. Default is `release`.|
| `FLUTTER_APPLICATION_INSTALL_PREFIX` | Install prefix for flutter application install. Overriding enables installing into user directory. Default is `${datadir}/flutter`.|
| `FLUTTER_APPLICATION_INSTALL_SUFFIX` | Install suffix for flutter application install. Default is "${PUBSPEC_APPNAME}".|
| `PUBSPEC_IGNORE_LOCKFILE`            | Deletes pubspec.lock file if present.  Used in case where lock file does not build.|
| `APP_CONFIG`                         | toml file to install into bundle folder.  File will be installed as config.toml in the bundle root.|

The environment the recipes hand to `flutter`, `dart` and `pub` -- what we
pin, what those tools read, and what a bitbake task can see at all -- is in
[docs/environment-variables.md](docs/environment-variables.md).

### Supported Engine Variants

* debug
* profile
* release
* jit_release

## Required Layers
* oe-core
* meta-oe
* meta-oe-python

## Dynamic Layers

* meta-oe-gnome
  
Zenity is used for fileselector plugin on ivi-homescreen.  To enable this add meta-gnome to your layers.

* meta-tensorflow

A tflite live object detection example is built when this layer is present.

## Overview

Target BSP is expected to have a GPU with OpenGLES v2.0+ support.  
If you are selecting a part go with v3.0+, ideally one with Vulkan support.

## Notes

* There are no OSS Linux embedders (that I am aware of that currently support software rendering).  The engine does support it.

* `flutter-auto` is the `agl` branch of https://github.com/toyota-connected/ivi-homescreen
  the `main` branch has moved to quarterly releases, the `agl` branch is directly supporting AGL development work.


### General

Targets flutter-engine-* is known to work on

* AGL QEMU images - aarch64/x86_64
* Intel icore7-64
* NVIDIA Nano, Xavier Dev Kits - aarch64
* NXP iMX7, iMX8; imx-weston requires patch for ivi-homescreen + flutter-auto
* Qualcomm DragonBoard DB410c, DB820, SA6155P, SA8xxx - aarch64
* Raspberry Pi 3 / Compute - aarch64 / armv7hf
* Raspberry Pi 4 / Compute - aarch64
* Raspberry Pi ZeroW / Zero2W - aarch64
* Renesas R-Car M3/H3 - aarch64
* STM32MP157x - cortexa7t2hf
* etc

### Gesture responsiveness on custom touch controllers

If drags and swipes feel unresponsive on a custom touch controller, the
cause is usually Flutter's touch slop -- the distance a pointer must travel
before a movement counts as a drag rather than a tap. The default suits a
phone digitizer and is often too small for an industrial or resistive panel.

Patch `kTouchSlop` in `flutter-sdk-native`:

    packages/flutter/lib/src/gestures/constants.dart

Raising it from 18 to 64 has made custom touch controllers markedly more
responsive in the field. The right value is panel-specific, so treat 64 as a
starting point rather than a recommendation.

## Include the Flutter SDK into Yocto SDK

Add to local.conf file:

    TOOLCHAIN_HOST_TASK:append = " nativesdk-flutter-sdk"

Then run:

    bitbake <image name> -c populate_sdk


Note: when using SDK you may need to add the following after installation:

    $ export SDK_ROOT=<install folder>/sysroots/x86_64-nodistrosdk-linux/usr/share/flutter/sdk
    $ git config --global --add safe.directory $SDK_ROOT

## Flutter custom devices

`flutter run -d <device>` against a board over ssh, with the callbacks generated
by the recipe that builds the embedder and merged into your
`custom_devices.json` from the SDK:
[docs/custom-devices.md](docs/custom-devices.md).

## Shader cache on a read-only image

Where each embedder puts the engine's persistent cache, what happens when that
path is not writable, and the two ways an image can arrange one:
[docs/shader-cache.md](docs/shader-cache.md).

## General Yocto Notes

* When building on systems with GCC version > than uninative in Yocto distro add the following to conf/local.conf

    INHERIT:remove = "uninative"


* The first `flutter-engine` fetch downloads about 1.6 GB, or 1 GB with `FLUTTER_ENGINE_CLANG = "yocto"`. Each dependency is its own download, so a failed fetch resumes where it stopped. `bitbake -c cleanall flutter-engine` clears them.

## Flutter Workspace Automation

Please visit [here](https://github.com/meta-flutter/workspace-automation).

## Using Flutter SDK on target

Append this to your `conf/local.conf`

    IMAGE_INSTALL:append = " packagegroup-flutter-sdk-deps"

You will also need to add `dev` packages to your platform that include libegl.so and libGLESv2.so. If the GPU driver for your platform is Mesa (such as Raspberry Pi 3/4/5), add these recipes to IMAGE_INSTALL in your `conf/local.conf`:

    libegl-mesa-dev
    libgles3-mesa-dev

From target terminal

    cd ~
    git clone https://github.com/flutter/flutter
    cd flutter/bin
    export PATH=$PATH:`pwd`
    export GDK_GL=gles
    flutter config --no-enable-android
    flutter config --no-enable-web
    flutter channel stable
    flutter doctor -v

Test gallery app

    cd ~
    git clone https://github.com/flutter/gallery
    cd gallery
    flutter run -d linux

## Process to Auto Roll Flutter Applications, Flutter SDK version, and Dart-SDK recipe

    git clone https://github.com/meta-flutter/meta-flutter
    cd meta-flutter

channel `stable`

    tools/roll_meta_flutter.py

channel `beta`

    tools/roll_meta_flutter.py --channel=beta

channel `dev`

    tools/roll_meta_flutter.py --channel=dev

specific version

    tools/roll_meta_flutter.py --version=2.40.0

## conf/include/flutter-apps.json

This file is the origin of truth for all of the Flutter Applications present, and is used by tools/roll_meta_flutter.py.

roll_meta_flutter.py autogenerates all of the flutter application recipes.

### An app's pubspec.lock belongs to the SDK it was resolved under

The Flutter SDK pins some packages exactly -- flutter_test pins test_api -- and
adds dependencies between releases. A pubspec.lock resolved under one SDK can
fail `flutter pub get --enforce-lockfile` under the next, and that is what
do_archive_pub_cache runs, so an SDK roll can break an app whose source did not
change. An app that ships no pubspec.lock is unaffected: the build resolves one.

`--resolve-all`, which the roll workflow passes, lists each such app at the end
of the roll with what the lockfile would have to change. Either the app's
upstream regenerates its lockfiles under the new SDK and the recipe's SRCREV
moves to that revision, in the same roll, or the app's entry sets
`"pubvendor": true` so the roll ships a lockfile it resolved itself. A
regenerated lockfile does not resolve under the previous SDK either, so the
SRCREV bump cannot land on a branch ahead of that branch's roll.

### Apps that need a webview get no recipe

There is no production-ready webview for the embedders yet.  When the roll
vendors an app, it walks the app's dependency graph and skips the app if any
package name contains `webview` or `web_view`: webview_flutter,
desktop_webview_window, flutter_inappwebview and the like.  It prints the path
that got there, e.g. `ads -> google_mobile_ads -> webview_flutter_android`.
A repo whose apps run without the webview page sets `"allow_webview": true`.
Apps that are not vendored yet are not checked; list them in `ignore`.

### A cargo build hook's crates come through SRC_URI too

A vendored app whose dependencies include a build hook that runs cargo (a
package with `hook/build.dart` and a `Cargo.lock` at its root or up to two
directories above) gets a third file beside the lockfile and pubcache.inc:
`<recipe>-crates.inc`.  It holds a `crate://` URL for each registry crate in
those lockfiles, and a named `git://` URL for each git dependency.
flutter-app-native (`FLUTTER_NATIVE_CARGO = "1"`) replaces crates-io with
the unpacked crates, and each git source with a directory of its crates,
the way `cargo vendor` does, so the lockfile is used as it is.  The recipe
`require`s the file; the roll rewrites it, and removes it once no hook
needs cargo.

### The LICENSE operator differs between master and the release branches

A `license_type` naming more than one license joins them with **`AND` on
master** and with **`&` on wrynose, scarthgap, kirkstone and dunfell**. The
same split applies to `LICENSE` in hand-written recipes. Both spellings are
correct, on their own branch, and converting either way is a regression on the
other -- so do not "fix" one to match the other, and take care when
cherry-picking a recipe or a manifest entry between branches.

The dividing line is oe-core commit 51c7930220 (2026-07-15, "lib/oe: Add SPDX
license library"). Before it, `license.py` recognized only `& | ( )` as
operators, and a bare `AND` matched the license *name* pattern -- so it was
read as a license called "AND" and failed. Since it, `AND` is the native SPDX
operator; `&` is accepted only because `_substitute_legacy_license()` rewrites
it, and `license.py` then warns

    <pn>: LICENSE is using an old syntax and should be upgraded to: "..."

exactly when that rewrite fires. master builds against oe-core `master` -- CI
clones it fresh on every run -- so master needs the newer form, and the release
branches, pinned to older oe-core, need the older one.

## Process used to update a Rust recipe

* Update recipe SRCREV to desired version, rename recipe name to match
* Run bitbake on the recipe, it will likely fail
* Open terminal to path of src
* delete Cargo.lock
* delete toolchain file if present
* add the toolchain version used in yocto to your path ahead of any others
* Manually build the crate using this toolchain. This will create a new Cargo.lock against the toolchain version.  This is a critical step.
* Run [root-pkg-ws](https://github.com/jwinarske/root-pkg-ws) --manifest-path=/Cargo.toml
* Copy the output from this tool to the recipe file
* Rebuild and confirm it passes
* Submit PR with updated recipe

If you need a more recent Rust toolchain for Kirkstone, you can use

    https://git.yoctoproject.org/git/meta-lts-mixins

The takeaway should be that Cargo.lock and toolchain versions are tightly coupled in Yocto.  If you don't follow this in theory you could set network enable for compile, and set the cargo bbclass to auto-vend.  This would break all LTS scenarios.

## The engine's compiler

`flutter-engine` builds with the clang the engine pins, downloaded from
Google.  To build with the distro's clang instead:

    FLUTTER_ENGINE_CLANG = "yocto"

That needs clang 20 or newer.  riscv64 targets always use the distro's clang
for target code.

To override `FLUTTER_SDK_TAG`, regenerate `flutter-engine-deps.inc` for that
engine revision first, see `tools/depsvendor/README.md`.  Otherwise the recipe
is skipped.

## Mirroring gn-based sources

dart-sdk, flutter-engine, libwebrtc and pdfium inherit `deps-vendor`.  Their
gclient dependencies are plain `git://` and `https://` entries, so
`PREMIRRORS`, `MIRRORS` and `BB_GENERATE_MIRROR_TARBALLS` apply as usual.  See
`tools/depsvendor/README.md`.

## Flutter FFI plugins that load a system library

A Dart FFI plugin whose build hook emits a code asset resolved from the system
ends up in `NativeAssetsManifest.json` as `["system", "lib<name>.so"]`, and the
engine `dlopen`s that name at runtime. Plugins are written against desktop
Linux, where the unversioned `.so` is always present. On a Yocto image it is
not: oe-core ships `lib<name>.so.0.X.Y` and the SONAME symlink `lib<name>.so.0`
in the runtime package, and the unversioned symlink only in `-dev`, which
production images exclude. The plugin then fails at first use with

    ArgumentError: Failed to load dynamic library 'libsqlite3.so'

Two things have to be true, and fixing one without the other still fails.

**The asset has to resolve to the system library rather than a vendored copy.**
That is an app-side choice, expressed in the app's own `pubspec.yaml` -- a
`hooks:` section is rejected in `pubspec_overrides.yaml`, so a recipe that does
not own the source has to append it:

    hooks:
      user_defines:
        sqlite3:
          source: system

`flutter-app-native` writes that block. Set `FLUTTER_NATIVE_USER_DEFINES` and
the class appends it between `do_patch` and `do_archive_pub_cache`, which is
where it has to land: editing `pubspec.yaml` after the first dependency
resolution makes the offline `pub get` in `do_compile` re-resolve, which
reaches for security advisories and fails with no network. A `hooks:` section
changes no dependency, so the lockfile is unaffected. The variable, the values
it takes and what it refuses are in
[docs/native-assets.md](docs/native-assets.md).

**The unversioned name has to exist on the image.** Depend on the runtime
package and symlink the unversioned name into the bundle's own `lib` directory:

    RDEPENDS:${PN} += "libsqlite3"

    do_install:append() {
        ln -sf ${libdir}/libsqlite3.so.0 \
            ${D}${FLUTTER_INSTALL_DIR}/${FLUTTER_SDK_VERSION}/${FLUTTER_RUNTIME_MODE}/lib/libsqlite3.so
    }

The bundle's `lib` directory, not `${libdir}`. An unversioned `.so` under
`${libdir}` belongs to `-dev` by oe-core convention and trips the `dev-so` QA
check, so putting it there means suppressing a QA rule that is right. The bundle
directory is already where the embedder finds `libflutter_engine.so`, and
keeping the symlink there also avoids pulling `-dev` -- headers, static
libraries and all -- into a production image.

`flatpak-minimal-appstream-dart-flathub-catalog` carries both halves and is
worth reading before writing a new one.

This is per-app by necessity: only the recipe knows which FFI plugins its app
uses and which libraries they name. There is no layer-wide hook.

### 32-bit targets

Upstream `flutter build bundle` accepts only 64-bit Linux target platforms --
`TargetPlatform` carries `linux_x64`, `linux_arm64` and `linux_riscv64`. The
`flutter-sdk` recipe patches `linux_arm` into flutter_tools
(`recipes-graphics/flutter-sdk/files/0001-flutter_tools-add-linux-arm-target-platform.patch`)
and rebuilds the tool snapshot from the patched source, so a 32-bit ARM
`MACHINE` builds app bundles like any other: the asset bundle is built as
`linux-arm`, the native-assets manifest is keyed `linux_arm` as the engine
expects, and `libapp.so` comes from `gen_snapshot` out of this layer's own
`engine_sdk.zip`, built per `MACHINE`. The patch also lets a custom device
declare `linux-arm`.

x86 and riscv32 are not supported: Dart has no ia32 AOT and no riscv32, so
there is no `gen_snapshot` for them. riscv32 exists in the Dart VM source but
nothing ships for it. `FLUTTER_APP_SUPPORTED_ARCHS` skips app
recipes there at parse time.
