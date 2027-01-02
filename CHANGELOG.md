# Changelog

January 2, 2027
1. remove libwebrtc 125 and pdfium 130, the last gn:// recipes here
   - with them go the gn and cipd fetchers (gn-fetcher.bbclass,
     cipd-fetcher.bbclass, lib/gn.py, lib/cipd.py) and
     depot-tools-native
   - the two DavBfr dart_pdf apps and their packagegroup, which
     depend on pdfium
   - ivi-homescreen and flutter-auto keep their pdf and webrtc
     PACKAGECONFIGs, off by default; enabling one needs a pdfium or
     libwebrtc from another layer
   - refs #1330

January 1, 2027
1. port kirkstone's #1390 and #1391, which brought master #1260 through
   #1387
   - merged file by file from kirkstone, with every override rewritten
     to the _ form this bitbake reads
   - this branch keeps the old layer format, "1" for flags, & in
     LICENSE, dynamic-layers/, WORKDIR for UNPACKDIR, S on git
     recipes, and meta-clang dunfell-clang14 with the clang-layer
     bbappends
   - Flutter 3.50.4, firebase-cpp-sdk 14.3.0, Toyota 3.3.0, pub
     vendoring for the app recipes, dart-sdk 3.14.4
   - kept from this branch: libwebrtc 125 and pdfium 130 with the gn
     and cipd fetchers and depot-tools-native they fetch through, the
     rive example on rive-text, PRIVATE_LIBS_${PN} on bluez_native, and
     the dunfell comments on flutter-engine's musl SRC_URI and WORKDIR
   - left out, as nothing provides Rust here (no dunfell/rust in
     meta-lts-mixins): rive-native-plugin and premake5-native,
     flutter_scene, ihs-wl-server-example, ihs-vss-location and its
     example, and ivi-homescreen's vss-location PACKAGECONFIG
   - pseudo: backport 472c897, ENOSYS for openat2 through syscall();
     host tar with the CVE-2025-45582 fix otherwise fails every
     do_package under pseudo
   - deps-vendor: unzip-native for the cipd packages, which this
     release's base.bbclass does not add
   - ci: firebase_ffi, ffi-plugin-test and jit_release steps, bluez
     built offline from its vendored cache, timeout-minutes 720

November 17, 2026
1. roll to Flutter 3.50.0 (#1281)
   - FLUTTER_SDK_TAG 3.47.8 -> 3.50.0, dart-sdk 3.13.7 -> 3.14.0 with the
     recipe renamed and SRCREV fa8c1270, engine 371f7720, and 117 app
     SRCREVs. releases_linux.json, dart-revision.json, engine-revision.json
     and host-sdk.json all move with it
   - staged by .github/workflows/roll.yml, dispatched with branch=dunfell
     and version=3.50.0 rather than current stable, so all five branches
     land on the same version. The roll runs with this branch's own tools/,
     so LICENSE_OPERATOR is & and OVERRIDE_STYLE is old throughout the
     generated recipes
   - both pub cache fragments regenerated, 171 hosted and 1 git each
   - flutter-sdk-dev-a11y-assessments is dropped. 3.50.0 removed
     dev/a11y_assessments from the SDK tree, so there is no app to generate
   - upstream renamed the pubspec of flutter/samples
     add_to_app/ios_content_resizing/flutter_module to
     flutter_module_content_resizing while keeping the directory. Recipe
     names come from the pubspec, so a new recipe is generated and the
     packagegroup takes it. The two old recipes are left behind,
     unreferenced and on their old SRCREV, as on the four branches ahead of
     this one. Filed as #1280
   - nine apps skipped with a reason rather than generated to fail later.
     Seven declare a Dart 2.x environment against the pinned 3.14.0, and
     two do not solve: super_dash, where leap wants tiled ^0.10.1 and
     flame_tiled wants ^0.12.0, and tcna-packages/packages/flatpak, on a
     test and matcher conflict
   - the qemuarm app-step guards come off with this roll, item 10 below, so
     the one 32-bit machine builds the apps too
2. flutter-sdk: linux-arm target platform
   - an add here, not a rebase. #1262 closed on master and wrynose and was
     never ported, so flutter build bundle on this branch had no 32-bit
     target platform at all. scarthgap took it in #1277 and kirkstone in
     #1282
   - the file is wrynose's verbatim, which already carries both its 3.50.0
     rebase and the 'linux-arm' entry in the --target-platform allowed list
     in commands/build_bundle.dart, a separate literal that rejects anything
     not in it. So there is no separate allowed-list commit here
   - flutter-app gains arm in FLUTTER_APP_SUPPORTED_ARCHS. 6d01ce22 made the
     app recipes raise SkipRecipe on a 32-bit MACHINE, and that guard is
     separate from what the tool accepts, so without it every app step fails
     with "Nothing PROVIDES" no matter how well the patch works. x86 and
     riscv32 stay skipped: Dart has no ia32 AOT and nothing ships riscv32, so
     gen_snapshot could not produce a libapp.so either way
   - README gains wrynose's 32-bit targets section
   - FILESEXTRAPATHS_prepend and a files directory arrive with it, and
     do_patch_append rebuilds flutter_tools.snapshot from the patched
     source. The archive ships an x86-64 app-jit snapshot that shared.sh
     will not rebuild, so without that the patch would not reach the tool
     that ships
   - old override syntax throughout, here and in every item below. This
     release's bitbake has no other, tools/common.py declares OVERRIDE_STYLE
     old, and consistency.py checks the tree against it
   - S stays ${WORKDIR}/flutter. UNPACKDIR arrives in styhead and nothing
     defines it on this branch
3. dart-sdk: drop the buildpaths patch, 3.14.0 carries it
   - the backport of dart-review 543800 landed upstream, so applying it to
     already-patched source fails all six hunks
   - nothing else goes with it. The patch file and its SRC_URI line are the
     whole change
4. flutter-engine: three stale patches on the 3.50.0 roll
   - 0011-build-Make-SDK-artifacts is byte-identical to the dart-sdk patch
     and dead for the same reason. It was in the musl block, so only a musl
     build applied it
   - 0002-flutter-third_party-swiftshader-llvm-16.0 is obsolete. The pin
     moved to flutter.googlesource.com/third_party/swiftshader @1be9f836
     and that fork already selects llvm-16.0 for non-fuchsia
   - 0006-fml-fixes-text_input was rebased, not dropped. Hunk 3 anchored on
     a line upstream has since fixed, text_.at(start) to text_.at(end) in
     the delete-range loop, so forcing it would have reinstated the bug
5. dart-sdk, flutter-engine: no dart dynamic modules on 32-bit
   - 3.14.0 refactored the dynamic modules FFI trampoline to carry register
     values in uword. A double does not fit in one on a 32-bit target, so
     runtime_entry.cc fails to compile
   - PACKAGECONFIG_remove_arm and _riscv32 on both recipes, left on
     elsewhere
6. flutter-engine: append to SRC_URI, do not replace it
   - SRC_URI_libc-musl += appends to the override variable, and when the
     override is active bitbake replaces SRC_URI with it. A musl build would
     get the musl patch and no git url
   - SRC_URI_append_libc-musl instead, the old-syntax form of what the
     branches ahead write as SRC_URI:append:libc-musl
   - wrynose fixed a riscv64 block of the same shape. That block is not
     here, and neither is its unwindlib patch, which is not wanted: the
     engine builds with its own clang on every target here and the ABI gate
     rejects the dynamic libgcc_s that patch produces
   - CI parses and resolves musl on this branch but never builds it, so
     nothing caught this
7. flutter-sdk: assert the built tool accepts the target platforms
   - FLUTTER_TOOL_TARGET_PLATFORMS lists what the app recipes pass to
     flutter build bundle, and do_patch now asks the built tool and fails if
     any of them is missing
   - the trailing [\w-] guard matters: linux-arm64 in the tool's own list
     must not answer for linux-arm, which is the bug the check exists for
   - this is why item 2 is not optional on this branch. The list names
     linux-arm, so without the patch the assert fails on every machine
8. flatpak-minimal-flatpak-dart-flutter-remote-manager: roll to dbfb4429
   - the old pin does not compile for a 32-bit target. glaze_meta.h read a
     wire length as uint64_t and brace-initialized a string_view from it,
     which narrows on a 32-bit host and is ill-formed in a braced init list
   - no CI coverage here. flatpak entered meta-openembedded in scarthgap
     and appstream entered oe-core in scarthgap, so neither flatpak-minimal
     recipe has anything on this release to resolve against and
     dunfell-build has no step for either. What item 2 changes is
     reachability: the app recipes parse on a 32-bit MACHINE now, so a layer
     stack that does carry flatpak gets as far as this compile error
   - dbfb4429's parent is exactly the revision pinned here, so this is a one
     commit advance. Only native/include/glaze_meta.h moves, so no Dart
     dependency changes and the vendored pub cache is untouched
   - the recipe stays local. meta-flatpak-minimal, where wrynose's copies
     moved, declares LAYERSERIES_COMPAT wrynose blacksail and has no dunfell
     branch
9. dart-sdk: build against the target sysroot, not Dart's bundled one
   - 3.14.0 moved every non-x64 cpu onto a jammy sysroot in build/config/
     sysroot.gni, a glibc 2.34 floor where 3.13.7 had 2.17. This release
     provides 2.31, so do_package_qa failed arm and arm64 on dartvm,
     utils/gen_snapshot and utils/wasm-opt. x64 is exempt upstream, which is
     why qemux86-64 packaged clean, and the branches carrying glibc 2.34 or
     newer never see it
   - a bundled sysroot should not have been in play. The recipe exported
     DART_USE_SYSROOT="${TARGET_SYSROOT}", and TARGET_SYSROOT is not a
     variable this release defines, so it expanded empty and gn.py's
     UseSysroot() read that as no sysroot given and set dart_sysroot=debian
   - passing the path alone does not work either. gn.py parses the value as
     an arch-keyed map, "<arch>=<path>", where arch is the whole -a value.
     The arch string moves into DART_GN_ARCH, one definition for both the -a
     argument and the key
   - one gn arg cannot serve both halves of a cross build. target_sysroot
     applies to the host toolchain too, so the x86-64 half compiled against
     the target's headers and glibc rejected it with "__WORDSIZE is not
     defined". A patch,
     0001-build-config-target-sysroot-for-the-target-half-only.patch,
     scopes the assignment to the toolchain whose current_cpu matches
     target_cpu and leaves the host half on //buildtools/sysroot/linux,
     where it already was and where the cross gen_snapshot needs it
   - flutter-engine already does this with --target-sysroot
     ${STAGING_DIR_TARGET}, and the comments at flutter-engine_git.bb:265
     are about the same fallback
   - DART_USE_TOOLCHAIN is inert for the same keying reason and is left
     alone. The clang toolchains gn.py picks ignore the prefix, so it
     changes nothing today. Filed as #1283
10. ci: build the app steps on qemuarm
    - four app steps were conditioned off for the one 32-bit machine because
      flutter build bundle had no linux-arm target platform, so the app
      recipes did not parse there. Item 2 is what changes that
    - Build a dart app keeps its guard, as it does on master, wrynose and
      kirkstone: whether a 32-bit arm dart target works here is untested and
      not what that step is for
    - packagekit-catalog keeps both halves of its condition. COMPATIBLE_HOST
      on the recipe is (x86_64|aarch64).*-linux, so the 32-bit machine is out
      along with riscv64, and a target platform does not change that. This
      branch's matrix has no riscv64 machine, so that half guards against one
      being added
    - #1268 covered scarthgap, kirkstone and dunfell. All three are done
      with this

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
2. jwinarske-bluez-native-flutter-ble-scanner: roll to 0.3.4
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
     checksummed. "&" rather than master's "AND": this release's oe-core
     validates separators against '&|() ', so AND fails license-format
   - the exception beside that COPYING covers header material and preserves
     section 6, so it does not change the license. Checksummed rather than
     named, since no SPDX identifier exists for it
   - meta-oe on dunfell carries sdbus-c++ 0.8.1, two major versions behind
     the v2 API this uses, so the submodule is required here rather than
     merely preferred. The standard library rules meta-oe's recipe out in
     either case: hook libraries are built -stdlib=libc++ and that recipe
     builds against libstdc++
   - PRIVATE_LIBS_${PN} is spelled with an underscore: this release's
     bitbake has no ':' override separator. LGPL-2.1-only is the SPDX name
     the layer uses, and SPDXLICENSEMAP maps it to this release's LGPL-2.1
   - PRIVATE_LIBS names both bundled libraries. It was a fix on master,
     where the class installs native assets twice and one soname registered
     as two shlib providers; this branch's class copies from a path the
     flutter tool stopped writing, so there is one copy and no failure. The
     line is still true and keeps the recipe aligned across branches
   - that stale copy is #870, fixed on master by 1ae2065f and not ported
     here. The engine dlopens a native asset by bare name and nothing on
     this branch puts the bundle directory on the linker search path, so
     libbluez_nc.so is not reachable at runtime. This roll is about what the
     package ships and is licensed under, and does not change that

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
   - port from wrynose (#1239). This branch runs no yocto-check-layer, and this
     release's oe-core has no test_security either, so nothing checks for the
     file. It ships so a reporter on dunfell has the policy a reporter on
     wrynose has
   - GitHub private vulnerability reporting is disabled on the repository, so
     the private route is the maintainer's address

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

October 18, 2026
1. roll to Flutter 3.47.7 (#1200)
   - FLUTTER_SDK_TAG 3.47.5 -> 3.47.7, the dart, engine and release revision
     files, 121 app SRCREVs, and dart-sdk 3.13.4 -> 3.13.5 with SRCREV at the
     dart 3.13.5 tag
   - rolled by .github/workflows/roll.yml with the branch input added on master
     for this (#1179), so it ran with this branch's own tools/ and generated
     this branch's conventions rather than master's. No LICENSE operator moved
     in either direction, and dart-sdk-tools_git.bb survived, which is what
     #1183 fixed the recipe glob for
   - all three machines built it, flutter-engine from source at the new engine
     revision included

October 16, 2026
1. ci: resolve the dart apps (#1188)
   - dart-example-hello and dart-example-pub are the only targets that resolve
     dart-sdk-tools-native, which conf/include/dart-app.inc depends on. A roll
     deleted that recipe on master and the full matrix stayed green: bitbake -p
     parses, and a missing provider only shows up in a taskgraph. bitbake
     dart-sdk does not cover it, the tools recipe being separate and
     native-only, and only a dart app pulls it in
   - added to the existing bitbake -n list in the musl resolve step. Resolved,
     not built, so this costs a dependency resolve and no build time

October 15, 2026
1. roll: pick the dart-sdk recipe by version, not by prefix (#1183)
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
1. flutter-sdk: ship the config settings, and apply them with one command
   (#1169)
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
2. docs: the layer's position on the shader cache and read-only images
   (#1174)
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
1. flutter-clang-toolchain: test the override, not CXX (#1160)
   - the guard read CXX and compared its first word against clang. With ccache
     that word is "ccache", so every recipe requiring the include was skipped.
     Found by FredeHoey in #1155
   - CXX is a string assembled from a wrapper, a prefix, the compiler and its
     flags, so it was never the thing to test. The override is: oe-core's
     classes/toolchain/clang.bbclass sets TCOVERRIDE = "toolchain-clang", which
     lands in OVERRIDES, and meta-clang appends toolchain-${TOOLCHAIN} from
     inside its own class, so on this release it is present exactly when that
     layer is
   - the file is now identical on all five branches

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
   - five recipes and classes each set TOOLCHAIN = "clang"; they require an
     include instead. Compiler and standard library are separate includes
     because they are separate decisions
   - which one goes where is the other way round from the newer branches.
     There LIBCPLUSPLUS is inert, since oe-core carries clang and nothing
     consumes the variable, so recipes setting it were compiling against
     libstdc++ while saying otherwise. Here clang is meta-clang's and
     meta-clang does consume it, so flutter-engine, ivi-homescreen-shared and
     ivi-homescreen-v3.inc build against libc++ today and take the libcxx
     include, which sets TC_CXX_RUNTIME and LIBCPLUSPLUS in place of their own
     lines. The two classes build against neither and take the compiler alone
   - the libcxx include also puts -stdlib=libc++ in CXXFLAGS, so here the flag
     lands twice, which is harmless
   - without meta-clang the guarded recipes are skipped with a reason rather
     than quietly building with gcc, which here also covers the three apps
     inheriting flutter-app-native. SkipRecipe rather than bb.fatal, so a
     configuration that never builds these still parses
   - the dynamic-layers/clang-layer bbappends keep their own TOOLCHAIN and
     LIBCPLUSPLUS -- #1124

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

September 28, 2026
1. flutter-app: key the pub cache skip on the source and the build tree, so
   do_archive_pub_cache stops doing nothing when SRCREV moves (#653), and stamp
   the SDK resolution on the way in as well as out -- flutter re-runs pub get
   when package_config.json does not look newer than the pubspec beside it, and
   that resolve carries no --offline
2. common: re-resolve after flutter clean, which deletes .dart_tool under a
   build that then carries --no-pub

September 27, 2026
1. flutter-sdk: build the SDK example apps on this branch too
2. layer.conf: declare the timeout hosttool. pub-cache.bbclass bounds its
   offline resolve with timeout(1) and this release's oe-core does not list it
   in HOSTTOOLS, so do_pub_get_offline failed with 127
3. common: restore pubspec.lock from the pub cache archive, accept a workspace
   root in the guard, and enforce lockfiles with --no-example as the other
   branches do

September 26, 2026
1. flutter-sdk: fetch the pub cache declaratively and unpack it with no network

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
3. port pub-cache.bbclass to this release

September 23, 2026
1. dart-sdk deploys and stages the cross gen_snapshot, which the dart-sdk build
   produces and threw away

September 20, 2026
1. flutter-engine: stop suppressing buildpaths on the -test package

September 19, 2026
1. roll Flutter SDK to 3.47.5 (Dart 3.13.4)
2. flutter-engine: keep the host tools out of the target package entirely. They
   link against the build host's glibc, so a matching architecture says nothing
   about whether the image can run them
3. flutter-engine: do not treat warnings as errors. The engine builds its host
   side with the clang in its own tree, which probes the build host for a GCC
   installation to locate libstdc++ headers the build never uses

September 18, 2026
1. flutter-engine: split the host tools into their own recipe. gen_snapshot and
   friends were installed into the target package and reached apps through the
   target sysroot, which is why uninative never relocated them -- its hook skips
   target recipes, so sstate built on a newer glibc was unusable on an older
   host
2. flutter-engine: stage the engine SDK unzipped. In the zip nothing could see
   inside it: not sstate, not the buildpaths or reproducibility checks, and not
   uninative
3. maintainers: correct the spelling of my name, and use the linux.com address
   I sign off with

September 17, 2026
1. pdfium: give gn a native toolchain. On x86 targets pdfium builds its own nasm
   and ran it on libjpeg_turbo's SIMD sources, having built it for the target
2. pdfium: install icudtl.dat only with v8. Nothing loads ICU data unless V8 is
   initialized, so this saves about 10 MB in the default configuration. Patch by
   Harry Bock (fixes #991)
3. tools: check the layer for the defects that keep shipping -- an unwired patch,
   an ineffective destsuffix, a dangling packagegroup, British spelling -- and
   fail when common.py disagrees with the branch
4. roll: emit packagegroup entries in a stable order

September 16, 2026
1. ci: parse and resolve the layer for musl. flutter-engine, dart-sdk and pdfium
   all carry libc-musl overrides and nothing ever read them
2. pdfium: pass the distro toolchain flags to gn, so libpdfium.so stops tripping
   the 32bit-time QA check on arm

September 15, 2026
1. restore S on generated app recipes. The git fetcher unpacks to ${WORKDIR}/git
   here and the default S is ${WORKDIR}/${BP}; BB_GIT_DEFAULT_DESTSUFFIX lines
   them up from styhead on only. The generator ported from wrynose never wrote
   S, so a roll dropped it and do_populate_lic could not find LICENSE

September 14, 2026
1. roll Flutter SDK to 3.47.4 (Dart 3.13.3)

September 9, 2026
1. flutter-sdk: drop the dead material fonts fetch. destsuffix is implemented by
   the git, hg, npm and npmsw fetchers; wget inherits the generic unpack, which
   honors subdir alone and silently ignores an unknown parameter

September 8, 2026
1. roll Flutter SDK to 3.47.2 (Dart 3.13.2), and port the roll tooling from
   wrynose
2. flutter-elinux: migrate off the sony upstream. None of the four embedders
   compiled: the pinned source uses uint8_t in the client_wrapper headers
   without including <cstdint>. S is kept for this release's fetcher layout, and
   DRM_MODE_CONNECTOR_SPI is guarded -- upstream guards the USB connector so it
   builds against mesa < 21 and uses the SPI one unguarded a line later, and
   this release's libdrm is 2.4.101, which defines neither (fixes #951)
3. ci: build only the client embedders on this release, since
   flutter-drm-gbm-backend and flutter-drm-eglstream-backend do not compile
   against libdrm 2.4.101
4. flutter-engine: give consumers a package name to depend on (fixes #887)
5. dart: stop baking the builder's path into the snapshots. Backport of dart
   CL 543800
6. drop sourcya-playx-3d-scene

August 29, 2026
1. keep TMPDIR out of the AOT image, which every release libapp.so of an app
   with plugins was carrying

August 28, 2026
1. run the frontend server snapshot that matches the host. Building on an arm64
   host failed before compiling anything, on an architecture mismatch loading
   the VM isolate snapshot
2. replace the rights reservation with an SPDX identifier, and emit SPDX headers
   from the generators (#283)

August 27, 2026
1. drop qemuriscv64 from CI. This release pins clang 14, whose lld cannot link
   RISC-V: the embedder fails before any meta-flutter code is reached, on
   Scrt1.o needing R_RISCV_ALIGN linker relaxation that ld.lld does not
   implement there
2. take the core wayland.xml from the sysroot, which the scanner needs to
   generate bindings that match this release's wayland
3. drop the flutter_tools patch, which never ran. bin/flutter runs a prebuilt
   flutter_tools.snapshot and only recompiles under conditions this build never
   meets
4. ci: clean after an interrupted run rather than before every build, and keep
   the trees that fit

August 26, 2026
1. roll ivi-homescreen v3 to 131cbc37 and restore the wayland-cxx-scanner
   lock-step. This branch was still on the pin from before any of the v3 fixes
   kirkstone picked up
2. provide pugixml-native, and a static libc++ ABI, both real gaps rather than
   anything to work around -- qemuarm64 could not resolve ivi-homescreen at all
3. build code-asset hooks with the target toolchain, and give the cmake-driven
   ones a toolchain of their own
4. build the integration tests and FFI apps in CI, let each app step report on
   its own, and keep the steps running past a sibling's failure
5. packagekit-catalog builds only for x64 and arm64: its hook refuses other
   architectures outright
6. drop flathub-catalog from CI -- appstream is not in this release
7. fix the four things kirkstone needed before spending CI rounds rediscovering
   each one, --target-platform for flutter build bundle among them: without it
   the flutter tool defaults to Android, and a Linux bundle builds an
   AndroidAssetTarget that throws for a missing Android SDK
8. common: report the output of a failed command. run_command logged it with
   bb.note(), which reaches only log.do_* on the builder

August 24, 2026
1. use underscore override syntax throughout. The layer used colon overrides,
   which bitbake 1.46 -- the version this release requires -- cannot parse
2. set S explicitly for the git- and gitsm-fetched recipes, and for the
   integration-test include. The git fetcher unpacks to ${WORKDIR}/git on this
   release while the default S is ${WORKDIR}/${BP}
3. join license names with "&" rather than AND, which is this release's syntax;
   name DejaVu's license BitstreamVera as this release's common-licenses spells
   it; and keep ped on GPL-3.0, the name this release has -- the cleanup had
   renamed it GPL-3.0-or-later, which oe-core master wants and this release does
   not carry at all. A license expression naming a file that is not there fails
   license-no-generic, which is an error rather than a warning
4. add recipes for the ivi-homescreen v3.0 integration tests: ten Flutter
   applications, each driving one embedder subsystem through its platform
   channels, sharing ivi-homescreen-test.inc
5. license: fix the QA warnings and check declarations against source
6. flutter-app: let pub resolve from a workspace root, and skip app recipes on
   32-bit targets -- flutter build bundle accepts only 64-bit Linux target
   platforms
7. build the engine with its own clang on riscv64 too, and apply the fixes
   scarthgap's first CI run found
8. gn-fetcher: keep build output out of the cached tarball, since the sync
   directory is also the build directory; key the fetch on the gclient config so
   a retry is usable; and cap the LLVM builds' parallelism
9. flutter-engine: resolve host fontconfig from fontconfig-native, scope the ABI
   gate's unwinder rule to the bundled clang, and fold the JDK gate into
   upstream's DEPS condition
10. dart-sdk: drop the gn.py options removed in 3.13.1
11. ci: build this branch on demand on its own tree and without meta-drm, and
    clone openembedded-core, bitbake and meta-yocto from GitHub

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
