# Changelog

December 30, 2026
1. port master #1329 through #1385
   - not ported: #1344 and #1348, booleans bitbake 2.18 does not
     read; #1349, master's oe-core pin; #1331, master's 3.50.3 roll
   - #1337, #1338, #1339 and #1343 were already here as #1342, #1341,
     #1340 and #1345
   - this branch keeps "1" for flags, & in LICENSE, dynamic-layers/
     and the pulseaudio feature
   - rive-text: 6fe7e9d and harfbuzz's pragma guard, on master since
     October
   - flutter/games: five recipes take master's licenses
   - ci: pdfium and libwebrtc build again, their DEPS through SRC_URI
2. ivi-homescreen and flutter-auto: roll to 3.3.0 (e9c30411), with
   ivi-homescreen-plugins v3.1.0 (84044fcd).  ivi-homescreen-shared
   and the integration test apps follow; #1375 had left them at 3.2.1.
   Their pub caches are unchanged
3. camera-pipewire: depends on EGL and GLESv2, which the plugin now
   requires
4. tcna-packages: roll v3.0 to v3.1.0 (4fec8424).  The camera example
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

December 9, 2026
1. port master #1302 through #1327, less #1304 and the 3.50.2 roll
   - #1304 is the new bitbake layer format. bitbake 2.18 does not read
     it, so wrynose keeps the layer at the repo root
   - dart-sdk takes master's dart_gn_env over this branch's two inline
     copies of the sysroot export. Same patch, same keying
   - the roll lockfile report lands in tools/ and the README only.
     roll.yml lives on master
   - the jit_release native assets check builds bluez_native, not
     flatpak_dart, which this workflow no longer builds
   - #1326 and #1327 are for bitbake 2.20's Landlock sandbox. 2.18 has
     none, so here they only take do_configure and do_compile off the
     network and fetch depot_tools' CIPD payload in do_fetch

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

November 23, 2026
1. README: port the three sections master carries
   - gesture responsiveness on custom touch controllers, the LICENSE
     operator split between master and the release branches, and FFI
     plugins that load a system library
   - 32-bit targets becomes a subsection of the last, as on master
   - README.md is byte-identical on both branches now
2. ci-build: keep license-format fatal
   - the demotion dated from when CI cloned every layer at master. this
     branch clones oe-core, meta-yocto and meta-openembedded at wrynose, so
     that skew is gone
   - coremark, coremark-pro, glmark2 and lmbench all live under
     recipes-benchmark, which the BBMASK already removes from the parse, so
     the demotion was redundant with a narrower fix already in place
   - not harmless either: ERROR_QA:remove applies to the whole build, so a
     license-format error in one of our own recipes showed as a warning in a
     green run
   - master's floret BBMASK is not ported. meta-openembedded has no floret
     recipe on the wrynose branch
3. flutter-engine: declare libflutter_engine.so as provided
   - file-rdeps checks direct dependencies only, so the empty ${PN} package
     has to expose the library its mode packages guarantee
   - ports the master fix
4. ivi-homescreen: drop the duplicate Apache-2.0 operand
   - the plugins tree is Apache-2.0 like the base, so naming it again when
     plugins are built is a duplicate operand for oe-core to flag, not a
     second license
   - only the MIT encoder has to follow the PACKAGECONFIG
   - the & operator is kept. it is correct on this branch

November 18, 2026
1. dart-sdk: build against the target sysroot, not Dart's bundled one
   - the recipe exported DART_USE_SYSROOT="${TARGET_SYSROOT}", a variable
     this release does not define, so it went out empty and gn.py's
     UseSysroot() read that as no sysroot given and took Dart's own
   - passing the path alone does not work either. gn.py parses the value as
     an arch-keyed map, "<arch>=<path>", where arch is the whole -a value.
     The arch string moves into DART_GN_ARCH, one definition for both the -a
     argument and the key
   - one gn arg cannot serve both halves of a cross build. target_sysroot
     applies to the host toolchain too, so the x86-64 half compiled against
     the target's headers and glibc rejected it with "__WORDSIZE is not
     defined". A patch,
     0001-build-config-target-sysroot-for-the-target-half-only.patch, scopes
     the assignment to the toolchain whose current_cpu matches target_cpu and
     leaves the host half on //buildtools/sysroot/linux, where it already was
     and where the cross gen_snapshot needs it
   - cross builds only. A native build has one gn toolchain for both halves,
     nothing for the patch to separate, so the staged sysroot would reach the
     tools gn runs during the build and gen_snapshot would link against a
     glibc ld.so will not hand it, "version `GLIBC_2.43' not found". x64
     gives nothing up by sitting out, 3.14.0 leaves it on
     //buildtools/sysroot/linux, a glibc 2.18 floor
   - nothing failed on this branch. 3.14.0's jammy sysroot sets a glibc 2.34
     floor and this release is past it, so dunfell was the only branch where
     it surfaced, as do_package_qa file-rdeps on dartvm, utils/gen_snapshot
     and utils/wasm-opt
   - ports the dunfell change, per #1283. DART_USE_TOOLCHAIN is inert for the
     same keying reason and is left alone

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
   - tag to tag, 17 commits, window reporting and foreign windows
   - PV follows the dart pubspec, 0.1.0+git to 0.2.0+git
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
     the std::string entry points do not match
4. roll to Flutter 3.50.0 (#1274)
   - FLUTTER_SDK_TAG 3.47.8 -> 3.50.0, dart-sdk 3.13.7 -> 3.14.0 with the
     recipe renamed and SRCREV fa8c1270, engine 371f7720, and 119 app
     SRCREVs. releases_linux.json, dart-revision.json, engine-revision.json
     and host-sdk.json all move with it
   - staged by .github/workflows/roll.yml, dispatched with branch=wrynose.
     The roll runs with this branch's own tools/, so LICENSE_OPERATOR is &
     and OVERRIDE_STYLE is new throughout the generated recipes
   - both pub cache fragments regenerated, 171 hosted and 1 git each
   - flutter-sdk-dev-a11y-assessments is dropped. 3.50.0 removed
     dev/a11y_assessments from the SDK tree, so there is no app to generate
   - upstream restructured flutter/samples add_to_app/ios_content_resizing,
     putting the module under flutter_module. Two generated recipes become
     one, and the packagegroup follows
   - nine apps skipped with a reason rather than generated to fail later.
     Seven declare a Dart 2.x environment against the pinned 3.14.0, and
     two do not solve: super_dash, where leap wants tiled ^0.10.1 and
     flame_tiled wants ^0.12.0, and tcna-packages/packages/flatpak, on a
     test and matcher conflict
   - the qemuarm app-step guards come off with this roll, item 15 below, so
     the one 32-bit machine builds the apps too. That is what proves the two
     32-bit fixes below here rather than carrying them on master's evidence
5. flutter-sdk: rebase the linux-arm patch onto 3.50.0
   - flutter_tools is moving arch out of TargetPlatform and into CpuArch,
     so 13 of the patch's 27 hunks rejected, 11 of them because the switch
     they anchored to is gone
   - the os getter carries the dispatch now, so adding linux_arm there
     covers the feature flag check, the kernel snapshot os name, both
     artifact path dispatches and osName. 15 files become 8
   - one site is new. custom_device derived CpuArch through a wildcard
     returning arm64, so a linux-arm custom device reported arm64. It
     returns CpuArch.armv7 now
6. dart-sdk: drop the buildpaths patch, 3.14.0 carries it
   - the backport of dart-review 543800 landed upstream, so applying it to
     already-patched source fails all six hunks. That is what broke
     master-qemux86-64 on master's roll
   - patched 416e33b0 against pristine 3.14.0 differs only in the scheme
     string, which upstream named org-dartlang-gnroot rather than
     org-dartlang-sdk, so dropping the patch loses nothing
   - the stale buildpaths comment goes with it. It documented a skip that
     is not in INSANE_SKIP and called #827 not yet fixed when #827 is
     closed
7. flutter-engine: three stale patches on the 3.50.0 roll
   - 0011-build-Make-SDK-artifacts is byte-identical to the dart-sdk patch
     and dead for the same reason. It only ran on musl, which is the path
     CI builds
   - 0002-flutter-third_party-swiftshader-llvm-16.0 is obsolete. The pin
     moved to flutter.googlesource.com/third_party/swiftshader @1be9f836
     and that fork already selects llvm-16.0 for non-fuchsia
   - 0006-fml-fixes-text_input was rebased, not dropped. Hunk 3 anchored on
     a line upstream has since fixed, text_.at(start) to text_.at(end) in
     the delete-range loop, so forcing it would have reinstated the bug.
     Regenerated at zero fuzz and zero offset
   - the other four, 0001 swiftshader, 0003-gn, 0003-suppres-musl and 0009,
     were checked against the rolled sources and still apply
8. flutter-engine: unwindlib must match rtlib on riscv64
   - 3.50.0 added --unwindlib=libunwind to the custom libcxx link flags for
     linux. riscv64 builds with the native clang, which defaults to
     --rtlib=libgcc, and clang refuses that pair
   - scoped to riscv64 through SRC_URI. Every other target links with the
     bundled clang, where upstream's flag is right
9. dart-sdk, flutter-engine: no dart dynamic modules on 32-bit
   - 3.14.0 refactored the dynamic modules FFI trampoline to carry register
     values in uword. A double does not fit in one on a 32-bit target, so
     runtime_entry.cc fails to compile and master-qemuarm died in do_compile
   - the code sits behind DART_DYNAMIC_MODULES, which upstream ships off:
     runtime_args.gni defaults dart_dynamic_modules false and tools/gn.py
     defaults --dart-dynamic-modules to False. Both recipes turn it on, so
     this is ours to switch back rather than upstream source to patch
   - dropped through PACKAGECONFIG on arm and riscv32 only. 64-bit targets
     are unchanged
   - flutter-engine carries the same flag and the same break. CI has not hit
     it because ci-build.inc leaves release only, which is AOT, where
     DART_PRECOMPILED_RUNTIME excludes the code. A default build includes
     debug, which is JIT and does reach it
10. flutter-engine: SRC_URI override blocks replaced instead of appending
    - SRC_URI:riscv64 += appends to the override variable, and the override
      then replaces SRC_URI outright. riscv64 was left holding only the
      unwindlib patch, with no git url and none of the other patches, so
      do_patch failed with "No file to patch" on run 43512124482
    - both blocks are :append:<override> now, which resolves to the base
      SRC_URI plus the extra entry
    - the libc-musl block had the same defect from the day it was written.
      CI parses and dry-runs musl but never builds it, so nothing caught it
11. flutter-sdk: linux-arm was missing from build bundle's allowed list
    - flutter build bundle validates --target-platform against a literal
      list in commands/build_bundle.dart, separate from the TargetPlatform
      enum. #1262 added the enum and every mapping around it but not that
      list, so the tool rejected the value it had just been taught
    - fifteen app recipes failed that way on run 43512124482, every one
      master's qemuarm tried: "linux-arm" is not an allowed value for
      option "--target-platform", exit 64
12. flutter-sdk: assert the built tool accepts the target platforms
    - a do_patch postfunc runs the snapshot the app recipes run and
      requires every value in FLUTTER_TOOL_TARGET_PLATFORMS to appear in
      build bundle --help. linux-arm64 must not answer for linux-arm, which
      is what the trailing [\w-] guard is for
    - it fires in flutter-sdk-native, step 11 and under a minute, rather
      than fifteen recipes deep in the app steps hours later
    - adding the postfunc changes do_patch's hash, so flutter-sdk and
      flutter-sdk-native rebuild once
13. firebase-ffi-demo: SRCREV for the 3.50.0 lockfiles
    - 3.50.0 pins test_api 0.7.14, vector_math 2.4.4 and meta 1.19.0 and
      adds listen, so do_archive_pub_cache failed --enforce-lockfile with
      exit 65 on all four of master's machines
    - fixed upstream in jwinarske/firebase_ffi#95, which regenerated all 19
      lockfiles in that repo. The new head also carries #96, a material_ui
      example dependency that is pure Dart and needs no DEPENDS
    - held back from this branch when it landed on master, because the new
      lockfiles do not resolve under 3.47.8. It comes with the roll instead.
      scarthgap and kirkstone still pin c205ef08 until theirs
14. firebase-cpp-sdk: the bundled zlib does not build for 32-bit
    - gzguts.h undefines _FILE_OFFSET_BITS whenever _LARGEFILE64_SOURCE is
      set, and glibc rejects that pair once _TIME_BITS is 64. oe-core puts
      both flags in TARGET_CC_ARCH for 32-bit arm, so the four gz*.c files
      failed to compile and master's qemuarm failed at firebase-ffi-demo on
      run 43613924842
    - madler/zlib a566e156 is the fix and has shipped since v1.3. This
      recipe pins v1.2.11, the revision cmake/external/zlib.cmake names, so
      it is backported rather than the pin moved
    - zlib joins the patch_externals dep list. It is there for our patch
      alone, having no upstream PATCH_COMMAND of its own

15. ci: build the app steps on qemuarm (#1268)
    - the seven app steps were conditioned off for the one 32-bit machine in
      the matrix because flutter build bundle had no linux-arm target
      platform, so the app recipes did not parse. Item 11 above puts
      linux-arm in the allowed list, which is what the guards waited on
    - Build a dart app keeps its guard. Whether a 32-bit arm dart target
      works is untested, and not what that step is for
    - the seven cost qemuriscv64 16m48s on run 43738973787 against warm
      sstate, and #1268 measured 59 minutes on a colder master run. Nothing
      has built these recipes for qemuarm before, so the first run pays the
      cold figure. qemuarm's base build is the wide term, 1h05m on that same
      run and 4h18m on run 43111761363, so the bad case is a slow base plus
      a cold hour: inside GitHub's 6 hour per-job limit, and not far inside
    - scarthgap, kirkstone and dunfell keep their guards. #1268 tracks them

16. meta-flutter-apps: move the flatpak-minimal app recipes to
    meta-flatpak-minimal
    - flatpak_dart and appstream_dart live under github.com/flatpak-minimal,
      which has its own layer now. Both recipes move there under the same
      names and this side drops them. No roll entry goes with them: neither
      app is in this branch's flutter-apps.json, so nothing generated them
      here
    - the workflow keeps both steps, since they are the coverage for
      flutter-app-native and the vendored pub cache, and clones
      meta-flatpak-minimal as a layer instead. It gets its own branch
      variable: there is no wrynose branch there and its master declares
      LAYERSERIES_COMPAT wrynose, so this tracks master the way meta-drm and
      meta-vulkan already do
    - ci-build.inc gets FLATPAK_BUILD_REMOTE back. #1228 set it and it was
      dropped again, right at the time, because the local recipes inherited
      flutter-app-native only and nothing read it. The layer's appstream_dart
      inherits flatpak-flutter-app and so flatpak-app, which skips a recipe
      whose FLATPAK_REMOTE is unset
    - this is also what settles the 32-bit build. glaze_meta.h read a wire
      length as uint64_t and brace-initialized a string_view from it, which
      narrows on a 32-bit host and is ill-formed in a braced init list, so
      clang rejected it in three translation units and qemuarm failed at
      do_compile on run 43801731686, the first run to build the app steps
      for that machine. The layer's recipe patches it against the same pin,
      and upstream has since landed the same change as dbfb4429, so this
      branch need carry neither

November 10, 2026
1. flutter-sdk: linux-arm target platform, so 32-bit ARM app recipes build
   (#1262)
   - 3ad3a09 skipped every flutter app recipe on 32-bit targets. flutter build
     bundle only accepts what TargetPlatform carries, and upstream that is
     linux_x64, linux_arm64 and linux_riscv64
   - the SDK recipe now patches flutter_tools to add TargetPlatform.linux_arm,
     rather than passing linux-arm64 as a stand-in. The native assets manifest
     is keyed linux_arm, hooks see Architecture.arm, and custom devices accept
     linux-arm, so the SDK dev flow works too
   - flutter-app gains arm in FLUTTER_APP_SUPPORTED_ARCHS. x86 and riscv32
     stay skipped: Dart has no ia32 AOT and nothing ships riscv32, so
     gen_snapshot could not produce a libapp.so either way
   - the tool snapshot is rebuilt from the patched source in do_patch:append.
     Its stamp is the SDK's git HEAD plus FLUTTER_TOOL_ARGS, neither of which
     moves, so shared.sh would otherwise keep the archive's unpatched snapshot
   - do_unpack still rebuilds it on a non-x86-64 host, before the flutter
     config calls. do_patch runs later, and those calls cannot load an x64
     snapshot (#1233)

October 26, 2026
1. roll ivi-homescreen v3.0 to v3.0.0, and ihs_wl_server to v0.1.0
   - v3.0.0 is 05fb91a0, 262 commits on from b7646dc0 and four behind the
     v3.0 branch tip. A tag rather than the tip, so the pin names a release
   - the v3 chain defines HOMESCREEN_COMMIT in three places and all three
     move together: ivi-homescreen-v3.inc, which ivi-homescreen_3.0 and
     flutter-auto_3.0 both require, ivi-homescreen-shared_3.0 and
     ivi-homescreen-test.inc. Rolling only the .inc would leave ihs_shared
     and the nine test recipes fetching a different commit of the same repo
   - the v2.0 recipes keep dd6d9224. v2.0 upstream has not moved
   - PLUGINS_COMMIT and V4L2WC_COMMIT already pinned their branch tips, so
     neither changes
   - ihs_wl_server goes to its v0.1.0 tag, 1627b97d, which is also where main
     now sits. Nineteen commits on: wp_security_context_v1, per-view sandbox
     identity, SANDBOX_APP_ID in the example, per-axis view scaling with
     sizeOnScreen, and no longer timing a frame callback after now
   - LICENSE is unchanged. The egl-wl-display cargo feature would link
     libwayland-server and pull smithay's backend_egl and use_system_lib, but
     nothing here enables it and DEPENDS carries no wayland. LIC_FILES_CHKSUM
     still matches: the LICENSE file is byte-identical at the tag

October 24, 2026
1. SECURITY.md: how to report a vulnerability
   - yocto-check-layer's test_security wants a non-empty SECURITY file in the
     layer or at the repository top level. One file at the root clears both
     layers: find_file_by_name checks the layer path and the git toplevel, and
     meta-flutter-apps lives in this repository
   - only wrynose and master's oe-core has the test. The file belongs on every
     maintained branch regardless, since a reporter on kirkstone needs it as
     much as one here
   - GitHub private vulnerability reporting is disabled on the repository, so
     the private route is the maintainer's address
   - SECURITY.md joins check-layer.yml's paths trigger. Without it a change to
     the file would not run the suite that checks for it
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

October 23, 2026
1. flutter-sdk: use the build host's own Dart and engine tools (#1233)
   - do_unpack ran the release archive's x86-64 dart on any build host. Since
     46d3a8d4 the archive's bin/cache is kept rather than deleted, so
     Flutter's bootstrap no longer fetches a host-arch Dart, and an aarch64
     host failed with "Exec format error"
   - the host dart-sdk, engine artifacts and font-subset are staged through
     SRC_URI from the engine revision the SDK was built from, keyed by
     BUILD_ARCH. do_unpack stays offline, which is the point of 46d3a8d4
   - common.inc already resolved the host tools through the build arch, so
     app builds would have failed next; artifacts.zip covers that
   - the archives publish no checksum, so tools/host_sdk_hashes.py records
     them in conf/include/host-sdk.json and the roll runs it
   - no change on an x86-64 host: the anonymous function returns before
     adding an entry

2. ci: run check-layer against the supported distro configuration
   - the suite ran under nodistro, whose defaults have no systemd, polkit or
     pam. sdbus-cpp-examples DEPENDS on systemd and the apps layer's gnome
     flatpak example RDEPENDS on xdg-desktop-portal-gnome, so test_world
     failed on a configuration the real build never has
   - check-layer.yml now mirrors ci-build.inc's distro settings. Scarthgap
     went from world collapsing to meta-flutter-apps passing on this change
     (#1227)

3. ci: drop the flatpak build remote again
   - #1228 set FLATPAK_BUILD_REMOTE here because this branch builds
     flatpak-minimal-* targets. Nothing reads it: those two recipes live in
     meta-flutter-apps and inherit flutter-app-native, while the class that
     wants the variable is in meta-flatpak-minimal, which only master clones

October 22, 2026
1. ci: run yocto-check-layer (#1217)
   - the compliance suite was never run here. On a GitHub-hosted runner: it
     parses and resolves and builds nothing, so it does not queue behind the
     self-hosted matrix
   - both layers are under test. meta-flutter-apps needed a README and
     LAYERDEPENDS = "core flutter-layer", which 202 recipes already required
     by inheriting flutter-app
   - not gating: the suite errors on any task with [network] = "1" outside
     do_fetch and its allow-list is hardcoded in yocto-check-layer.bbclass.
     do_archive_pub_cache and gn-fetcher need the network where they are. See
     #1218
   - the verdict goes to $GITHUB_STEP_SUMMARY, since continue-on-error reports
     the step as a success whatever the suite says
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
2. ci: build a dart app (#1206)
   - dart-example-hello is the only thing in CI that runs dart-sdk-tools'
     do_install. The resolve list does not reach it. Off for qemuarm
3. host tools: declare the SDK's libc for the nativesdk packages (#1207)
   - both consumers package binaries linked against the build host's libc and
     declared no RDEPENDS, so QA could not resolve libm.so.6(GLIBC_2.29).
     nativesdk-glibc provides it; INSANE_SKIP would have moved the failure to
     run time
   - not exercised by CI, which builds no nativesdk package

October 16, 2026
1. roll to Flutter 3.47.7 (#1184)
   - FLUTTER_SDK_TAG 3.47.5 -> 3.47.7, the dart, engine and release revision
     files, 121 app SRCREVs, and dart-sdk 3.13.4 -> 3.13.5. Staged by
     .github/workflows/roll.yml, which took a branch input for this (#1179 on
     master), so the roll ran with this branch's own tools/ and generated the
     conventions this branch uses
   - 3.47.6 and 3.47.7 were released with no roll dispatched. The watcher
     recorded the version before dispatching, so a failed dispatch lost the
     signal and every later run saw no change:
     meta-flutter/flutter-channel-watch#5. Reported as #1175
   - the engine prebuilts for deb28748 were missing for both releases and were
     built for x86_64, arm64 and armv7hf before this landed
   - all four machines built it, which includes flutter-engine from source at
     the new revision. qemuarm64 failed once on a single-bit corruption of a
     checked-out dart source file on the runner -- memberKind read as
     membmrKind, one bit -- and passed on rerun

October 15, 2026
1. roll: pick the dart-sdk recipe by version, not by prefix
   - update_dart_recipe globbed dart-sdk*.bb and took element 0 of an unsorted
     list. dart-sdk-tools_git.bb matches that glob, so the 3.47.7 roll copied
     the tools recipe to dart-sdk_3.13.5.bb and deleted it: no provider for the
     dart-sdk-tools-native that conf/include/dart-app.inc depends on, a recipe
     pinning nothing because the tools recipe has no SRCREV line to rewrite,
     and the real dart-sdk_3.13.4.bb left in place. The bad recipe set reached
     master in #1176; #1178 restores it there
   - matches dart-sdk_<version>.bb, requires exactly one match, and fails when
     the source recipe has no SRCREV to rewrite or the dart tag does not
     resolve. The silent no-op on a missing SRCREV is what let a recipe pinning
     nothing reach a pull request (#1177)
2. ci: resolve the dart apps
   - dart-example-hello and dart-example-pub are the only targets that resolve
     dart-sdk-tools-native. The roll deleted that recipe and the full matrix
     stayed green: bitbake -p parses, and a missing provider only shows up in a
     taskgraph. bitbake dart-sdk does not cover it, the tools recipe being
     separate and native-only, and only a dart app pulls it in
   - added to the existing bitbake -n list in the musl resolve step. Resolved,
     not built, so this costs a dependency resolve and no build time (#1185)

October 14, 2026
1. flutter-app-native: drop -unwindlib=libunwind
   - the flag named an unwinder that is not staged. oe-core's libunwind is
     nongnu's, with no plain libunwind.so for -lunwind to resolve, and oe-core's
     libcxx recipe builds LLVM's only for libc-musl. libc++abi exports no
     _Unwind_Resume and libgcc_s exports two, so the flag excluded the only
     unwinder present. Fixes #1119
   - nothing failed before, because a shared library links with the symbol
     unresolved and the embedder supplies it at runtime. It surfaced where a
     hook links strictly: firebase_ffi sets -Wl,--no-undefined and hit
     "undefined symbol: _Unwind_Resume" referenced by libc++'s lock_guard.h. It
     carried a CFLAGS:remove for the flag, which this removes
   - dropping the request leaves -unwindlib=platform, which is libgcc_s. Mixing
     that with compiler-rt builtins is supported, and it is where
     ivi-homescreen v3 ends up as well despite TC_CXX_RUNTIME = "llvm"
   - the DEPENDS on libunwind goes with the flag; nothing here uses that
     library's API. Keeps -rtlib=compiler-rt and -fuse-ld=lld (#1161)
2. flutter-sdk: ship the config settings, and apply them with one command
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
     host_settings_path() (#1165)
3. docs: the layer's position on the shader cache and read-only images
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
     a run and install it in a bbappend. No recipe changes (#1170)

October 13, 2026
1. flutter-clang-toolchain: test the override, not CXX
   - the guard read CXX and compared its first word against clang. With ccache
     that word is "ccache", so every recipe requiring the include was skipped.
     Found by FredeHoey in #1155, which fixed it on master by stripping the
     CCACHE prefix; icecc, distcc or a hand-set CXX would each have broken it
     again
   - CXX is a string assembled from a wrapper, a prefix, the compiler and its
     flags, so it was never the thing to test. The override is, and the comment
     above the guard already said so: oe-core's classes/toolchain/clang.bbclass
     sets TCOVERRIDE = "toolchain-clang", which lands in OVERRIDES, and
     meta-clang appends toolchain-${TOOLCHAIN} from inside its own class, so on
     the older branches it is there exactly when that layer is
   - measured with INHERIT += "ccache": ivi-homescreen-shared and rive-text
     both resolve with TOOLCHAIN=clang, where both were skipped before. The
     message still prints the whole CXX, as #1155 made it do, which is more use
     than the first word alone (#1156)

October 12, 2026
1. ivi-homescreen, rive-text: take the libc++ include
   - v3.inc, ivi-homescreen-shared and rive-text asked for libc++ with
     TC_CXX_RUNTIME and LIBCPLUSPLUS, and got libstdc++. LIBCPLUSPLUS is
     meta-clang's, and oe-core, which carries clang on this branch, does not
     consume it. conf/include/flutter-clang-libcxx.inc sets that variable and
     CXXFLAGS += "-stdlib=libc++", so the choice holds on either branch family.
     See #1124
   - measured on qemuarm64, same build tree and sstate, the include being the
     only change:

       libihs_shared   libstdc++.so.6, 12 __cxx11  ->  libc++.so.1, 42 __1
       librive_text    libstdc++.so.6              ->  libc++.so.1, 11 __1

     992 tasks, no errors. rive-text had not been built against libc++ on this
     branch before, which was the risk
   - the three move together because the embedder links libihs_shared and
     librive_text; moving v3.inc alone would put a libc++ consumer against
     libstdc++ libraries, which is worse than the state it replaces
   - libihs_shared keeps libgcc_s.so.1 in NEEDED, before and after, for a
     single _Unwind_Resume. PREFERRED_PROVIDER_libgcc = "compiler-rt" picks the
     provider recipe and does not decide which unwinder the link uses, which
     was #1119
   - the v2 pair, flutter-engine and dart-sdk stay on the compiler-only include
     (#1151)

October 11, 2026
1. drop the capnproto PIC bbappend (capnproto_%.bbappend)
   - added on 31 August as a stand-in for the meta-oe fix. meta-oe now sets
     CMAKE_POSITION_INDEPENDENT_CODE=ON on both master and wrynose, so the
     bbappend duplicates what the recipe's own layer already does
   - a bbappend for another layer's recipe does not belong here
   - capnproto's sstate is invalidated again, as it was when the bbappend
     landed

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
   - nine recipes and classes each set TOOLCHAIN = "clang"; they require an
     include instead. Compiler and standard library are separate includes
     because they are separate decisions, and most of those recipes want only
     the compiler
   - the toolchain include checks that TOOLCHAIN took effect and raises
     SkipRecipe with a reason when it did not, rather than bb.fatal: a
     parse-time fatal in a recipe halts the whole parse, so a configuration
     that never builds these would stop working over a layer it does not need
   - LIBCPLUSPLUS is meta-clang's. oe-core names it only inside clang_git.bb's
     nativesdk override, so where oe-core carries clang the variable is inert
     and a recipe setting it alone builds against libstdc++ while saying
     otherwise. Measured on firebase-cpp-sdk: 506 std::__cxx11 symbols and no
     std::__1 with LIBCPLUSPLUS alone, 668 std::__1 and none with
     -stdlib=libc++ in CXXFLAGS. The libcxx include sets both, so each branch
     gets it by whichever route it has
   - moving the remaining recipes onto the libcxx include is #1124:
     flutter-engine, dart-sdk and rive-text have never been built against
     libc++ here, so each is a change to prove rather than a line to add

October 2, 2026
1. firebase_ffi demo builds against the SDK
   - the build hook was reading the checked-in pubspec, so it passed
     FDB_WITH_FIREBASE=OFF and find_package was never reached. The user_defines
     rewrite is a do_compile prefunc; as a do_configure prefunc it ran two
     tasks too early and the result was a transport-only library
   - the hook libraries link libc++, matching the SDK's archives
   - drop the -unwindlib=libunwind request: the libunwind staged here is
     nongnu's, with no plain libunwind.so for -lunwind to find
   - the assertion reports the hook's CMakeCache and the sysroot probes rather
     than only that the SDK is missing
2. ivi-homescreen: the plugin-common set matches the plugins tree. The
   parse-time check for disabling plugin-common was wrong in both directions;
   the set is now read from each plugin's own CMakeLists at PLUGINS_COMMIT

October 1, 2026
1. add firebase-cpp-sdk and the firebase_ffi demo app recipes
   - firebase_ffi puts the FlutterFire plugins on Linux over the Firebase C++
     SDK, with the native library coming from its own build hook as a code
     asset rather than an embedder plugin
   - the SDK's desktop build fetches seven dependencies at configure time. Each
     is supplied as a pinned git SRC_URI and staged where the superbuild
     expects it, so nothing is fetched during the build
   - PACKAGECONFIG: auth, database, storage, functions, remote_config and
     app_check. firestore is off
   - headers install under ${prefix}/src/firebase-cpp-sdk and SYSROOT_DIRS
     carries them, since a build hook resolves the SDK with find_package out of
     the recipe sysroot
   - do_install asserts the app linked the SDK rather than the transport-only
     library the hook produces when find_package misses
   - boringssl's err_data.c is generated with Go module mode off:
     err_data_generate.go imports only the standard library, and module mode
     reached for proxy.golang.org, which CI cannot
   - a project's google-services.json is not ours to ship, so nothing is
     installed unless FIREBASE_GOOGLE_SERVICES_JSON names one. At runtime the
     app takes $GOOGLE_SERVICES_JSON, which is the one to set: its third
     fallback is the working directory, which under a systemd unit is /
2. roll the firebase_ffi demo to c205ef0 for the example lockfile, fixed
   upstream in jwinarske/firebase_ffi#94 rather than patched here
3. roll ihs-wl-server-example to 606abc5 for platform-view ABI 1.17. The v3
   roll claims IhsPvRequirements' reserved byte for preferred_kind; fixed
   upstream in toyota-connected/ihs_wl_server#46

September 30, 2026
1. roll ivi-homescreen v3 to b7646dc and the plugins tree to 19f03e2
   - 82 commits on the v3.0 branch. The shell's CMake option surface is
     unchanged, diffed across the roll, so the backend, client, accessibility
     and diagnostics knobs are as they were
   - the four firebase plugins are gone from the plugins tree and their
     PACKAGECONFIGs with them; gamepads_linux is added, which needs libsdl3
2. generate the custom-devices config from the recipe that builds the embedder
   (closes #522)
   - one upstream device object per recipe, written to
     ${datadir}/flutter/custom-devices/<id>.json and packaged in -dev, so
     flutter run -d <device> no longer needs a hand-written custom_devices.json
   - every knob is ?=, so a bbappend can override one without restating the
     object, and nothing is opinionated about the callbacks
   - flutter-custom-devices merges one or all of the shipped configs into the
     developer's custom_devices.json, preserving the entries already there. It
     mirrors flutter_tools' own config path resolution, writes atomically and
     keeps a .bak

September 29, 2026
1. pass the native assets mapping that actually exists: flutter_tools writes
   native_assets.json, and do_compile was globbing for native_assets.yaml
2. docs: record the environment the Flutter tooling reads. Pointing
   PUB_HOSTED_URL at a dead port to fake an offline build silently redirects
   pub's cache directory, which is the third time the environment has caused
   confusion

September 27, 2026
1. flutter-app-native builds cargo hooks (FLUTTER_NATIVE_CARGO = "1")
   - a cargo wrapper beside the cmake one, carrying the OE target, linkers,
     pkg-config and bindgen settings, offline against vendored crates
   - do_archive_pub_cache vendors the crates of hook packages
2. add ihs-wl-server-example: the ihs_wayland_server example at 7bdad95, whose
   build hook builds libihs_wl_server.so with cargo into the bundle at the
   version its pubspec pins. CI builds it and fails when that library is not in
   the package
3. flutter-app: let pub resolve from a workspace root. An application that is a
   pub workspace member could not be built at all -- the lockfile lives at the
   workspace root and pub refuses to operate in the member
4. flutter-app: key the pub cache skip on the source and the build tree, so
   do_archive_pub_cache stops doing nothing when SRCREV moves (#653)
5. flutter-app-native: install native-assets libraries where dlopen looks, and
   copy them with cp -r rather than cp -a, which preserved the build user's
   ownership and failed do_package on a uid absent from the target (#870)
6. common: restore pubspec.lock from the pub cache archive, and accept a
   workspace root in the guard. The archive is shared between machines and the
   lockfile is not, so only the first machine to build got one

September 26, 2026
1. add ihs-wl-server, the embedded Wayland server, rolled to c3c2ecc for an ABI
   check that does not need rustfmt -- a Yocto build has none
2. flutter-sdk: fetch the pub cache declaratively and unpack it with no
   network; resolve flutter_tools as well, and keep mtimes when staging, since
   cp -rT assigns fresh ones in traversal order and flutter then re-ran pub get
3. roll ivi-homescreen v3.0 to 3d7a9671 for platform-view ABI 1.16

September 25, 2026
1. flutter-engine: drop the unittests PACKAGECONFIG. It cannot configure in a
   cross build, so the -test package it feeds has never been produced
2. gn: take the DEPS patch commit's dates from upstream rather than the clock

September 24, 2026
1. add dart-app-pub: pub dependencies for Dart apps, arriving through a
   pubvendor fragment, so every package comes via SRC_URI with a checksum
   bitbake verifies and pub resolves against the staged cache offline

September 23, 2026
1. add dart-app: standalone Dart executables for the target (closes #428). Two
   steps, because nothing in the SDK cross-compiles in one -- the AOT kernel on
   the build machine with gen_kernel_aot out of dart-sdk-native, then the target
   snapshot
2. dart-sdk deploys and stages the cross gen_snapshot, from the target build
   only. The native and nativesdk variants have no cross tools to offer and
   wrote the same files, which sstate refuses

September 20, 2026
1. flutter-engine: stop suppressing buildpaths on the -test package. Measured
   on 3.47.5: DW_AT_comp_dir is relative and no TMPDIR appears in any deployed
   host tool or packaged output

September 19, 2026
1. roll Flutter SDK to 3.47.5 (Dart 3.13.4)
2. flutter-engine: keep the host tools out of the target package entirely. They
   link against the build host's glibc, so a matching architecture says nothing
   about whether the image can run them

September 18, 2026
1. flutter-engine: split the host tools into their own recipe. gen_snapshot and
   friends were installed into the target package and reached apps through the
   target sysroot, which is why uninative never relocated them -- its hook skips
   target recipes, so sstate built on a newer glibc was unusable on an older
   host
2. flutter-engine: stage the engine SDK unzipped. In the zip nothing could see
   inside it: not sstate, not the buildpaths or reproducibility checks, and not
   uninative, which cannot relocate a binary it cannot find
3. flutter-engine: do not treat warnings as errors. The engine builds its host
   side with the clang in its own tree, which probes the build host for a GCC
   installation to locate libstdc++ headers the build never uses
4. maintainers: correct the spelling of my name in 18 entries, and use the
   linux.com address I sign off with

September 17, 2026
1. pdfium: give gn a native toolchain. On x86 targets pdfium builds its own nasm
   and ran it on libjpeg_turbo's SIMD sources, having built it for the target
2. pdfium: install icudtl.dat only with v8. Nothing loads ICU data unless V8 is
   initialized, so this saves about 10 MB in the default configuration. Patch by
   Harry Bock (fixes #991)
3. tools: fail when common.py disagrees with the branch. OVERRIDE_STYLE and
   LICENSE_OPERATOR are each correct on one branch and a regression on another,
   and both have been carried across by a port before
4. roll: emit packagegroup entries in a stable order. glob.iglob returns
   directory order, so a roll produced a reordering diff with the real change
   buried in it

September 16, 2026
1. ci: parse and resolve the layer for musl. flutter-engine, dart-sdk and pdfium
   all carry libc-musl overrides and nothing ever read them

September 15, 2026
1. pdfium: pass the distro toolchain flags to gn. cc in the generated toolchain
   file is a bare ${TARGET_SYS}-gcc, so the flags oe-core puts on CC never
   reached the compile lines gn bakes into build.ninja, and libpdfium.so tripped
   the 32bit-time QA check on arm

September 14, 2026
1. roll Flutter SDK to 3.47.4 (Dart 3.13.3)

September 9, 2026
1. flutter-sdk: drop the dead material fonts fetch. destsuffix is implemented by
   the git, hg, npm and npmsw fetchers; wget inherits the generic unpack, which
   honors subdir alone and silently ignores an unknown parameter
2. tools: check the layer for the defects that keep shipping -- an unwired patch,
   an ineffective destsuffix, a dangling packagegroup, British spelling

September 8, 2026
1. flutter-elinux: migrate off the sony upstream. None of the four embedders
   compiled: the pinned source uses uint8_t in the client_wrapper headers without
   including <cstdint>, which this GCC no longer provides transitively
2. flutter-engine: give consumers a package name to depend on (fixes #887).
   file-rdeps resolves a shared library against the packages named in a recipe's
   RDEPENDS and does not follow a metapackage's own
3. dart: stop baking the builder's path into the snapshots. Backport of dart
   CL 543800: every snapshot under bin/snapshots/ carried the absolute path of
   its entry point, which building from source makes our TMPDIR

September 7, 2026
1. depot-tools: LICENSE is BSD-3-Clause. The declared GPLv3 was both wrong and
   not valid SPDX; LIC_FILES_CHKSUM already pointed at the right file
2. ci: build the SDK apps offline, and show failure logs. The step ran with the
   network up, so a package the pub cache fragment failed to declare would still
   be fetched and the build would pass on a machine that happens to be online

September 5, 2026
1. roll Flutter SDK to 3.47.2 (Dart 3.13.2)
2. flutter-app: fail when an app ships with its plugins unregistered. Two checks
   for one fault: the build fails if .flutter-plugins-dependencies lists Linux
   plugins and no registrant was generated, and do_package fails if a packaged
   libapp.so carries none

September 4, 2026
1. add pub-cache.bbclass: a recipe that inherits it resolves from a vendored
   cache staged under UNPACKDIR instead of reaching pub.dev
2. flutter-sdk: build the apps the SDK ships. Adds
   conf/include/flutter-sdk-app.inc and the 14 app recipes sdk_apps.py generates
   from flutter/flutter at the pinned release hash, plus the vendored workspace
   pub cache they share. The generator is wired into the roll, so they follow
   FLUTTER_SDK_TAG rather than being tracked by hand
3. common: stamp the staged SDK resolution. flutter re-runs pub get when
   package_config.json does not look newer than the pubspec beside it, and that
   resolve carries no --offline
4. tools: port the roll tooling from master -- SDK constraint gating, resolve
   check, vendored pub cache generation, pubvendor and the test suite

August 31, 2026
1. add test-runner recipe (toyota-connected/test_runner)
   - Cap'n Proto RPC daemon that injects uinput events, records /dev/input and
     captures Weston screenshots on a device under test
   - CMake switches exposed as PACKAGECONFIG: server, examples, recorder,
     libinput, weston-screenshooter, agl-health, coverage
   - without 'server' only libTestRunnerClient is built, needing neither uinput
     nor Wayland, so native/nativesdk default to a client-only package and
     wayland is required only by the screenshooter plugin's server half
   - BUILD_CAPNP pinned OFF; capnproto.bbclass supplies the native compiler and
     target runtime. BUILD_TESTS and BUILD_UNIT_TESTS excluded and pinned OFF,
     both broken upstream for a cross build
   - 'recorder' off drops libTestRunnerRecorder, the TestRunner-Recorder tool
     and the always-on snapshot recorder; the Recorder RPC methods stay in the
     schema answering "unimplemented", so clients need no rebuild
   - no SOVERSION on the libraries, so SOLIBS/FILES_SOLIBSDEV keep the .so
     files out of -dev
   - built for qemux86-64, covered by wrynose-build on every machine
2. build capnproto position independent (capnproto_%.bbappend)
   - meta-oe builds it static and non-PIC, so linking capnp or kj into a shared
     library fails on kj/exception.c++'s thread-local
   - code model only; packaging unchanged, capnproto's sstate invalidated
   - belongs in meta-oe, either this way or as shared libraries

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
2. caching pub fetcher v1
3. auto-roll apps; known build breaks on gallery and super-dash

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
6. Move archive pubspec after patch, before configure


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
