# Writing a Flutter app recipe

A recipe for your own app, one that is not in `flutter-apps.json`.  The
roll writes the recipes in meta-flutter-apps the same way; use any of them
as a second example.

An app's pub dependencies come through SRC_URI, with checksums, from a
fragment that `tools/pubvendor/pubvendor.py` generates from the app's
`pubspec.lock`.  There is no other path: an app recipe without
`inherit pub-cache` fails to parse.  do_fetch is the only task with the
network, so the build works from a mirror with `BB_NO_NETWORK`.

## 1. Resolve the lockfile under the layer's SDK

The layer pins one Flutter release, `FLUTTER_SDK_TAG` in
`meta-flutter/conf/include/flutter-version.inc`.  The lockfile has to hold
under that release: the build runs
`flutter pub get --offline --enforce-lockfile`, which fails on a lockfile
resolved under another SDK.  The SDK pins some packages exactly,
flutter_test pins test_api, and they move between releases.

With that Flutter release on PATH, in the directory pub resolves from
(the app, or the workspace root for a `resolution: workspace` member):

    flutter pub get --enforce-lockfile   # keeps your lockfile if it holds
    flutter pub get                      # otherwise, resolves a new one

Commit the result to the app.  An app with no `pubspec.lock` needs the
second command; the build never resolves one.

## 2. Generate the fragment

    python3 tools/pubvendor/pubvendor.py \
        -i path/to/app/pubspec.lock -o recipes-apps/myapp/myapp-pubcache.inc
    cp path/to/app/pubspec.lock recipes-apps/myapp/myapp-pubspec.lock

`--style old` on dunfell.  The fragment records the lockfile's sha256
(`PUBSPEC_LOCK_SHA256`), and the build fails when the two drift apart, so
regenerate both together.

What it covers:

- hosted packages, from pub.dev or any other hosted URL in the lockfile.
  A private pub server needs credentials the bitbake fetcher can use,
  such as `~/.netrc`.
- git packages, at the lockfile's `resolved-ref`.  ssh and scp-style URLs
  work if the builder can reach them.
- path packages are not fetched; they have to be inside the recipe's
  source tree.
- sdk packages come from the SDK.

## 3. The recipe

    SUMMARY = "My app"
    LICENSE = "CLOSED"

    SRC_URI = "git://git.example.com/myapp.git;protocol=https;branch=main"
    SRCREV = "..."

    PUBSPEC_APPNAME = "myapp"
    FLUTTER_APPLICATION_PATH = ""

    inherit flutter-app

    FILESEXTRAPATHS:prepend := "${THISDIR}:"
    SRC_URI += "file://myapp-pubspec.lock"
    require myapp-pubcache.inc
    inherit pub-cache
    PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
    PUBSPEC_LOCK_FILE = "myapp-pubspec.lock"

- `PUBSPEC_APPNAME`: the `name:` in pubspec.yaml; the build checks it.
- `FLUTTER_APPLICATION_PATH`: the app's directory, relative to `S`.
- `PUBSPEC_APP_DIR`: where pub resolves.  For a workspace member that is
  the workspace root.  A recipe that also inherits `flutter-app-native`
  points `FLUTTER_PUB_ROOT` at the same directory, relative to `S`; the
  hook settings go into that pubspec.yaml.
- `PUBSPEC_OVERRIDES_FILE`: a `pubspec_overrides.yaml` to install beside
  the lockfile, also in SRC_URI.  A melos repo without a pub workspace
  needs one: it is what `melos bootstrap` would write, pointing each
  package at the in-repo copy of its siblings.  Resolve with it in place.

The rest of the app variables are in the README table.  Add the app and an
embedder to `IMAGE_INSTALL`.

## 4. Native code

An app whose packages carry `hook/build.dart` (native assets) inherits
`flutter-app-native` before `flutter-app`.  Hooks build from source with
the target toolchain in do_compile, which has no network: a hook that
downloads a prebuilt fails.  `FLUTTER_NATIVE_USER_DEFINES` passes hook
settings, such as building sqlite3 against the system library.  See
[native-assets.md](native-assets.md).

A hook that builds with cargo needs `FLUTTER_NATIVE_CARGO = "1"` and its
crates in SRC_URI, as `<recipe>-crates.inc`.  After `flutter pub get` in
the pub root, generate it with the roll's code:

    python3 -c 'import sys; sys.path.insert(0, "tools"); import create_recipes as c; c.generate_crates_inc("path/to/pub/root", "myapp", "recipes-apps/myapp")'

and `require myapp-crates.inc` beside the pubcache.inc.

## 5. Check it builds offline

    bitbake --runall=fetch myapp
    BB_NO_NETWORK=1 bitbake myapp

A dependency the fragment does not declare fails here rather than on a
builder without network.

## When the layer's SDK moves

A Flutter roll can break a lockfile that held under the previous release:
do_pub_get_offline fails with pub's reason.  Repeat steps 1 and 2 under
the new release.

## Migrating a recipe from the pub cache archive

Up to January 2027, common.inc also ran `flutter pub get` with the network
in do_archive_pub_cache and kept the result as a tarball in DL_DIR.  That
path is gone (#1330).  A recipe that used it fails to parse until it
follows steps 1 to 3.

| Old | Now |
|---|---|
| no `inherit pub-cache` | steps 1 to 3 |
| `PUBSPEC_IGNORE_LOCKFILE` | remove it; ship a lockfile that holds |
| `PUB_CACHE_EXTRA_ARCHIVE_CMD` with `melos bootstrap` | `PUBSPEC_OVERRIDES_FILE` |
| `PUB_CACHE_EXTRA_ARCHIVE_CMD`, anything else | run it before step 1 and commit what it writes, or patch the source |
| `PUB_CACHE_EXTRA_ARCHIVE_PATH` | remove it |
| a task ordered `before do_archive_pub_cache` | `before do_install_pubspec_lock` |
| `do_compile[network]` for a hook that downloads | not supported; build the hook from source |
| cargo crates vendored by the archive | `<recipe>-crates.inc`, step 4 |

`flutter-pub-cache-*.tar.bz2` files left in DL_DIR are no longer read and
can be deleted.
