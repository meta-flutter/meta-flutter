# depsvendor.py

Generates a BitBake `.inc` from a gclient `DEPS` file, so each dependency
goes through `do_fetch` with a pinned revision or checksum.  No
`gclient sync`, no depot_tools fetch, no repacked tarball.

    python3 tools/depsvendor/depsvendor.py <bpn>-deps.json --recipe <bpn>_<pv>.bb

Reads `SRCREV` from the recipe, or takes `--rev`.  Writes `<bpn>-deps.inc`
beside the config.  Other options:

- `--list`: print what `DEPS` selects, excludes ignored, and write nothing
- `--style old`: `_append` syntax, for dunfell
- `-o`: another output path

The network is used at generation time only: `DEPS` files, CIPD version
lookups, and the first bytes of each gcs object.

## Config

    {
      "url": "https://pdfium.googlesource.com/pdfium.git",
      "custom_vars": { "checkout_configuration": "small" },
      "exclude": {
        "third_party/rust-toolchain": "enable_rust is false"
      },
      "hooks": {
        "lastchange": "run",
        "test_fonts": "skip: fonts for pdfium's tests"
      }
    }

- `url`: the solution, as in `.gclient`
- `custom_vars`: as in `.gclient`
- `exclude`: path to reason.  Dropped from the fetch
- `hooks`: every hook `DEPS` selects, `run` or `skip: <reason>`
- `optional`: group name to paths.  Fetched only when the recipe lists the
  group in `DEPS_VENDOR_OPTIONAL`.  cipd and gcs dependencies only
- `checkout_os`, `checkout_cpu`: default `["linux"]`, `["x64"]`
- `hosts`: build hosts to resolve for, default `["x64", "arm64"]`

Generation fails when:

- an `exclude` or `optional` path matches nothing
- `DEPS` selects a hook the config does not list, or the config lists one
  `DEPS` does not select
- `custom_vars` names a variable `DEPS` does not have
- a git or gcs dependency differs between hosts.  cipd packages may differ

So a version bump cannot add, drop or rename a dependency unseen.

## Recipe

    SRC_URI = "git://host/repo.git;protocol=https;nobranch=1;lfs=0;destsuffix=${DEPS_VENDOR_DIR}"
    require <bpn>-deps.inc
    inherit deps-vendor

`deps-vendor.bbclass` sets `BB_GIT_SHALLOW`, so each repository is one
commit in `DL_DIR`.  It skips the recipe when the fragment and `SRCREV`
disagree.  It writes `gclient_args.gni` and runs the kept hooks at the
end of `do_unpack`.  Hooks have no network there.
It also does what the cipd client does after an unpack: writes version files,
and restores symlinks that `bsdunzip` skips.

## Finding excludes

Build once with nothing excluded.  In the build directory, gn lists the
files it read in `build.ninja.d`, and `ninja -t deps` lists what the
compiler read.  A dependency in neither is a candidate.  Scripts run by
ninja actions or by hooks show up in neither, so rebuild and compare the
output before keeping an exclude, with every `PACKAGECONFIG` the recipe
supports.
