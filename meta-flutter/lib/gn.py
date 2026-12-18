"""
BitBake 'Fetch' implementations

This fetcher is created for gclient.
The main target is flutter-engine, so for other gclient projects, this fetcher might not work.

Copyright (c) 2020-2022 Woven Alpha, Inc
Copyright (c) 2023-2025 Joel Winarske

SPDX-License-Identifier: MIT
"""

import os
import bb
import hashlib
import json
import multiprocessing
import subprocess
import urllib
from   bb.fetch2 import FetchMethod
from   bb.fetch2 import FetchError
from   bb.fetch2 import UnpackError
from   bb.fetch2 import logger
from   bb.fetch2 import runfetchcmd


def _to_gclient_dict(d):
    """
    Serialize a Python dict to a gclient-spec-safe string.
    """
    return json.dumps(d).replace("null", "None")

class GN(FetchMethod):
    """Class to fetch urls via 'wget'"""
    def supports(self, ud, d):
        """
        Check to see if a given url can be fetched with gn.
        """
        return ud.type in ['gn']

    def recommends_checksum(self, urldata):
        return False

    def urldata_init(self, ud, d):
        # syntax: gn://<URL>;gn_name=<NAME>;destdir=<D>;protocol=<PROTO>
        name = ud.parm.get("gn_name", ".")
        ud.destdir = ud.parm.get("destdir", d.getVar("S"))
        proto = ud.parm.get("protocol", "https")

        ud.basename = "*"

        uri = ud.url.split(';')[0].replace('gn://', f'{proto}://')

        deps_file = d.getVar("GN_DEPS_FILE")
        custom_vars = d.getVar("GN_CUSTOM_VARS")
        custom_deps = d.getVar("GN_CUSTOM_DEPS")

        extra_custom_deps_str = d.getVar("GN_EXTRA_CUSTOM_DEPS") or "{}"
        try:
            import ast
            extra_custom_deps = ast.literal_eval(extra_custom_deps_str)
        except Exception:
            bb.warn(f"GN_EXTRA_CUSTOM_DEPS could not be parsed, ignoring: {extra_custom_deps_str}")
            extra_custom_deps = {}

        try:
            import ast as _ast
            base_custom_deps = _ast.literal_eval(custom_deps) if custom_deps.strip() != "{}" else {}
        except Exception:
            base_custom_deps = {}

        merged_custom_deps = {**base_custom_deps, **extra_custom_deps}
        merged_custom_deps_str = _to_gclient_dict(merged_custom_deps)

        gclient_config = f'''solutions = [
  {{
    "name": "{name}",
    "url": "{uri}",
    "deps_file": "{deps_file}",
    "managed": False,
    "custom_deps": {merged_custom_deps_str},
    "custom_vars": {custom_vars},
  }},
]'''

        srcrev = d.getVar("SRCREV")

        ud.syncpath = ud.parm.get("gclientdir", d.getVar("S"))

        sync_opt = d.getVar("EXTRA_GN_SYNC")
        deps_sed_patches = d.getVar("GN_DEPS_SED_PATCHES") or ""

        # Paths, relative to the sync directory, that must never enter the
        # tarball. See packcmd below for why.
        pack_excludes = (d.getVar("GN_PACK_EXCLUDES") or "").split()

        # The gclient config and sync args change what ends up in the tree, so
        # they have to be part of the cache key -- otherwise two recipes (or one
        # recipe before and after a config change) collide on the same tarball.
        #
        # FETCHER_REVISION covers changes to how this fetcher builds the tree
        # rather than to what the recipe asked for. Bump it when a change alters
        # the tarball's contents for an unchanged config, or every DL_DIR and
        # premirror already holding a tarball keeps serving the old tree and the
        # change never takes effect. v2: the DEPS patch commit's dates come from
        # the upstream commit instead of the clock (#271).
        fetcher_revision = "v2"
        config_key = f"{fetcher_revision}\n{gclient_config}\n{sync_opt}\n{deps_sed_patches}\n{' '.join(pack_excludes)}"
        config_hash = hashlib.sha256(config_key.encode("utf-8")).hexdigest()[:12]

        # BPN, not PN: dart-sdk, dart-sdk-native and nativesdk-dart-sdk sync
        # the same tree, and the config hash already tells variants apart when
        # their gclient config does differ.
        ud.localfile = d.getVar("BPN") + '-' + d.getVar("PV") + "-" + srcrev + "-" + config_hash + ".tar.bz2"
        ud.localpath = os.path.join(d.getVar("WORKDIR"), ud.localfile)

        ud.trying_to_fetch_with_gclient = False

        curl_ca_bundle = d.getVar('CURL_CA_BUNDLE')
        bb_number_threads = d.getVar("BB_NUMBER_THREADS", multiprocessing.cpu_count()).strip()

        depot_tools_path = d.getVar("DEPOT_TOOLS")
        python3_folder = os.path.join(depot_tools_path, d.getVar("PYTHON3_PATH"))
        vpython_virtualenv_root = d.getVar("VPYTHON_VIRTUALENV_ROOT")
        depot_tools_xdg_config_home = d.getVar("DEPOT_TOOLS_XDG_CONFIG_HOME")

        srcdir = d.getVar("S")

        enter_solution = ""
        leave_solution = ""

        if deps_sed_patches.strip():
            # gclient checks the solution out at <syncpath>/<gn_name>. The
            # patch commit exists only locally, so it has to be made there:
            # made in syncpath, gclient asks the remote for it and fails.
            if name != ".":
                enter_solution = f'mkdir -p "{name}" && cd "{name}" && '
                leave_solution = f'&& cd "{ud.syncpath}" '
            heredoc_cmds = []
            for expr in deps_sed_patches.strip().splitlines():
                expr = expr.strip()
                if not expr:
                    continue
                if "|" not in expr:
                    bb.warn(f"GN_DEPS_SED_PATCHES entry missing '|' separator, skipping: {expr}")
                    continue
                old_str, new_str = expr.split("|", 1)
                # Escape any double quotes in old/new (rare but safe).
                old_dq = old_str.replace('"', '\\\"'  )
                new_dq = new_str.replace('"', '\\\"'  )
                heredoc_cmds.append(
                    f"(python3 << 'PATCHEOF'\n"
                    f'c = open("DEPS").read()\n'
                    f'c = c.replace("{old_dq}", "{new_dq}")\n'
                    f'open("DEPS", "w").write(c)\n'
                    f"PATCHEOF\n)"
                )
            patch_cmds = " && ".join(heredoc_cmds)
            # The commit's dates are taken from the upstream commit we just
            # checked out, not from the clock. flutter/tools/gn passes
            # "git rev-parse HEAD" to gn as engine_version, which the engine
            # compiles in as FLUTTER_ENGINE_VERSION, so a clock-dependent SHA
            # here makes the engine binary clock-dependent too: two hosts that
            # fetch at different times produce different libflutter_engine.so.
            # Measured on 3.47.5, that was the only thing standing between two
            # machines and a byte-identical engine. See #271.
            patch_and_commit = (
                f" && {patch_cmds} "
                f"&& git add DEPS "
                f"&& GIT_AUTHOR_DATE=\"$(git log -1 --format=%cd --date=raw FETCH_HEAD)\" "
                f"GIT_COMMITTER_DATE=\"$(git log -1 --format=%cd --date=raw FETCH_HEAD)\" "
                f"git -c user.email=\"yocto@build\" -c user.name=\"yocto\" "
                f"commit -m \"fix: restore DEPS condition for cross-compile host\" "
            )
            # Use HEAD as the gclient revision so it doesn't reset the change.
            gclient_revision = f'$(git -C "{name}" rev-parse HEAD)'
        else:
            patch_and_commit = ""
            gclient_revision = srcrev

        ud.basecmd = f'export DEPOT_TOOLS_UPDATE=0; \
            export XDG_CONFIG_HOME={depot_tools_xdg_config_home}; \
            export CURL_CA_BUNDLE={curl_ca_bundle}; \
            export PATH="{depot_tools_path}:{python3_folder}:$PATH"; \
            rm -rf {vpython_virtualenv_root} ||true; \
            mkdir -p {vpython_virtualenv_root}; \
            export VPYTHON_VIRTUALENV_ROOT="{vpython_virtualenv_root}"; \
            cd "{ud.syncpath}"; \
            {enter_solution}git init . \
            && (git remote add origin {uri} || git remote set-url origin {uri}) \
            && git fetch origin {srcrev} --depth=1 --no-tags \
            && git checkout FETCH_HEAD \
            {patch_and_commit}{leave_solution}\
            && gclient config --spec \'{gclient_config}\' \
            && gclient sync --force {sync_opt} --revision {gclient_revision} -j {bb_number_threads} -v'


        dl_dir = d.getVar("DL_DIR")

        # The sync directory is also the build directory, so after a build it
        # holds the gn output tree alongside the sources. A refetch syncs into
        # that populated tree and, without this, tars the lot: an engine
        # tarball measured 5.2GB against 2.2GB clean, 4.8GB of it
        # engine/src/out. The artifact is then wrong rather than absent, and
        # unpacking one hands ninja prebuilt targets, so do_compile can no-op
        # and ship output from an earlier build. It can also reach a shared
        # mirror, since the tarball is what PREMIRRORS serve.
        ud.excludecmd = " ".join(f"--exclude={e}" for e in pack_excludes)
        # Clearing the same paths before the sync keeps a retained partial tree
        # clean, rather than relying on the pack step to filter it afterwards.
        ud.precleancmd = " ".join(f"rm -rf {e};" for e in pack_excludes)

        # pack the source code into a tarball
        # remove the source directory after packing
        # move the tarball to the download directory
        ud.packcmd = f'tar -I "pbzip2 -p{bb_number_threads}" {ud.excludecmd} -cf {ud.localpath} ./; \
            rm -rf {srcdir}; \
            mv {ud.localpath} {dl_dir}/'

    def _rungnclient(self, ud, d, quiet):
        bb.utils.mkdirhier(ud.syncpath)
        os.chdir(ud.syncpath)

        # A retained tree from a failed sync, or one left by a build, still has
        # its output directory. Remove it before syncing so the tree that gets
        # packed is sources only.
        if ud.precleancmd:
            logger.debug2(f'Clearing build output using command "{ud.precleancmd}"')
            runfetchcmd(ud.precleancmd, d, quiet, workdir=ud.syncpath)

        ud.trying_to_fetch_with_gclient = True

        logger.debug2(f'Fetching {ud.url} using command "{ud.basecmd}"')
        bb.fetch2.check_network_access(d, ud.basecmd, ud.url)
        runfetchcmd(ud.basecmd, d, quiet, workdir=None)

        logger.debug2(f'Packing {ud.url} using command "{ud.packcmd}"')
        runfetchcmd(ud.packcmd, d, quiet, workdir=None)

        ud.trying_to_fetch_with_gclient = False

    def localpath(self, ud, d):
        """
        Return the local filename of a given url assuming a successful fetch.
        Can also setup variables in urldata for use in go (saving code duplication
        and duplicate code execution)
        """
        return os.path.join(d.getVar("DL_DIR"), ud.localfile)

    def download(self, ud, d):
        """Fetch urls"""
        # If tar.bz2 exists, skip
        if os.access(ud.localpath, os.R_OK):
            return True

        uri = ud.url.split(";")[0]

        self._rungnclient(ud, d, False)

        # Sanity check since wget can pretend it succeed when it didn't
        # Also, this used to happen if sourceforge sent us to the mirror page
        if not os.path.exists(ud.localpath):
            raise FetchError(f'The fetch command returned success for url {uri} but {ud.localpath} does note exist?!', uri)

        if os.path.getsize(ud.localpath) == 0:
            os.remove(ud.localpath)
            raise FetchError(f'The fetch of {uri} resulted in a zero size file?! Deleting and failing since this is not right.', uri)

        return True

    def unpack(self, ud, workdir, d):
        file = ud.localpath

        bb_number_threads = d.getVar("BB_NUMBER_THREADS", multiprocessing.cpu_count()).strip()
        cmd = f'pbzip2 -dc -p{bb_number_threads} {file} | tar x --no-same-owner -f -'
        unpackdir = os.path.join(workdir, ud.destdir)
        bb.utils.mkdirhier(unpackdir)
        path = d.getVar('PATH')
        if path:
            cmd = f'PATH="{path}" {cmd}'
        bb.note("Unpacking {file} to {unpackdir}")
        try:
            subprocess.check_output(cmd, shell=True, cwd=unpackdir,
                                    stderr=subprocess.STDOUT, universal_newlines=True)
        except subprocess.CalledProcessError as e:
            msg = f'Unpack command {cmd} failed with return value {e.returncode}\n{e.stdout}'
            if self._drop_if_corrupt(ud, d, bb_number_threads):
                msg += f'\n{file} failed its integrity test and was removed;' \
                    ' the next build fetches it again'
            raise UnpackError(msg, ud.url)

    def _drop_if_corrupt(self, ud, d, threads):
        # download() trusts any readable tarball in DL_DIR, and each host
        # packs its own, so there is no checksum to catch a damaged one.
        # Without this a bad file fails do_unpack on every build until
        # someone runs cleanall. Test only after a failed unpack, so the
        # happy path costs nothing, and remove only on a failed test: a
        # full disk or a missing tool must not cost a good 2-5 GB tarball.
        # See #1276.
        file = ud.localpath
        if not os.path.isfile(file):
            return False
        cmd = f'pbzip2 -t -p{threads} {file}'
        path = d.getVar('PATH')
        if path:
            cmd = f'PATH="{path}" {cmd}'
        try:
            subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT,
                                    universal_newlines=True)
            return False
        except subprocess.CalledProcessError as e:
            # pbzip2 exits 2 on a bad archive. Anything else, such as 127
            # for a missing pbzip2, says nothing about the file.
            if e.returncode != 2:
                return False
        lf = bb.utils.lockfile(ud.lockfile)
        try:
            bb.utils.remove(file)
            bb.utils.remove(ud.donestamp)
        finally:
            bb.utils.unlockfile(lf)
        # do_fetch's stamp is still valid, so the next build would rerun only
        # do_unpack and find no file. Drop the stamp, as do_clean does; the
        # task hash stays the same, so sstate is unaffected.
        stamp = d.getVar('STAMP')
        if stamp:
            bb.utils.remove(f'{stamp}.do_fetch.*')
        return True


    def clean(self, ud, d):
        # If an error occurs during the gclient sync, we aim to retain the partial sync directory.
        # This helps prevent the need to re-fetch a large amount of source code only to encounter the same network issue again.
        # The sync directory can grow up to 14GB.
        # However, it will still be deleted when running bitbake -c cleanall.
        if not ud.trying_to_fetch_with_gclient:
            bb.utils.remove(ud.syncpath, recurse=True)
        bb.utils.remove(ud.localpath, recurse=True)

    def checkstatus(self, fetch, ud, d, try_again=True):
        return True

    def latest_versionstring(self, ud, d):
        """
        Manipulate the URL and try to obtain the latest package version

        sanity check to ensure same name and type.
        """
        return ("", '')
