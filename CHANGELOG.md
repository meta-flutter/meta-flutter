# Changelog

December 31, 2026
1. port master #1260 through #1387
   - not ported: #1304, the new layer format; #1344 and #1348,
     booleans bitbake 2.8 does not read; #1349, master's oe-core pin;
     #1270, #1285, #1306 and #1331, master's own rolls; #1271 and
     #1272, already here as #1275
   - this branch keeps the old layer format, "1" for flags, & in
     LICENSE, dynamic-layers/, WORKDIR for UNPACKDIR, S on git
     recipes, and meta-clang with the clang-layer bbappends
   - libwebrtc 125 goes; 144 builds here, its DEPS through SRC_URI
   - flutter-engine: no riscv64 clang-native, meta-clang's 18.1.8 is
     too old for the engine's flags
   - flutter-clang-toolchain.inc checks target recipes only;
     meta-clang pins native to gcc, and dart-sdk-native builds with
     the vendored clang
   - ci: master's pdfium, libwebrtc, dart app, rive, flutter_scene,
     firebase_ffi, ffi-plugin-test and jit_release steps

December 30, 2026
1. ivi-homescreen and flutter-auto: roll to 3.3.0 (e9c30411), with
   ivi-homescreen-plugins v3.1.0 (84044fcd).  ivi-homescreen-shared
   and the integration test apps follow; #1375 had left them at 3.2.1.
   Their pub caches are unchanged
2. camera-pipewire: depends on EGL and GLESv2, which the plugin now
   requires
3. tcna-packages: roll v3.0 to v3.1.0 (4fec8424).  The camera example
   builds from its own lockfile again

December 29, 2026
1. firebase-cpp-sdk: 14.2.0 to 14.3.0, with firebase_ffi's patches at
   e2e506db (0.2.4 plus a BoringSSL patch removal)
   - eight patches 14.3.0 has upstream go; 0021-0025 come in: a
     Database cache per app with a settable size, pending writes
     restored at start, no crash when the cache will not open, and the
     namespace from ?ns=
   - BoringSSL b8b3e6e, gRPC 1.69's, builds from pregenerated sources;
     go-native goes
2. firebase_ffi apps: follow e2e506db
3. flutterfire and FirebaseUI database examples: firebase_database_ffi
   0.2.2, whose useDatabaseEmulator reaches the emulator.  The
   FlutterFire example keeps persistence on, on Linux too
4. flutter_apps image test: also fails an app that prints a Dart error,
   "flutter: UnimplementedError: ..." and the like, or "Another exception
   was thrown"

December 24, 2026
1. ivi-homescreen and flutter-auto: roll to 3.2.2 (0495cc86), with
   ivi-homescreen-plugins v3.0.8.  The integration test apps follow;
   their pub caches are unchanged
2. tcna-packages: roll v3.0 to 9fbf4120
3. meta-flutter/tests: vendored.  test_egl now allows Dart 3 and
   joins packagegroup-meta-flutter-tests; localization and plugins
   still need Dart 2 and are skipped
4. flutterfire: follow main, 1964f136.  The entry tracked master,
   which stopped at d41e30a8 in July 2024
   - the examples share main's pub workspace and its lockfile; the
     pubspec_overrides files go
   - new: cloud_firestore pipeline, firebase_ai and
     firebase_data_connect examples
   - removed, gone upstream: firebase_dynamic_links,
     firebase_ml_model_downloader and firebase_vertexai examples
   - the firebase_auth example patch goes; main dropped
     flutter_signin_button itself
   - firebase_data_connect example: sqlite3's build hook takes the
     system library instead of downloading a prebuilt

December 23, 2026
1. apps that need a webview are dropped; there is no production-ready
   webview yet
   - the roll skips a vendored app whose dependency graph reaches a
     package named like webview or web_view, and prints the path.
     "allow_webview": true in flutter-apps.json opts a repo out;
     wonderous does
   - googleads-mobile-flutter goes from flutter-apps.json with its 28
     recipes and packagegroup: google_mobile_ads depends on
     webview_flutter
   - flutter/games ads sample, and FirebaseUI's auth, localizations and
     oauth examples and tests app, which reach desktop_webview_window
     through firebase_ui_oauth
   - flutter/packages' webview_flutter and webview_flutter_android
     examples, now in its ignore list until it is vendored
2. flutter/packages: vendored, 45 apps at fb89bf6d
   - 7 recipes removed whose apps are no longer in the repo:
     cross_file, flutter_adaptive_scaffold, flutter_image,
     flutter_markdown, palette_generator and the two old
     google_maps_flutter_ios examples
   - cross_file_web example, google_adsense example and
     shared_preferences_tool removed and ignored: web only, they
     import dart:js_interop
3. flutter/codelabs: roll to 070a4f24, 7 apps
4. packagekit_dart catalog and ffi-plugin-test: pub cache vendored.
   packagekit_dart gets a flutter-apps.json entry with
   "generate_recipes": false, as bluez_native has, so the roll keeps
   its lockfile; its recipe stays hand-written
5. a vendored app's cargo build hooks get their crates through SRC_URI:
   the roll writes <recipe>-crates.inc from each hook's Cargo.lock, and
   flutter-app-native replaces crates-io and each git source with the
   unpacked crates, as cargo vendor does.  The archive route, which ran
   cargo vendor with the network, stays for apps not yet vendored
6. ihs-wl-server-example: pub cache and crates vendored

December 22, 2026
1. third-party apps, batch 3: vendored, tcna-packages on v3.0
   - tflite's live_object_detection_ssd_mobilenet, generative-ai-dart's
     flutter_app, video_player_linux's example and three tcna-packages
     examples take the pub cache through SRC_URI
   - tflite no longer runs melos bootstrap at build time; the roll
     writes its path override as a pubspec_overrides.yaml
   - tcna-packages follows its new v3.0 branch, which tracks
     ivi-homescreen-plugins v3.0: b007a664 on v2.0 to 109b3700
   - three tcna recipes are gone, their examples no longer in the repo:
     flatpak's, filament_scene's, and video_player_linux's single
     example, now split into basic and player
2. gn-fetcher, the cipd fetcher and depot-tools-native removed
   - flutter-engine, dart-sdk, libwebrtc and pdfium take their DEPS
     through SRC_URI with deps-vendor, so nothing on master syncs with
     gclient or runs the cipd client any more
   - lib/gn.py and lib/cipd.py go with them, and so do their addpylib
     lines in layer.conf
   - gn-utils.inc stays; it writes the engine's gn args, not a fetch
3. flutter-apps.json: batch 3's repos marked pubvendor
   - video_player_linux, generative-ai-dart, tcna-packages and
     flutter-tflite lacked the flag, so the next roll would have
     written their recipes without the vendored pub cache
4. flutter/games: vendored
   - the ads, crossword and multiplayer samples and the basic, card
     and endless_runner templates take the pub cache through SRC_URI.
     None ships a lockfile; the roll resolves one against the pinned
     SDK
5. FirebaseUI-Flutter: vendored
   - the auth, database, firestore, localizations, oauth and storage
     examples and the tests app take the pub cache through SRC_URI.
     The repo is a pub workspace, so all seven resolve at its root and
     share one lockfile
6. roll: src_files entries for one app no longer break the rest
   - the repo's other apps got an unterminated SRC_URI string
7. flutterfire: vendored
   - the 17 plugin examples take the pub cache through SRC_URI, one
     fragment and lockfile per app
   - no melos bootstrap at build time; the roll writes the path
     overrides melos would, as a pubspec_overrides.yaml next to each
     recipe
   - the auth example drops flutter_signin_button, which builds with
     no font_awesome_flutter that Flutter 3.50 accepts.  The provider
     buttons draw font_awesome_flutter 11 logos directly

December 21, 2026
1. third-party apps, batch 1: vendored, dart_pdf and geolocator rolled
   - plus_plugins (7 examples), dart_pdf (2), audioplayers and
     geolocator_linux take the pub cache through SRC_URI, one fragment
     and lockfile per app
   - plus_plugins no longer runs melos bootstrap at build time.  The
     roll writes the path overrides melos would, as a
     pubspec_overrides.yaml next to each recipe
   - dart_pdf 277b367d to 78055344, geolocator 137b9d0a to 5eab910b.
     plus_plugins and audioplayers were already at tip
2. third-party apps, batch 2: vendored, four apps removed
   - wonderous, flutter_secure_storage, desktop_window and rive take
     the pub cache through SRC_URI.  wonderous 30ccc36a to 90f5dc37,
     rive 05f78c2a to 6b23853e
   - wonderous no longer needs the network in do_compile; its one git
     dependency is in the fragment now
   - qr, layer_playground and pixel_snap are gone.  Each declares a
     Dart 2 environment, so none resolves against Dart 3, and the roll
     already skipped them; the recipes and empty packagegroups were
     left over
   - ped is gone: its code and flutter_signin_button no longer compile
     against current Flutter, and upstream has not moved since January
     2024
   - wonderous 2.2.4 is gone, a stale copy of 2.2.7
3. ivi-homescreen: plugins v3.0.6 to v3.0.7
   - audioplayers_linux answers setAudioContext; audioplayers 6.8 sends
     it before each sound, and flame_audio games had none
   - the shared GLib loop exits without GLib criticals or a hang
   - video_player_linux: a fakesink run keeps real time
4. firebase_ffi apps: a class, and Firestore builds in Yocto
   - firebase-ffi-app.bbclass carries what any firebase_ffi app needs:
     the hook's user_defines, the Firestore switch, the link check and
     google-services.json.  The firebase_ffi recipes inherit it
   - firebase-cpp-sdk with FIREBASE_WITH_FIRESTORE = "1": do_configure
     gets the network for Firestore's own fetches, finds the Python of
     the virtualenvs it makes, and quadruple_builder.cc gets <cstdlib>
   - the roll applies a recipe's patches to its clone before resolving,
     so a patched pubspec.yaml is what gets vendored, and prints the
     traceback when a repo fails
5. super_dash and I/O Pinball on firebase_ffi
   - super_dash moves to flutter-team-archive/super_dash, the archived
     upstream, and is vendored.  Its patches move it to firebase_ffi
     for Auth and Firestore, FlutterFire 4/6/6, intl 0.20 and
     font_awesome_flutter 11, and pin leap and flame_tiled.  It no
     longer needs the network in do_compile, and FLUTTER_APP_FLAVOR,
     which Flutter now reserves, is no longer defined
   - pinball (flutter-team-archive/pinball) is new.  Patched the same
     way, and moved to flame 1.38 with flame_forge2d 0.19, the last on
     the pure Dart forge2d.  Its pooled sound effects load as assets,
     which they never did off the web.  The hosted game's Firebase
     project is not public, so without a google-services.json it runs
     with the leaderboard offline
6. ihs-vss-location: new, opt-in for ivi-homescreen and flutter-auto
   - toyota-connected/ihs_vss_location: speed and yaw rate from a KUKSA
     databroker as a source for the ivi-homescreen location service.
     Built with cargo, its crates through SRC_URI
   - PACKAGECONFIG vss-location installs it and AGL's kuksa-databroker
     with the shell, and stops the parse without meta-agl-kuksa-val
   - PACKAGECONFIG sim: ihs-vss-location-sim, a simulated car for the
     example, as gpsd and into the databroker
   - ihs-vss-location-example: GNSS alone against GNSS with speed and
     yaw rate through a GNSS outage; pub dependencies through SRC_URI

December 20, 2026
1. ivi-homescreen, flutter-auto: roll v3.0 to v3.2.1, plugins to v3.0
   - 346 commits from bf37d028 to 4bf4842c, releases 3.2.0 and 3.2.1.
     The ihs_shared ABI goes from 1.23 to 1.31, additions only
   - plugins move from the v2.0 branch to v3.0 at d2ee7d13, 128
     commits.  v3.0 contains all of v2.0
   - plugins v3.0 removed the flatpak plugin and sdbus-c++ with it, so
     PACKAGECONFIG[flatpak] and the sd-bus provider dependency (systemd
     or basu) go.  The plugins repo has no submodules left, so it is
     fetched with git rather than gitsm
   - secure_storage links plugin_common now, so it joins the set that
     keeps plugin-common from being disabled
   - LICENSE is the full Apache-2.0 text upstream now, so
     LIC_FILES_CHKSUM moves
   - all three definitions of HOMESCREEN_COMMIT move together
   - new upstream options, the DRM lease manager backend and security
     hardening, default off and have no PACKAGECONFIG yet
2. ivi-homescreen test apps: vendored, and three added
   - the pub cache comes through SRC_URI.  The roll writes the
     fragments to toyota/pubvendor/ from a new ivi-homescreen entry in
     flutter-apps.json, which keeps the recipes hand-written and pins
     the same rev as HOMESCREEN_COMMIT
   - recipes set PUBSPEC_APPNAME before the require, since the
     fragment name is derived from it at parse time
   - new: platform_info_test, pv_bench and examples/cockpit_demo
   - pv_bench loads its platform view producer over FFI.  Upstream
     builds it out of tree against an embedder build; the recipe
     compiles its one source file against ivi-homescreen-shared, GBM
     and libdrm and puts it in the bundle's lib/, where the app looks
     when started from the bundle directory.  It needs a DRM/KMS
     backend and a render node to do anything
3. firebase-cpp-sdk: 13.12.0 to 14.2.0, patches from firebase_ffi
   - the patch set is firebase_ffi's, fetched at the revision the apps
     pin (f6ef2bc8): patches/firebase-cpp-sdk/common/ and linux/ in
     filename order, then patches/<dep>/ on the staged dependencies.
     The recipe carries no patches of its own; its riscv, leveldb,
     BoringSSL and zlib ones moved to firebase_ffi (#166) and riscv,
     leveldb and the zlib pin went upstream as firebase-cpp-sdk #2022,
     #2023 and #2024
   - 14.2.0 replaced libuv and uWebSockets with libcurl WebSockets, so
     both sources go and curl moves from 7.73.0 to 8.23.0.  curl's
     COPYING changed only its copyright year
   - FIREBASE_WITH_FIRESTORE = "1" turns Firestore on here and in the
     firebase_ffi apps.  Not offline: firebase-ios-sdk and its gRPC,
     protobuf and abseil are still fetched during do_configure
4. firebase_ffi apps: roll to f6ef2bc8, vendored, eight examples added
   - the demo and the package examples live in
     third-party/firebase-ffi/ and share firebase-ffi.inc: the hook's
     user_defines, the check that libfirebase_ffi.so has Firebase in
     it, google-services.json and the vendored pub cache
   - a firebase_ffi entry in flutter-apps.json writes the fragments;
     each app keeps its own lockfile
   - FIREBASE_FFI_PRODUCTS comes from each app's pubspec.  firestore is
     dropped unless FIREBASE_WITH_FIRESTORE, and cloud_firestore's
     example is skipped without it
   - packages/firebase_ffi/example is plain Dart, not an app, so it has
     no recipe
   - CI builds the demo and the seven examples with the network off

December 3, 2026
1. gn, cipd, common: the subprocess_setup preexec_fn is gone
   - bitbake f15f5ca8a3b9 removed subprocess_setup.  The whole body was
     one signal.signal(SIGPIPE, SIG_DFL) call, redundant since Popen's
     restore_signals default arrived in Python 3.2
   - lib/gn.py and lib/cipd.py imported it at module level, so master did
     not parse at all against current bitbake and neither fetcher class
     would load
   - master-build only runs on pull requests, so nothing exercised it
     between #1285 merging on November 25 and the bitbake commit landing
     the next day
   - every release branch bitbake still defines subprocess_setup, 2.18
     through 1.46, so the change parses on all five branches

November 15, 2026
1. ivi-homescreen: roll the v3.0 pin to bf37d028
   - 19 commits on from v3.0.0, all drm-kms rotation: --drm-rotation on the
     GPU for the egl and vulkan backends, a refusal when the display or
     backend cannot do the angle, a GL composite and rotation for additional
     outputs, and two wayland-vulkan swapchain lifetime fixes
   - all three definitions of HOMESCREEN_COMMIT move together, so the ten
     integration tests and ihs_shared stay on the embedder being shipped
   - no pubspec or lockfile churn in the gap, and test/integration is
     identical at both ends, so no test recipe is added or dropped
2. ihs-wl-server-example: roll to v0.2.0
   - two releases, not one: the pin was 606abc53, taken for the
     platform-view ABI 1.17 break, and the October 26 roll to v0.1.0 missed
     this recipe because this branch keeps it in
     dynamic-layers/scarthgap-rust-mixin. 36 commits rather than 17
   - v0.1.0 is wp_security_context_v1, sandbox identity for views,
     SANDBOX_APP_ID in the example, and per-axis view scaling with
     sizeOnScreen. v0.2.0 is window reporting and foreign windows
   - PV follows the dart pubspec, 0.1.0+git to 0.2.0+git
   - build.rs still asks for platform-view ABI 1.16 or newer and the v3.0
     roll above leaves it at 1.23, so the two rolls do not interact.
     rust-version is still 1.94.1, which the scarthgap/rust mixin covers
   - upstream pinned flutter/material.dart to 3.47 in the example, which is
     where this branch sits. The declared environment did not move
3. jwinarske-bluez-native-flutter-ble-scanner: roll to 0.3.4
   - 20 commits from the old pin, 0.3.1 plus the SCD41 example, across three
     releases. 0.3.2 and 0.3.3 add the NOTICE file and the LICENSE copyright
     line, profile-specific device connection, the connectProfile UUID
     normalized, and a result on every native exit path. PV is in the
     filename, so the recipe is renamed
   - 0.3.4 builds sdbus-c++ shared and links it dynamically. Until then it
     was static, so LGPL-2.1 object code sat inside libbluez_nc.so, which is
     Apache-2.0, and LGPL section 6 came with it. 432 sdbus symbols were
     defined in that library before and none are now
   - libsdbus-c++.so.2 now installs beside it, which satisfies section 6 by
     the shared-library route. The package still ships the library, so
     LICENSE is Apache-2.0 & LGPL-2.1-only and the submodule's COPYING is
     checksummed. "&" rather than master's "AND": this branch's oe-core
     validates separators against '&|() ', so AND fails license-format
   - the exception beside that COPYING covers header material and preserves
     section 6, so it does not change the license. Checksummed rather than
     named, since no SPDX identifier exists for it
   - PRIVATE_LIBS names both bundled libraries, carried over from the master
     fix rather than waiting for CI to find it again. The class installs
     native assets twice, inside the Flutter bundle and again on the linker
     search path, so one soname registers as two shlib providers and
     do_package fails with "Multiple shlib providers for libsdbus-c++.so.2"
   - only the intra-package dependency is dropped. libsdbus-c++.so.2's own
     NEEDED libsystemd.so.0 still resolves, so the runtime dependency on the
     sd-bus provider is unchanged
   - still built from the submodule, not meta-oe's sdbus-c++: hook libraries
     are built -stdlib=libc++ and that recipe builds against libstdc++, so
     the std::string entry points do not match. meta-oe here is on 2.0.0,
     the same v2 API, so the version is not the obstacle on this branch
   - S stays explicit: the git fetcher unpacks to ${WORKDIR}/git on this
     release, and the LIC_FILES_CHKSUM paths into the submodule follow it
4. roll to Flutter 3.50.0 (#1277)
   - FLUTTER_SDK_TAG 3.47.8 -> 3.50.0, dart-sdk 3.13.7 -> 3.14.0 with the
     recipe renamed and SRCREV fa8c1270, engine 371f7720, and 118 app
     SRCREVs. releases_linux.json, dart-revision.json, engine-revision.json
     and host-sdk.json all move with it
   - staged by .github/workflows/roll.yml, dispatched with branch=scarthgap.
     The roll runs with this branch's own tools/, so LICENSE_OPERATOR is &
     and OVERRIDE_STYLE is new throughout the generated recipes
   - both pub cache fragments regenerated, 171 hosted and 1 git each
   - flutter-sdk-dev-a11y-assessments is dropped. 3.50.0 removed
     dev/a11y_assessments from the SDK tree, so there is no app to generate
   - upstream renamed the pubspec of flutter/samples
     add_to_app/ios_content_resizing/flutter_module to
     flutter_module_content_resizing while keeping the directory. Recipe
     names come from the pubspec, so a new recipe is generated and the
     packagegroup takes it. The two old recipes are left behind,
     unreferenced and on their old SRCREV; master and wrynose carry the same
     three files, so this is the generator's behavior and not new here
   - nine apps skipped with a reason rather than generated to fail later.
     Seven declare a Dart 2.x environment against the pinned 3.14.0, and
     two do not solve: super_dash, where leap wants tiled ^0.10.1 and
     flame_tiled wants ^0.12.0, and tcna-packages/packages/flatpak, on a
     test and matcher conflict
   - the qemuarm app-step guards come off with this roll, item 14 below, so
     the one 32-bit machine builds the apps too
5. flutter-sdk: linux-arm target platform
   - an add here, not a rebase. #1262 landed this on master and wrynose and
     was never ported, so flutter build bundle on this branch had no 32-bit
     target platform at all
   - the file is wrynose's verbatim, which already carries both its 3.50.0
     rebase and the 'linux-arm' entry in the --target-platform allowed list
     in commands/build_bundle.dart, a separate literal that rejects anything
     not in it. So there is no separate allowed-list commit here
   - flutter-app gains arm in FLUTTER_APP_SUPPORTED_ARCHS. 3ad3a09 made the
     app recipes raise SkipRecipe on a 32-bit MACHINE, and that guard is
     separate from what the tool accepts, so without it every app step fails
     with "Nothing PROVIDES" no matter how well the patch works. x86 and
     riscv32 stay skipped: Dart has no ia32 AOT and nothing ships riscv32, so
     gen_snapshot could not produce a libapp.so either way
   - README gains wrynose's 32-bit targets section
   - FILESEXTRAPATHS and a files directory arrive with it, and
     do_patch:append rebuilds flutter_tools.snapshot from the patched
     source. The archive ships an x86-64 app-jit snapshot that shared.sh
     will not rebuild, so without that the patch would not reach the tool
     that ships
   - the do_unpack rebuild stays, guarded on a non-x86-64 host, because the
     config calls there run before do_patch
   - S stays ${WORKDIR}/flutter. UNPACKDIR arrives in styhead and nothing
     defines it on this branch
6. dart-sdk: drop the buildpaths patch, 3.14.0 carries it
   - the backport of dart-review 543800 landed upstream, so applying it to
     already-patched source fails all six hunks
   - no stale comment to drop with it. The INSANE_SKIP commentary master and
     wrynose carried was never on this branch
7. flutter-engine: three stale patches on the 3.50.0 roll
   - 0011-build-Make-SDK-artifacts is byte-identical to the dart-sdk patch
     and dead for the same reason
   - 0002-flutter-third_party-swiftshader-llvm-16.0 is obsolete. The pin
     moved to flutter.googlesource.com/third_party/swiftshader @1be9f836
     and that fork already selects llvm-16.0 for non-fuchsia
   - 0006-fml-fixes-text_input was rebased, not dropped. Hunk 3 anchored on
     a line upstream has since fixed, text_.at(start) to text_.at(end) in
     the delete-range loop, so forcing it would have reinstated the bug
8. dart-sdk, flutter-engine: no dart dynamic modules on 32-bit
   - 3.14.0 refactored the dynamic modules FFI trampoline to carry register
     values in uword. A double does not fit in one on a 32-bit target, so
     runtime_entry.cc fails to compile
   - off for arm and any other 32-bit target, left on elsewhere
9. flutter-engine: append to SRC_URI, do not replace it
   - SRC_URI:libc-musl += appends to the override variable, and when
     the override is active bitbake replaces SRC_URI with it. A musl
     build would get the musl patch and no git url
   - master fixed a riscv64 block of the same shape. That block is not
     here: its unwindlib patch is master-only, since 98ebdf7a builds the
     engine with its own clang on riscv64
   - CI parses and dry-runs musl but never builds it, so nothing caught
     this
10. flutter-sdk: assert the built tool accepts the target platforms
    - FLUTTER_TOOL_TARGET_PLATFORMS lists what the app recipes pass to
      flutter build bundle, and do_unpack now asks the built tool and fails
      if any of them is missing
    - the trailing [\w-] guard matters: linux-arm64 in the tool's own list
      must not answer for linux-arm, which is the bug the check exists for
    - this is why item 5 is not optional on this branch. The list names
      linux-arm, so without the patch the assert fails on every machine
11. firebase-ffi-demo: SRCREV for the 3.50.0 lockfiles
    - the demo's lockfiles were regenerated for 3.50.0 upstream, so the pin
      moves with the roll rather than resolving against 3.47.8
12. firebase-cpp-sdk: backport zlib's _TIME_BITS fix
    - the bundled zlib's gzguts.h undefines _FILE_OFFSET_BITS whenever
      _LARGEFILE64_SOURCE is set, and glibc rejects that pair once
      _TIME_BITS is 64, so the four gz* sources fail on any 32-bit target
    - madler/zlib a566e156, backported rather than the pin moved, since the
      point of supplying these sources is to build the set upstream tests
    - zlib joins the patch_externals dep list for that patch alone
    - the glob stays ${WORKDIR}/$dep-*.patch where master and wrynose use
      ${UNPACKDIR}. UNPACKDIR is undefined here, so it would expand empty,
      the glob would not match, and the loop's own skip would drop the patch
      silently
13. flatpak-minimal-flatpak-dart-flutter-remote-manager: roll to dbfb4429
    - item 14 builds this recipe for a 32-bit target for the first time and
      the old pin does not compile there. glaze_meta.h read a wire length as
      uint64_t and brace-initialized a string_view from it, which narrows on
      a 32-bit host and is ill-formed in a braced init list
    - dbfb4429's parent is exactly the revision pinned here, so this is a one
      commit advance. main has since taken unrelated host launch-env work,
      which is left alone. Only native/include/glaze_meta.h moves, so no
      Dart dependency changes and the vendored pub cache is untouched
    - wrynose does not carry this. Its two recipes moved to
      meta-flatpak-minimal, which patches the same narrowing against the old
      revision. That layer declares LAYERSERIES_COMPAT wrynose blacksail and
      has no scarthgap branch, so this branch keeps both recipes local and
      takes the upstream fix instead. The move is not ported
14. ci: build the app steps on qemuarm
    - eight app steps were conditioned off for the one 32-bit machine
      because flutter build bundle had no linux-arm target platform, so the
      app recipes did not parse there. Item 5 is what changes that
    - all eight go, where master and wrynose keep one. Those branches have a
      Build a dart app step, guarded because a 32-bit arm dart target is
      untested and not what that step is for; this branch has no such step.
      Its extra step, the generated app recipe populate_lic check from #978,
      is guarded for the parse reason alone and goes with the rest
    - the test-runner comment claimed it builds on qemuarm unlike the app
      recipes below it. That is no longer true of any of them
    - #1268 covered scarthgap, kirkstone and dunfell. It now covers
      kirkstone and dunfell

October 26, 2026
1. roll ivi-homescreen v3.0 to v3.0.0
   - v3.0.0 is 05fb91a0, 262 commits on from b7646dc0 and four behind the
     v3.0 branch tip. The tag is annotated, so the pin is the commit it
     dereferences to, not the tag object 944a4720
   - the v3 chain defines HOMESCREEN_COMMIT in three places and all three
     move together: ivi-homescreen-v3.inc, which ivi-homescreen_3.0 and
     flutter-auto_3.0 both require, ivi-homescreen-shared_3.0 and
     ivi-homescreen-test.inc. Rolling only the .inc would leave ihs_shared
     and the nine test recipes fetching a different commit of the same repo
   - the v2.0 recipes keep dd6d9224. v2.0 upstream has not moved
   - PLUGINS_COMMIT and V4L2WC_COMMIT already pinned their branch tips, so
     neither changes

October 25, 2026
1. flutter-sdk: use the build host's own Dart and engine tools (#1233)
   - port from wrynose (#1234). do_unpack ran the release archive's x86-64
     dart on any build host, so an aarch64 host failed with "Exec format
     error"
   - the host dart-sdk, engine artifacts and font-subset are staged through
     SRC_URI from the engine revision the SDK was built from, keyed by
     BUILD_ARCH. do_unpack stays offline
   - conf/include/host-sdk.json is keyed by engine revision and carries both
     3.47.7's and this roll's 3.47.8 at cf636b1dfb81. This branch has no roll
     hook yet, so the roll could not record them; the same file now ships the
     hook, so the next roll here maintains it
2. flutter-sdk: rebuild flutter_tools.snapshot for non-x86-64 hosts (#1236)
   - the archive's flutter_tools.snapshot is an app-jit snapshot built by the
     x86-64 Dart VM. Its stamp is the SDK's git HEAD plus FLUTTER_TOOL_ARGS
     (shared.sh:124), and neither moves here, so shared.sh hands the x64
     snapshot to the host VM and it refuses to load
   - do_unpack rebuilds it with the staged host Dart against the offline
     resolve. Deleting it instead would send shared.sh to pub upgrade and the
     network, which do_unpack must not reach
   - the flutter config calls move after the rebuild, on every host, and so
     now run with PUB_CACHE set to the SDK cache. flutter config does not
     resolve packages, so nothing changes on x86-64 beyond the order
   - from AhmedAdelWafdy7, tested on an aarch64 build host (#1233)

October 24, 2026
1. SECURITY.md: how to report a vulnerability
   - port from wrynose (#1239). This release's oe-core has no test_security, so
     nothing here checks for the file. It ships anyway: a reporter on this
     branch needs the policy as much as one on wrynose
   - GitHub private vulnerability reporting is disabled on the repository, so
     the private route is the maintainer's address
   - SECURITY.md joins check-layer.yml's paths trigger, to keep the five
     copies of that workflow in step

October 22, 2026
1. ci: run yocto-check-layer (#1221)
   - port of #1217 from wrynose, with this branch's pins and stack. On a
     GitHub-hosted runner: it parses and resolves and builds nothing, so it
     does not queue behind the self-hosted matrix
   - stack adds meta-clang and meta-lts-mixins, which master does not need: a
     BBFILES_DYNAMIC key names each one's collection. meta-drm and meta-vulkan
     stay out, nothing under test reaches them in a world build
   - both layers are under test. meta-flutter-apps needed a README, and its
     LAYERDEPENDS gains core alongside flutter-layer
   - the suite gets the distro configuration ci-build.inc builds this layer
     with. nodistro's defaults have no opengl on this release, so
     features_check skipped flutter-engine and world collapsed with nothing
     PROVIDES it; adding features one at a time then hit systemd and
     gnome-shell in turn
   - not gating: the suite errors on any task with [network] = "1" outside
     do_fetch and its allow-list is hardcoded. See #1223 and #1224
   - test_signatures fails on this branch only: capnproto_%.bbappend changes
     meta-oe's capnproto basehash, and 183 signatures with it. Fix is a
     meta-oe backport, which the append already names
   - README.md gains a maintainer line: test_readme wants "maintainer",
     "patch" and an email, and only "patch" was there

October 21, 2026
1. host tools: one deploy path, owned by the layer (#1206)
   - flutter-engine and dart-sdk deploy build-machine tools;
     flutter-engine-sdk and dart-sdk-tools stage them. Both pairs found the
     path by reading DEPLOY_DIR_IMAGE, which the two halves can resolve
     differently: native.bbclass and nativesdk.bbclass set
     MACHINEOVERRIDES = "", so a machine-scoped redirect reaches the producer
     only
   - meta-ti-bsp/conf/layer.conf sets DEPLOY_DIR_IMAGE:ti-soc, which is how
     thorstenl312 hit it (#1197)
   - conf/include/host-tools.inc owns both paths now, derived from DEPLOY_DIR
   - FLUTTER_HOST_TOOLS_LAYOUT in do_deploy[vardeps] and do_install[vardeps]:
     DEPLOY_DIR and sstate-outputdirs are both signature-excluded, so without
     it do_deploy does not re-run and the new directory stays empty
2. ci: build a dart app, not on this branch yet (#1206)
   - dart-example-hello is the only thing that runs dart-sdk-tools'
     do_install, and the resolve list does not reach it. Added on the other
     four branches. Held here: dart-sdk-native does not compile on scarthgap,
     where oe-core's gcc toolchain adds -fcanon-prefix-map to
     DEBUG_PREFIX_MAP and dart's bundled clang rejects it
3. host tools: declare the SDK's libc for the nativesdk packages (#1207)
   - both consumers package binaries linked against the build host's libc and
     declared no RDEPENDS, so QA could not resolve libm.so.6(GLIBC_2.29).
     nativesdk-glibc provides it; INSANE_SKIP would have moved the failure to
     run time
   - not exercised by CI, which builds no nativesdk package

October 18, 2026
1. roll to Flutter 3.47.7 (#1201)
   - FLUTTER_SDK_TAG 3.47.5 -> 3.47.7, the dart, engine and release revision
     files, 121 app SRCREVs, and dart-sdk 3.13.4 -> 3.13.5 with SRCREV at
     the dart 3.13.5 tag
   - rolled by .github/workflows/roll.yml with the branch input added on master
     for this (#1179), so it ran with this branch's own tools/ and generated
     this branch's conventions rather than master's. No LICENSE operator moved
     in either direction, and dart-sdk-tools_git.bb survived, which is what
     #1181 fixed the recipe glob for

October 16, 2026
1. ci: resolve the dart apps (#1186)
   - dart-example-hello and dart-example-pub are the only targets that resolve
     dart-sdk-tools-native, which conf/include/dart-app.inc depends on. A roll
     deleted that recipe on master and the full matrix stayed green: bitbake -p
     parses, and a missing provider only shows up in a taskgraph. bitbake
     dart-sdk does not cover it, the tools recipe being separate and
     native-only, and only a dart app pulls it in
   - added to the existing bitbake -n list in the musl resolve step. Resolved,
     not built, so this costs a dependency resolve and no build time

October 15, 2026
1. roll: pick the dart-sdk recipe by version, not by prefix (#1181)
   - update_dart_recipe globbed dart-sdk*.bb and took element 0 of an unsorted
     list. dart-sdk-tools_git.bb matches that glob, so the 3.47.7 roll copied
     the tools recipe to dart-sdk_3.13.5.bb and deleted it: no provider for the
     dart-sdk-tools-native that conf/include/dart-app.inc depends on, a recipe
     pinning nothing because the tools recipe has no SRCREV line to rewrite,
     and the real dart-sdk_3.13.4.bb left in place
   - matches dart-sdk_<version>.bb, requires exactly one match, and fails when
     the source recipe has no SRCREV to rewrite or the dart tag does not
     resolve. The silent no-op on a missing SRCREV is what let a recipe pinning
     nothing reach a pull request
   - #1176 rolled master to 3.47.7 and the bad recipe set landed there; this
     branch was not rolled

October 14, 2026
1. flutter-app-native: drop -unwindlib=libunwind (#1163)
   - the flag named an unwinder that is not staged. oe-core's libunwind is
     nongnu's, with no plain libunwind.so for -lunwind to resolve, and oe-core's
     libcxx recipe builds LLVM's only for libc-musl. libc++abi exports no
     _Unwind_Resume and libgcc_s exports two, so the flag excluded the only
     unwinder present. Fixes #1119
   - nothing failed before, because a shared library links with the symbol
     unresolved and the embedder supplies it at runtime. Dropping the request
     leaves -unwindlib=platform, which is libgcc_s, a supported pairing with
     compiler-rt builtins and what every hook library here effectively used
     already. firebase_ffi's CFLAGS:remove for the same flag becomes redundant
     and goes with it
   - the DEPENDS on libunwind goes with the flag; nothing here uses that
     library's API. Keeps -rtlib=compiler-rt and -fuse-ld=lld
2. flutter-sdk: ship the config settings, and apply them with one command
   (#1167)
   - do_unpack runs five flutter config calls with XDG_CONFIG_HOME at
     ${WORKDIR}. Config._configPath uses that verbatim, so the file landed at
     ${WORKDIR}/settings, beside ${S}, and do_install copies ${S}/. and nothing
     else. It never shipped, so anyone using the staged SDK had linux-desktop,
     custom-devices and web all disabled and had to repeat the calls by hand.
     Fixes #1107
   - installing the file is not the whole fix, since flutter_tools resolves the
     path from the consumer's own HOME at run time. The recipe ships it as a
     template at ${datadir}/flutter/settings, and flutter-custom-devices gains
     a settings subcommand that merges it into wherever that consumer's file
     lives. Only keys they do not have are added; a value they set is reported
     and kept, --overwrite takes the SDK's instead, the previous file is kept as
     settings.bak, and -n prints without writing
   - also fixes a latent bug in custom_devices_enabled(): it derived the
     settings path as dirname(host_config_path()) + 'settings', which is
     $HOME/settings when the legacy custom_devices dotfile exists, where
     flutter_tools looks for ~/.flutter_settings. Both now go through
     host_settings_path()
3. docs: the layer's position on the shader cache and read-only images
   (#1172)
   - the engine's persistent cache is a runtime write, and the three embedders
     here disagree about where it goes. Nothing said so anywhere, so an
     integrator building a read-only image had to read three sources. Fixes
     #1072
   - two deployments are supported and the doc says so: mount something
     writable over the directory the embedder resolves, or ship a cache warmed
     in advance and let the engine read it. The second works because
     ivi-homescreen and flutter-auto pass is_persistent_cache_read_only when
     the directory is not writable, which is in the b7646dc pin all five
     branches carry
   - written down because they are easy to assume otherwise: flutter-pi points
     the cache at the asset bundle and sets is_persistent_cache_read_only =
     false, so on a read-only image it warns once per store and caches nothing;
     flutter-elinux never sets a path, so there is no cache at all; and
     Impeller's pipeline cache needs ContextVK::Settings::cache_directory,
     which only the Android embedder assigns
   - the warm-cache path is documented with its cost rather than as a recipe:
     the engine writes the cache while the application runs, so capture it from
     a run and install it in a bbappend. No recipe changes

October 13, 2026
1. flutter-clang-toolchain: test the override, not CXX (#1158)
   - the guard read CXX and compared its first word against clang. With ccache
     that word is "ccache", so every recipe requiring the include was skipped.
     Found by FredeHoey in #1155
   - CXX is a string assembled from a wrapper, a prefix, the compiler and its
     flags, so it was never the thing to test. The override is: oe-core's
     classes/toolchain/clang.bbclass sets TCOVERRIDE = "toolchain-clang", which
     lands in OVERRIDES, and meta-clang appends toolchain-${TOOLCHAIN} from
     inside its own class, so on this release it is present exactly when that
     layer is
   - verified both ways here, this being the branch that can show both: with
     meta-clang, ivi-homescreen-shared and flutter-engine resolve with
     TOOLCHAIN=clang; without it, both are skipped with the reason and the
     parse still completes over 3321 recipes with no errors

October 12, 2026
1. ivi-homescreen: take the libc++ include (#1153)
   - a no-op for the output here: clang comes from meta-clang on this branch
     and meta-clang does consume LIBCPLUSPLUS, so these two already built
     against libc++. The include sets the same variable plus
     CXXFLAGS += "-stdlib=libc++", so the flag lands twice, harmlessly, and the
     duplicated TC_CXX_RUNTIME and LIBCPLUSPLUS lines go away. Where wrynose
     and master needed this to fix the runtime, here it stops the ABI contract
     being restated per recipe. See #1124
   - rive-text is left alone: its clang and libc++ come from
     dynamic-layers/clang-layer, not from the recipe, which is the right place
     on a branch where the toolchain is meta-clang's

October 6, 2026
1. flutter-sdk: do not preserve ownership when staging the SDK. cp -a implies
   --preserve=all, and do_install runs under pseudo, so every staged file took
   the build user's uid and do_package could not resolve it against the target
   passwd:
     Path .../usr/share/flutter/sdk is owned by uid 30000, gid 30000, which
     doesn't match any user/group on target
   Mode, links and timestamps are still preserved, so the mtime ordering the
   resolve step depends on (#711) is unchanged. Patch by BoergeSt (#1145)

October 5, 2026
1. remove flutter-desktop.bbclass
   - nothing ever inherited it: no commit in the history adds "inherit
     flutter-desktop", and no file in the layer referenced it
   - it was flutter-app plus cmake-native, ninja-native, compiler-rt and libcxx
     and a clang toolchain switch, none of which could act on anything. The
     build it inherited is "flutter build bundle", which compiles no C++, so
     CMake was never invoked
   - apps with native code use flutter-app-native, which carries the cmake
     wrapper that injects OE's toolchain file and pkg-config settings. A desktop
     app would need that plus FLUTTER_BUILD_ARGS = "linux" and the engine's
     desktop-embeddings PACKAGECONFIG, which is a feature to build rather than a
     class to keep

October 4, 2026
1. one place for the clang toolchain: conf/include/flutter-clang-toolchain.inc
   and conf/include/flutter-clang-libcxx.inc
   - four recipes and classes each set TOOLCHAIN = "clang"; they require an
     include instead. Compiler and standard library are separate includes
     because they are separate decisions
   - the include says so when clang is not there. This release's oe-core does
     not carry clang, so TOOLCHAIN only takes effect with meta-clang present;
     without it the variable is set and ignored, CXX stays gcc, and
     -stdlib=libc++ reaches a compiler with no such option. The guarded recipes
     are now skipped with a reason instead of quietly building with gcc
   - SkipRecipe rather than bb.fatal: a parse-time fatal in a recipe halts the
     whole parse, so a configuration that never builds these would stop working
     over a layer it does not need
   - the dynamic-layers/clang-layer bbappends keep their own TOOLCHAIN and
     LIBCPLUSPLUS. meta-clang is what consumes LIBCPLUSPLUS, so there it works,
     and pointing them at the libcxx include would move dart-sdk, rive-text,
     flutter-auto and ivi-homescreen v2 onto libc++ untested -- that is #1124

October 3, 2026
1. add firebase-cpp-sdk and the firebase_ffi demo app recipes
   - firebase_ffi puts the FlutterFire plugins on Linux over the Firebase C++
     SDK, with the native library coming from its own build hook as a code
     asset rather than an embedder plugin
   - the SDK's desktop build fetches seven dependencies at configure time. Each
     is supplied as a pinned git SRC_URI and staged where the superbuild
     expects it, so nothing is fetched during the build
   - PACKAGECONFIG: auth, database, storage, functions, remote_config and
     app_check. firestore is off
   - compiler-rt and libcxx are meta-clang's here, so the SDK's dependency on
     them lives in a dynamic-layers/clang-layer bbappend rather than the recipe
   - headers install under ${prefix}/src/firebase-cpp-sdk and SYSROOT_DIRS
     carries them, since a build hook resolves the SDK with find_package out of
     the recipe sysroot
   - S is explicit, as everywhere on this branch, since the default
     ${WORKDIR}/${BP} is not where the fetcher unpacks: this one is
     ${WORKDIR}/firebase-cpp-sdk, from the SRC_URI destsuffix
   - the SDK's own sources get <ctime> and <cerrno> forced in, and boringssl's
     err_data.c is generated with Go module mode off -- err_data_generate.go
     imports only the standard library, and module mode reached for
     proxy.golang.org, which CI cannot
   - a project's google-services.json is not ours to ship, so nothing is
     installed unless FIREBASE_GOOGLE_SERVICES_JSON names one. At runtime the
     app takes $GOOGLE_SERVICES_JSON

October 2, 2026
1. ivi-homescreen: the plugin-common set matches the plugins tree. The
   parse-time check for disabling plugin-common was wrong in both directions;
   the set is now read from each plugin's own CMakeLists at PLUGINS_COMMIT

October 1, 2026
1. roll ivi-homescreen v3 to b7646dc and the plugins tree to 19f03e2
   - 82 commits on the v3.0 branch. The shell's CMake option surface is
     unchanged, diffed across the roll
   - the four firebase plugins are gone from the plugins tree and their
     PACKAGECONFIGs with them; gamepads_linux is added, which needs libsdl3
2. roll ihs-wl-server-example to 606abc5 for platform-view ABI 1.17. The v3
   roll claims IhsPvRequirements' reserved byte for preferred_kind; fixed
   upstream in toyota-connected/ihs_wl_server#46

September 30, 2026
1. generate the custom-devices config from the recipe that builds the embedder
   (closes #522)
   - one upstream device object per recipe, written to
     ${datadir}/flutter/custom-devices/<id>.json and packaged in -dev, so
     flutter run -d <device> no longer needs a hand-written custom_devices.json
   - every knob is ?=, so a bbappend can override one without restating the
     object, and nothing is opinionated about the callbacks
   - flutter-custom-devices merges one or all of the shipped configs into the
     developer's custom_devices.json, preserving the entries already there

September 29, 2026
1. pass the native assets mapping that actually exists: flutter_tools writes
   native_assets.json, and do_compile was globbing for native_assets.yaml
2. docs: record the environment the Flutter tooling reads

September 27, 2026
1. flutter-app-native builds cargo hooks (FLUTTER_NATIVE_CARGO = "1"): a cargo
   wrapper beside the cmake one, carrying the OE target, linkers, pkg-config
   and bindgen settings, offline against vendored crates
2. add ihs-wl-server-example: the ihs_wayland_server example, whose build hook
   builds libihs_wl_server.so with cargo into the bundle at the version its
   pubspec pins. CI builds it and fails when that library is not in the package
3. flutter-app-native: force libc++ as the standard library, install
   native-assets libraries where dlopen looks, and copy them with cp -r rather
   than cp -a, which preserved the build user's ownership and failed do_package
   on a uid absent from the target (#870)
4. flutter-app: let pub resolve from a workspace root -- an application that is
   a pub workspace member could not be built at all -- and key the pub cache
   skip on the source and the build tree, so do_archive_pub_cache stops doing
   nothing when SRCREV moves (#653)
5. common: restore pubspec.lock from the pub cache archive, and accept a
   workspace root in the guard. The archive is shared between machines and the
   lockfile is not, so only the first machine to build got one

September 26, 2026
1. add ihs-wl-server, the embedded Wayland server. Rolled to 7f76ba9 for the
   32-bit ARM build and single-pixel buffers, then c3c2ecc for an ABI check
   that does not need rustfmt -- a Yocto build has none
2. flutter-sdk: fetch the pub cache declaratively and unpack it with no network
3. roll ivi-homescreen v3.0 to 3d7a9671 for platform-view ABI 1.16

September 25, 2026
1. flutter-engine: drop the unittests PACKAGECONFIG. It cannot configure in a
   cross build, so the -test package it feeds has never been produced
2. gn: take the DEPS patch commit's dates from upstream rather than the clock

September 24, 2026
1. add dart-app: standalone Dart executables for the target (closes #428). Two
   steps, because nothing in the SDK cross-compiles in one -- the AOT kernel on
   the build machine with gen_kernel_aot out of dart-sdk-native, then the target
   snapshot
2. add dart-app-pub: pub dependencies for Dart apps, arriving through a
   pubvendor fragment, so every package comes via SRC_URI with a checksum
   bitbake verifies and pub resolves against the staged cache offline

September 23, 2026
1. dart-sdk deploys and stages the cross gen_snapshot, which the dart-sdk build
   produces and threw away

September 20, 2026
1. flutter-engine: stop suppressing buildpaths on the -test package

September 19, 2026
1. roll Flutter SDK to 3.47.5 (Dart 3.13.4)
2. flutter-engine: split the host tools into their own recipe, and keep them out
   of the target package. They were installed into it and reached apps through
   the target sysroot, which is why uninative never relocated them -- its hook
   skips target recipes, so sstate built on a newer glibc was unusable on an
   older host. They link against the build host's glibc, so a matching
   architecture says nothing about whether the image can run them
3. flutter-engine: stage the engine SDK unzipped. In the zip nothing could see
   inside it: not sstate, not the buildpaths or reproducibility checks, and not
   uninative

September 18, 2026
1. flutter-engine: do not treat warnings as errors. The engine builds its host
   side with the clang in its own tree, which probes the build host for a GCC
   installation to locate libstdc++ headers the build never uses
2. maintainers: add the file, which this branch did not have, with the
   linux.com address I sign off with

September 17, 2026
1. pdfium: give gn a native toolchain. On x86 targets pdfium builds its own nasm
   and ran it on libjpeg_turbo's SIMD sources, having built it for the target
2. pdfium: install icudtl.dat only with v8. Nothing loads ICU data unless V8 is
   initialized, so this saves about 10 MB in the default configuration. Patch by
   Harry Bock (fixes #991)
3. tools: check the layer for the defects that keep shipping -- an unwired patch,
   an ineffective destsuffix, a dangling packagegroup, British spelling -- and
   fail when common.py disagrees with the branch. OVERRIDE_STYLE and
   LICENSE_OPERATOR are each correct on one branch and a regression on another
4. roll: emit packagegroup entries in a stable order

September 16, 2026
1. ci: parse and resolve the layer for musl. flutter-engine, dart-sdk and pdfium
   all carry libc-musl overrides and nothing ever read them

September 15, 2026
1. restore S on generated app recipes. The git fetcher unpacks to ${WORKDIR}/git
   here and the default S is ${WORKDIR}/${BP}; BB_GIT_DEFAULT_DESTSUFFIX lines
   them up from styhead on only. The generator ported from wrynose never wrote
   S, so the 3.47.2 roll dropped it from 149 app recipes and do_populate_lic
   could not find LICENSE
2. pdfium: pass the distro toolchain flags to gn, so libpdfium.so stops tripping
   the 32bit-time QA check on arm

September 14, 2026
1. roll Flutter SDK to 3.47.4 (Dart 3.13.3)

September 9, 2026
1. flutter-sdk: drop the dead material fonts fetch. destsuffix is implemented by
   the git, hg, npm and npmsw fetchers; wget inherits the generic unpack, which
   honors subdir alone and silently ignores an unknown parameter

September 8, 2026
1. flutter-elinux: migrate off the sony upstream. None of the four embedders
   compiled: the pinned source uses uint8_t in the client_wrapper headers
   without including <cstdint>. S is kept for this release's fetcher layout
2. flutter-engine: give consumers a package name to depend on (fixes #887)
3. dart: stop baking the builder's path into the snapshots. Backport of dart
   CL 543800
4. tools: drop the sourcya-playx-3d-scene patches

September 7, 2026
1. roll Flutter SDK to 3.47.2 (Dart 3.13.2)
2. port the SDK app machinery from wrynose: conf/include/flutter-sdk-app.inc,
   pub-cache.bbclass for the offline resolve, and the 14 app recipes the roll
   generates from flutter/flutter at the pinned release hash. CI builds two of
   them, offline
3. flutter-sdk: relativize and stamp the staged package configs. pub records
   rootUri absolutely, so every package_config.json in the SDK named its
   dependencies under TMPDIR, and the first run that built an SDK app hung both
   for the full 600s
4. port the test-runner recipe from wrynose (toyota-connected/test_runner), with
   S set for this release's fetcher layout
5. capnproto: do not export the tool binaries for target. test-runner's
   find_package(CapnProto REQUIRED) failed against the target sysroot, on a
   targets file referencing files that are not there

September 6, 2026
1. tools: port the roll tooling from wrynose, and build this branch per pull
   request

August 30, 2026
1. drop the dead buildpaths skips on the v3 -dbg packages. A -dbg package holds
   split debug info and DEBUG_PREFIX_MAP is in TARGET_CFLAGS by default, so the
   build directory is rewritten out of DWARF before packaging

August 29, 2026
1. keep TMPDIR out of the AOT image, which every release libapp.so of an app
   with plugins was carrying, and record why buildpaths QA is not skipped for
   app packages

August 28, 2026
1. run the frontend server snapshot that matches the host. Building on an arm64
   host failed before compiling anything, on an architecture mismatch loading
   the VM isolate snapshot
2. replace the rights reservation with an SPDX identifier, and emit SPDX headers
   from the generators (#283)

August 27, 2026
1. declare clang-native as the provider of lld-native. meta-clang has no
   separate lld recipe -- lld is built inside clang, so ld.lld arrives with
   clang-native -- and all three FFI applications failed at dependency
   resolution without it
2. roll ivi-homescreen v3 to 131cbc37, and build the integration tests and the
   FFI apps in CI
3. ci: clean after an interrupted run rather than before every build, and keep
   the trees that fit
4. common: report the output of a failed command. run_command logged it with
   bb.note(), which reaches only log.do_* on the builder

August 24, 2026
1. set S explicitly for the git- and gitsm-fetched recipes, and for the
   integration-test include. The git fetcher unpacks to ${WORKDIR}/git on this
   release while the default S is ${WORKDIR}/${BP}, so a build dependency failed
   with a source directory that does not exist and LIC_FILES_CHKSUM pointing at
   an invalid file
2. join license names with "&" rather than AND, which is this release's syntax,
   and name DejaVu's license BitstreamVera as this release's common-licenses
   spells it -- a license expression naming a file that is not there fails
   license-no-generic, which is an error rather than a warning
3. use WORKDIR where master uses UNPACKDIR: file:// entries unpack straight into
   WORKDIR before styhead
4. clone meta-clang in CI so dart-sdk gets its clang toolchain, and keep the
   clang toolchain dependencies in the clang dynamic layer, where a recipe that
   cannot satisfy them without the layer does not stop parsing
5. build the engine with its own clang on riscv64 too, which otherwise died on
   every Skia and fml object over an unknown warning option
6. pass --no-pub when do_compile has no network

August 23, 2026
1. add recipes for the ivi-homescreen v3.0 integration tests: ten Flutter
   applications, each driving one embedder subsystem through its platform
   channels, sharing ivi-homescreen-test.inc
2. license: fix the QA warnings and check declarations against source
3. flutter-app: let pub resolve from a workspace root, and skip app recipes on
   32-bit targets -- flutter build bundle accepts only 64-bit Linux target
   platforms
4. gn-fetcher: keep build output out of the cached tarball, since the sync
   directory is also the build directory, and key the fetch on the gclient
   config so a retry is usable
5. flutter-engine: resolve host fontconfig from fontconfig-native, scope the ABI
   gate's unwinder rule to the bundled clang, and fold the JDK gate into
   upstream's DEPS condition
6. dart-sdk: drop the gn.py options removed in 3.13.1
7. ci: build this branch on demand on its own tree, clone openembedded-core,
   bitbake and meta-yocto from GitHub, and remove the superseded
   per-pull-request workflows

August 19, 2026
1. roll Flutter SDK to 3.47.1 (Dart 3.13.1)
   - dart-sdk recipe 3.10.1 -> 3.13.1
   - unblocks packages requiring hooks ^2.1.0, which needs meta >= 1.19.0 and
     could not resolve against 3.38.3
2. add ivi-homescreen v3.0 and flutter-auto v3.0, sharing ivi-homescreen-v3.inc
   (plugins track the plugins repo v2.0 branch, which has no v3.0)
   - backends are no longer mutually exclusive: wayland-egl, wayland-vulkan,
     wayland-leased-drm, drm-kms-egl, drm-kms-vulkan, software, headless-egl,
     headless-vulkan may all be built in and are selected at runtime
   - new options: compositor, hud, compositor-dmabuf-export, vulkan-validation,
     drm-kms-vulkan-probe, software sinks and input seat, client-simple-shell,
     accessibility, mcp, accesskit, osgi, fuzzers, sanitize-thread/-memory/
     -undefined, unit-tests, integration-tests, docs, lto, static-link,
     plugin-common, firebase_core, video-player-pigeon-regen, camera-pipewire
   - Wayland dependencies moved onto the Wayland backends; a DRM/KMS, software
     or headless build no longer requires the wayland distro feature. The
     leased-DRM backend deliberately omits wayland-protocols: it has no
     wl_surface and reads nothing from the package
   - parse-time consistency matrix rejects the option combinations upstream
     CMake rejects, and warns on options that would otherwise silently do
     nothing
   - the plugins tree and the v4l2-webrtc-codec encoder sources are fetched only
     when built, so disable-plugins means no plugins clone and no sd-bus
     dependency
   - the always-on common plugin vendors sdbus-c++, which needs an sd-bus
     implementation at configure time: systemd where the distro has it, else
     basu
   - crash handler DSN now comes from the SENTRY_DSN environment variable;
     CRASH_HANDLER_DSN removed, CRASHPAD_RUNTIME_PATH added
   - filament-view dropped; the plugins repo no longer carries it
   - plugins/webrtc is deliberately not exposed: it links libwebrtc's C++ API
     into the embedder and its vendored flutter-webrtc copy has drifted
3. add ivi-homescreen-shared recipe
   - builds the shared/ subtree standalone, so libihs_shared has a single owner
     and ivi-homescreen and flutter-auto can be installed side by side
   - consumers can depend on the C-ABI library alone instead of pulling in a
     whole embedder
4. add wayland-cxx-scanner recipe; ivi-homescreen v3 generates its Wayland
   bindings with a build-host run of the scanner (wayland-cxx-scanner-native)
5. add flutter-app-native.bbclass for Flutter apps whose Dart packages carry a
   native-assets build hook driving CMake. The hook runs inside flutter build
   and cannot see the OE cross environment, so the class puts a cmake wrapper on
   PATH that injects the toolchain file and pkg-config settings, then installs
   the resulting libraries into the app bundle. FLUTTER_NATIVE_VERBOSE surfaces
   the hook output, which the native-assets builder otherwise swallows
6. add app recipes: bluez_native flutter_ble_scanner, flatpak_dart
   flutter_remote_manager, packagekit_dart packagekit_catalog. Repoint
   appstream_dart flathub_catalog at flatpak-minimal and move it onto the new
   class, replacing its hand-rolled cmake and flutter-app hybrid
7. restore and update the libwebrtc recipe
   - webrtc pinned to the revision the local build tree uses, libwebrtc to main
   - absorbs the v4l2-webrtc-codec hardware decoder as a gn source_set
   - audio backends and X11 follow DISTRO_FEATURES rather than being hardcoded;
     when both wayland and x11 are present, the pipewire path wins and the libX*
     dependencies are dropped
   - desktop capture is optional but requires pipewire: it adds virtual methods
     to the public interfaces, so a consumer built without RTC_DESKTOP_DEVICE
     gets a mismatched vtable
   - stamp a versioned DT_SONAME so consumers record libwebrtc.so.144 and are
     satisfied by the runtime package alone
8. flutter-engine updates for 3.47.1
   - drop patches upstream absorbed or superseded: impeller virtual specifier,
     abseil-cpp and googletest warning fixes, and the two libc++ musl patches
     now covered by -D_LIBCPP_HAS_MUSL_LIBC
   - musl: add -DFLATBUFFERS_LOCALE_INDEPENDENT=0, and widen the swiftshader
     config fix to cover llvm-subzero and HAVE_MALLINFO2/HAVE_BACKTRACE/
     HAVE_EXECINFO_H
   - pass --no-default-linux-sysroot: flutter/tools/gn now forces
     use_default_linux_sysroot true, so editing sysroot.gni no longer works
   - pass dart_include_wasm_opt=false, which upstream applies only to host
     builds; without it the wasm-opt link fails on duplicate libc++abi symbols
   - depend on libx11 and libxcb where the distro has x11, and match the
     vulkan_headers.gni assignment however it is spelled
   - split the runtime modes into their own packages so an image carries only
     the mode it runs; flutter-engine stays as a metapackage that pulls the
     modes that were built
   - add an ABI interop gate over libflutter_engine.so: no dynamically linked
     C++ runtime, libc matching the target, a static unwinder, no exported or
     undefined C++ symbols. This is what makes a clang-built engine safe to drop
     into a GCC or musl userland
9. layer compatibility updated to blacksail

March 14, 2025
1. roll ivi-homescreen/flutter-auto
   -Remove FPS overlay
    Resolves long standing NXP weston protocol errror
    Better to use weston debug feature that prints FPS of all surfaces
   -Cursor Disable - using nullptr instead of surface

Feb 10, 2025
1. roll ivi-homescreen/flutter-auto
2. roll Flutter SDK - 3.27.4

Jan 17, 2025
1. roll ivi-homescreen/flutter-auto

Dec 20, 2024
1. remove comp-surf-pbr
2. remove rive-taffy-ffi
3. update libwebrtc to mux x11/wayland support
4. pdfium x64 builds. Added to x64 CI
5. add rive-text and sentry to CI

Dec 19, 2024
1. rebase main from scarthgap
2. Update copyright range, upstream patch status, typo

Dec 18, 2024
1. roll ivi-homescreen-plugins; filament view wayland protocol error fix

Dec 17, 2024
1. roll ivi-homescreen + plugins
2. roll flutter-auto + plugins
3. Flutter SDK 3.27.1

Nov 4, 2024
1. libwebrtc
2. roll depot_tools
3. create VPYTHON_VIRTUALENV_ROOT directory in gn fetcher
4. roll pdfium to chromium/6694

Nov 1, 2024
1. remove libcamera dynamic layer. Removes requirement for meta-multimedia
2. remove camera and webview_flutter_view from default PACKAGECONFIG

Oct 17, 2024
1. Sony: roll + conditional libuv support
2. Sony: flutter-external-texture-plugin: patch added

Oct 16, 2024
1. flutter-engine: musl cleanup

Oct 15, 2024
1. aarch64 - freetype2 depend
2. Flutter 3.24.3
3. Dart SDK 3.5.3
4. Roll meta-flutter-apps

Oct 14, 2024
1. enable flutter-engine build without wayland
2. build with musl libc

Oct 3, 2024
1. retain partial sync on fetch error

Sep 28, 2024
1. Do not copy parent directories in archive_pub

Sep 10, 2024
1. fix for pub git fetching from secure repos

Sep 9, 2024
1. unique archive name using md5 of app root (directory)
2. APP_CONFIG variable.  Installs string value as config.toml to bundle root.

Sep 8, 2024
1. Flutter SDK 3.24.2
2. dart SDK 3.5.2
3. ivi-homescreen/flutter-auto - rive-text plugin

Sep 6, 2024
1. Update ivi-homescreen-plugins for ivi-homescreen and flutter-auto
2. rive-text 0.4.11

Sep 3, 2024
1. Backout pubspec archiver
2. enforce lockfile
3. roll meta-flutter-apps
4. use PUBSPEC_IGNORE_LOCKFILE="1" as default for all rolled recipes
5. Add flutter sdk apps
6. revise flutter-sdk-native caching
7. roll ivi-homescreen/flutter-auto; filament-view updates

Aug 20, 2024
1. flutter-engine GPU symbol export patch
2. ivi-homescreen/flutter-auto set logging level to debug if !NDEBUG
3. Flutter SDK 3.24.1

Aug 16, 2024
1. ivi-homescreen EGL backend alpha transparency fix
2. env cleanup in common.inc
3. do_restore_pub_cache add --enforce-lockfile
4. improve concurrent archive fetch

Aug 15, 2024
1. add layer dependencies
2. file locking for DL_DIR write files

Aug 14, 2024
1. missing include python3-dir to common.inc

Aug 13. 2024
1. caching pub fetcher v1
2. auto-roll apps; known build breaks on gallery and super-dash

Aug 12, 2024
1. pubspec tool supports hosted and git sources

Aug 11, 2024
1. pubspec.py tool
   Enable pre-populating DL_DIR via generic options
   Walk folder specified by --input
   Restore step if --restore used
2. tools folder linter updates
3. roll recipes

Aug 10, 2024
1. pubspec.py tool
   pub cache package archiver functional unit test

Aug 9, 2024
1. flutter app build update - unique to 3.24.0
2. added missing app_root definitions in common.inc
3. tools/roll_meta_flutter.py - add support for `compiler_requires_network` key
4. remove non-building apps
5. ivi-homescreen/flutter-auto WDT phase I
6. remove pdf from ivi-homescreen default package config; due to riscv64
7. ivi-homescreen - add missing comma in build flags for pdf packageconfig
8. flutter aot generation version agnostic

Aug 8, 2024
1. add channel option to roll_meta_flutter.py
2. roll_meta_flutter.py now updates dart-sdk recipe

Aug 7, 2024
1. Flutter SDK 3.24.0
2. Dart SDK 3.5.0
3. Roll flutter-pi

Aug 6, 2024
1. flutter-engine
   - riscv64 support - requires clang-layer or will be ignored
   - uses external clang toolchain if clang-layer present
   - link everything with ldd.  Required for RISC-V
   - Vulkan DRM support via dynamic "vulkan_header" config
   - only check for x11 package if x11 is in DISTRO_FEATURES
   - do_install refactor
   - shared module .debug files install to -dbg package
2. flutter-auto/homescreen
   - vulkan-headers submodule

Aug 4, 2024
1. Dart SDK 3.4.4

Aug 1, 2024
1. Roll to Flutter SDK 3.22.3
2. ivi-homescreen/flutter-auto v2 Notify Display Update support

Jul 30, 2024
1. ivi-homescreen/flutter-auto v2 fix bad_optional_access

Jul 29, 2024
1. Roll ivi-homescreen v2 and flutter-auto v2

Jul 9, 2024
1. Discord Server

Jul 4, 2024
1. flutter-engine patch/patch rework for 3.22.2
2. remove unused patches from tools
3. set BBFILE_PRIORITY_meta-flutter correctly

Jul 3, 2024
1. roll_meta_flutter.py tool. See tools/README.md
2. correct ivi-homescreen executable name to `homescreen`

June 28, 2024
1. v2 - restore app_on_output callback assignment for AGL client
2. v2 - change ENABLE_AGL_CLIENT to ENABLE_AGL_SHELL_CLIENT

June 27, 2024
1. v2 - update package config flags
2. v2 - remove install of libwayland-gen.a from waypp
3. v2 - remove use of `find_package(OpenGL` in waypp.

June 26, 2024
1. Roll v2 - waypp/libliftoff + examples, plugin updates
2. v2 - remove file-selector from package cfg default as it depends on meta-gnome
3. v2 - add package config flag for v2 examples (waypp+libliftoff)

May 20, 2024
1. Roll v2 - cleanup plugin_common

May 18, 2024
1. Roll v2 - Separates plugin_common to plugin_common_curl and plugin_common_glib

May 17, 2024
1. v2 enable disabling optional plugins

May 15, 2024
1. ivi-homescreen/flutter-auto v2

May 13, 2024
1. Update Pubspec Lockfile Handling
2. resolve PUB_CACHE_ARCHIVE fails for local sources
3. Version ivi-homescreen to v1.0
4. Version flutter-auto to v1.0
5. Update flutter-auto repo and commit to match ivi-homescreen v1.6. flutter-auto recipes now uses EXE_OUTPUT_NAME=flutter-auto
7. Move archive pubspec after patch, before configure


Apr 22, 2024
1. Add runtime recommendation for liberation-fonts to flutter-pi
2. common.inc -> change sys.exit occurence to bb.fatal

Apr 13, 2024
1. Set `VPYTHON_VIRTUALENV_ROOT` to ${WORKDIR}/vpython

Apr 2, 2024
1. rive-text LTO build option.  Resolves 32-bit build issue.
2. pdfium. Remove skia from default PACKAGECONFIG.
3. dart-sdk. Resolves 32-bit build issue.

March 29, 2024
1. roll flutter-rust-bridge example
2. improve flutter app build error handling

Mar 27, 2024
1. sentry-native RISC-V
2. trim layers compatibility
3. add compatibility for deprecated layer names: meta-flutter and meta-flutter-apps

Mar 26, 2024
1. flutter-app build use glob to resolve paths with asterisk

Mar 22, 2024
1. flutter-engine: Resolve tmp path warning
2. pdfium: Resolve tmp path warning
3. membrane-example: remove
4. flutter-rust-bridge rust library: Resolve tmp path warning
5. dart-sdk: Resolve tmp path warning

Mar 21, 2024
1. Add PV value to flutter-engine and flutter-sdk
2. Delete pubspec.lock file

Mar 20, 2024
1. Rename logical layer names to xxx-layer
2. Add LAYERRECOMMENDS to both meta-flutter and meta-flutter-apps

Mar 18, 2024
1. flutter-engine: default desktop-embedding off
2. flutter-engine: remove gtk dep if unit-tests disabled
3. flutter-engine: enable RISC-V building

Mar 12, 2024
1. Rive 0.8.4
2. packagegroup-flutter-sdk-deps
3. Updated README for steps to use flutter SDK on target

Mar 11, 2024
1. Flutter 3.19.3
2. Move native recipes out of meta-flutter-apps
3. Update comp-surf-pbr
4. make revenue cat recipe name lowercase

Mar 9, 2024
1. nanbield scarthgap
2. flutter_rust_bridge example_gallery app

Mar 7, 2024
1. Strip x86_64 executables in flutter-engine-sdk package

Mar 4, 2024
1. Add lib prefix to rive_text.so

Feb 28, 2024
1. add Rive native recipes
2. create meta-flutter-apps layer and moved app related recipes here
3. flutter 3.19.2

Feb 22, 2024
1. add gemini flutter app example
2. super_dash + filament app are now auto-generated with roll_meta_flutter.py.
3. Document auto roll process

Feb 21, 2024
1. flutter 3.19.1
2. roll flutter apps
   updates flutter apps using latest roll_meta_flutter.py (workspace_automation).
3. fixes `BSD3-Clause` issue.
4. Add additional RDEPENDS to flutter-sdk.

Feb 15, 2024
1. flutter 3.19.0
2. dart-sdk 3.3.0
3. flutter-engine-sdk - copy everything from exe.unstripped

Feb 10, 2024
1. roll sentry-native to 0.7.0.  Resolves QA step break

Feb 9, 2024
1. flutter-engine arm64 host build
2. roll ivi-homescreen
  - DLT log fix
  - CMP0148 policy
3. pdf demo RDEPENDS
4. default EGL backend for ivi-homescreen + flutter-auto.
  Works around BSP issues incorrectly adding vulkan to DISTRO_FEATURES.

Feb 7, 2024
1. PDFium support all archs, default skia backend on (faster)
2. Move flutter package file selector example to dynamic-layer due to RDEPENDS

Feb 6, 2024
1. dart-sdk 3.2.6
2. dart-sdk gcc recipe
3. Update gn fetcher "name".  Pass `gn_name` parameter instead of `name`.
   Prevents any conflicts with `name` and it's use.
4. Split flutter-engine, and dart-sdk between do_configure and do_compile.   
5. Correct Feb 4 CHANGELOG.md entry
6. pdfium 123.0.6281.0
7. roll flutter-apps
8. add flutter-app dart_pdf recipes

Feb 5, 2024
1. Unable to find `curl` fix.
   `occasional` flutter-sdk-native build failures on clean source tree.
   Initial issue may be related to host machine HW thread count.  Not reproducible
   on 32+ HW threads.

Feb 4, 2024
1. Improved recipe names

Feb 3, 2024
1. 1st manual autoroll using workspace automation `roll_meta_flutter.py`.  Total 108 flutter apps
2. remove filtering of dart_plugin_registrant.dart.  Fixes build break
3. FLUTTER_APPLICATION_INSTALL_SUFFIX.  No change in install path behavior.  Allows overriding install path suffix.
4. Flutter Community plus_plugins

Feb 1, 2024
1. Defaults FLUTTER_APPLICATION_INSTALL_PREFIX to "${datadir}/flutter". Remove reference from all app recipes.
2. Allow overriding FLUTTER_APPLICATION_INSTALL_PREFIX.  In support of user home path install.
3. Introduce FLUTTER_ENGINE_INSTALL_PREFIX.  This allows overriding the flutter engine install prefix.

Jan 31, 2024
1. Remove bbappend for ghost recipe.  Not released yet.
2. Flutter 3.16.9

Jan 24, 2024
1. Add http(s)_proxy export to depot_tools

Jan 22, 2024
1. Fix debug builds for apps

Jan 19, 2024
1. Add `FLUTTER_SDK_TAG` to pub-cache archive filename.  When updating SDK version this will update pub-cache correctly now network is disabled for compile.
2. Move flutter-packages-example-file-selector_git.bb to dynamic-layers/gnome-layer/recipes-graphics/flutter-apps/ since it has a runtime dependency on meta-gnome.

Jan 17, 2024

1. Update packagegroups
2. Update CI
3. baseflow-geolocator runtime dep.  Note this needs DBUS access configuration.
4. Note this layer has optional dependencies on https://github.com/jwinarske/meta-vulkan
   - filament-vk
   - swiftshader
5. Fltuter 3.16.7

Jan 16, 2024

1. Offline build support. If you have already ran do_archive_pub_cache on a flutter recipe, you can now build it without a network connection.

  Note: if you have pub-cache archive files populated in the DL_DIR it will skip the network fetch.

2. remove all ${AUTOREV} references.
3. remove do_compile[network] = "1" from flutter-app template.
* requires app recipes to add as needed.
4. set pub cache offline after a flutter clean.
5. flutter-sdk-native
  - remove deletion of ${S}/bin/cache/pkg/sky_engine/ and ${S}/bin/cache/artifacts/*
    most likely will require update for SDK
  - update to append to do_unpack
6. flutter-app template do_cleanall will remove pub cache archive from DL_DIR
7. create the app pub-cache from the flutter-sdk pub-cache
8. remove unused var FLUTTER_PUB_CMD
9. update pub cache archive name to include ${PN}
10. include the desktop embedder (GTK) library in flutter-engine by default

Jan 15, 2024
1. firebase-cpp-sdk
2. patches to enable firebase on various apps

Jan 4, 2024
1. Support building Flutter Web apps
2. Remove Rust workaround for macro_proc2 (prevents build error)
3. disable engine unit tests (improves build time)
4. Move --obfuscate to a variable that can be overriden
5. 3.16.5

Nov 9, 2023
1. Replace pyyaml use with re to avoid mixing host and Yocto -native
   Python bits.
2. Changed a couple of pubspec.yaml name errors to bb.fatal to stop
   build immediately, as do_compile will fail.

Nov 8, 2023
1. Update engine_sdk.zip contents to enable impeller 3d aot generation from host
2. Support unpotimized builds with IsCreationCurrentThreadCurrent patch
  https://github.com/flutter/flutter/issues/129533
  https://github.com/flutter/flutter/issues/135345

Nov 6, 2023
1. Use pyyaml from Yocto build not from system

Nov 4, 2023
1. Dart AOT plugin registration is working in all tested cases.
  This is confirmed on 3.13.9 using the --source flag during
  kernel snapshot creation.  The scenario where some apps were 
  correctly calling _PluginRegistrant.register and not others,
  was resolved by setting the --obfuscate flag for the gen_snapshot
  invocation.  This is now enabled by default for release/profile builds.

Nov 2, 2023
1. Includes dart_plugin_registrant.dart file in AOT
  https://github.com/meta-flutter/meta-flutter/issues/115
2. filter dart_plugin_registrant.dart against unused platforms.
3. path_provider is dependent on xdg-user-dirs if you want official xdg directories,
  otherwise methods return home path.  For apps that are dependent on xdg-user-dirs
  add xdg-user-dirs to your RDEPENDS, and run `xdg-user-dirs-update`
  on birthday boot from user that runs homescreen/flutter-auto.
4. ivi-homescreen/flutter-auto known working apps included in meta-flutter:
  * flutter_markdown_example
  * google_maps_flutter_example
    runs - not plumbed into proprietary module
  * path_provider_example
    run xdg-user-dirs-update same user as the homescreen/flutter-auto runs as
  * animated_background_example
  * gallery
  * go_router_examples
  * google_sign_in_example
  * extension_google_sign_in_example
  * shared_preferences_example
  * file_selector_example
    runs, and zenity starts
    works on desktop homescreen/flutter-auto
    For AGL app activation code needed
  * url_launcher_example
    url launch works, webview launch/close not wired in
    For AGL app activation code needed
  * camera_example
    runs, does not talk to flutter-auto
  * wonders
    does not display anything
    shared_preference plugin issue - needs investigation
    appears to be pigeon related
  * in_app_purchase_example
    does not display anything
    appears to be pigeon related 
  * video_player_example
    runs, does not talk to homescreen/flutter-auto.  Needs update to work with pigeon
  

March 17, 2023
* APP_GEN_SNAPSHOT_FLAGS - allows setting gen_snapshot flags like `--no-use-integer-division`
* FLUTTER_APP_RUNTIME_MODES - allows setting runtime mode per app.  Deprecates use of FLUTTER_APP_SKIP_DEBUG_INSTALL.
* APP_AOT_EXTRA_DART_DEFINES - allows setting Dart defines for AOT builds
* Local version patch override. allows overriding patch set applied.  Could also be in bbappend.

March 5, 2023
* 3.7.6 support introduced
* Toyota OSS 0223
* local resolution of Flutter SDK and Engine Versions - LTS

Dec 26, 2022

* dart-sdk added - building/linking with the Yocto Clang toolchain.
* Package Groups added - flutter-agl-apps, flutter-test-apps
* Container Image added - app-container-image, app-container-image-flutter-auto
* Breaking Changes

  Removed BBCLASS implementation for -runtimedebug, -runtimeprofile, -runtimerelease
  Removed FLUTTER_RUNTIME
  Flutter Engine runtime variants are now built based on PACKAGECONFIG values: debug, profile, release, jit_release.  The default is release.
  To add additional runtime variants in addition to `release` use this pattern in local.conf:
      `PACKAGECONFIG:append:pn-flutter-engine = " profile debug"`
  flutter-app.bbclass installs app for each engine build available in the target sysroot.
  By default Flutter Apps are not installed for runtime=debug.  This can be overriden in local.conf using `FLUTTER_APP_SKIP_DEBUG_INSTALL = "false"`.

* Breaking Change
  
  Suffix for flutter runtime types has been changed to better define it.  Less confusing. 

  -runtimerelease (was -release)
  -runtimeprofile (was -profile)
  -runtimedebug (was -debug)

* FLUTTER_CHANNEL support has been deprecated

* FLUTTER_SDK_TAG - New approach.  Allows locking SDK and Engine to specific commit hash.
  Valid values for FLUTTER_SDK_TAG are here:  https://github.com/flutter/flutter/tags
  
* Flutter Engine Commit
  The Flutter Engine Commit is based on the value of `FLUTTER_SDK_TAG.`
  The default value of `FLUTTER_SDK_TAG` is set in `conf/include/flutter-version.inc`.  If `FLUTTER_SDK_TAG` is overriden with `"AUTOINC"` in local.conf, stable channel is used for the engine commit.

* build failure due to gn unknown parameter for `--no-build-embedder-examples`.  One solution to resolve this is to exclude `disable-embedder-examples` from PACKAGECONFIG in local.conf using:

  ```
  PACKAGECONFIG:pn-flutter-engine-runtimerelease = "disable-desktop-embeddings embedder-for-target fontconfig release"
  PACKAGECONFIG:pn-flutter-engine-runtimedebug = "disable-desktop-embeddings embedder-for-target fontconfig debug"
  PACKAGECONFIG:pn-flutter-engine-runtimeprofile = "disable-desktop-embeddings embedder-for-target fontconfig profile"
   ```
  This issue is related to missing gn options `--build-embedder-examples` and `--no-build-embedder-examples` from certain builds.  I have `disable-embedder-examples` defined in PACKAGECONFIG by default, so if you have an engine commit that is missing this option, you need to use the PACKAGECONFIG sequence above.  Once the gn option rolls into all channels this override will no longer be needed.
