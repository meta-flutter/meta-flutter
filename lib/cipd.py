# Copyright (C) 2023 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

"""
BitBake 'Fetch' cipd implementation

cipd fetcher supports the SRC_URI with format of:
SRC_URI = "cipd://some.package/somepath;OptionA=xxx;OptionB=xxx;..."

Supported SRC_URI options are:

- name
   The name of the SRC_URI instance

- version
   The CIPD version string

- destsuffix
    The location where CIPD gets extracted to.

- downloadfilename
    The name of the package file in DL_DIR/cipd, in place of one derived
    from the package and version.

- unpack
    "0" copies the package file into destsuffix as is, for a later
    "cipd pkg-deploy", rather than unzipping it.

CIPD_CLIENT, if set, is the cipd client binary to fetch with, in place of
depot_tools' cipd wrapper on PATH. depot-tools-native fetches its own
payload this way, before any depot_tools is staged.
"""

import os
import bb
import subprocess
from   bb.fetch2 import FetchMethod
from   bb.fetch2 import FetchError
from   bb.fetch2 import UnpackError
from   bb.fetch2 import logger
from   bb.fetch2 import runfetchcmd

class CIPD(FetchMethod):
    """Class to fetch cipd packages using depot_tools 'cipd'"""
    def supports(self, ud, d):
        """
        Check to see if a given url can be fetched with cipd.
        """
        return ud.type in ['cipd']

    def recommends_checksum(self, urldata):
        return False

    def urldata_init(self, ud, d):
        ud.basename = "*"
        ud.destsuffix = "" if "destsuffix" not in ud.parm else ud.parm["destsuffix"]
        version = ud.parm["version"]
        ud.dlpath = os.path.join(d.getVar("DL_DIR"),"cipd")
        cipd_package = ud.url.split(";")[0].replace("cipd://", "")
        filename = cipd_package + "_" + version + ".zip"
        ud.localfile = ud.parm.get("downloadfilename",
                                   filename.replace(":", "").replace("/", "_"))

    def localpath(self, ud, d):
        """Return the local filename of a cip url"""
        return os.path.join(ud.dlpath, ud.localfile)

    def download(self, ud, d):
        """Fetch urls"""
        # If cipd package exists, skip download
        if os.access(ud.localpath, os.R_OK):
            return True

        uri = ud.url.split(";")[0]

        bb.utils.mkdirhier(ud.dlpath)
        os.chdir(ud.dlpath)

        client = d.getVar("CIPD_CLIENT")
        if client:
            # The client arrives through the wget fetcher, which does not
            # keep the mode, so run a copy rather than chmod a DL_DIR file.
            exe = os.path.join(d.getVar("WORKDIR"), "cipd-client")
            if not os.access(exe, os.X_OK):
                bb.utils.mkdirhier(os.path.dirname(exe))
                bb.utils.copyfile(client, exe)
                os.chmod(exe, 0o755)
            ud.basecmd = "export XDG_CONFIG_HOME=%s; %s pkg-fetch %s -version %s -out %s" % (
                d.getVar("DEPOT_TOOLS_XDG_CONFIG_HOME") or d.getVar("WORKDIR"),
                exe,
                ud.url.split(";")[0].replace("cipd://", ""),
                ud.parm["version"],
                ud.localpath)
            logger.debug2("Fetching %s using command '%s'" % (ud.url, ud.basecmd))
            runfetchcmd(ud.basecmd, d, False, workdir=None)
            return self._check(ud, uri)

        ud.basecmd = "export PATH=\"%s:${PATH}\"; \
            export XDG_CONFIG_HOME=%s; \
            export DEPOT_TOOLS_UPDATE=0; \
            export CURL_CA_BUNDLE=%s; \
            cipd pkg-fetch %s -version %s -out %s" % (
            d.getVar("DEPOT_TOOLS"),
            d.getVar("DEPOT_TOOLS_XDG_CONFIG_HOME"),
            d.getVar('CURL_CA_BUNDLE'),
            ud.url.split(";")[0].replace("cipd://", ""),
            ud.parm["version"],
            ud.localpath)

        logger.debug2("Fetching %s using command '%s'" % (ud.url, ud.basecmd))
        runfetchcmd(ud.basecmd, d, False, workdir=None)
        return self._check(ud, uri)

    def _check(self, ud, uri):
        if not os.path.exists(ud.localpath):
            raise FetchError("The fetch command returned success for url %s but %s doesn't exist?!" % (uri, ud.localpath), uri)

        if os.path.getsize(ud.localpath) == 0:
            os.remove(ud.localpath)
            raise FetchError("The fetch of %s resulted in a zero size file. Deleting and failing." % (uri), uri)

        return True

    def unpack(self, ud, workdir, d):
        
        dest_dir = os.path.join(workdir, ud.destsuffix)
        bb.utils.mkdirhier(dest_dir)

        if ud.parm.get("unpack", "1") == "0":
            bb.utils.copyfile(ud.localpath, os.path.join(dest_dir, ud.localfile))
            return

        cmd = 'unzip -o %s -d %s' % (ud.localpath, dest_dir)
        logger.debug2("Unpacking CIPD package %s to %s" % (ud.localpath, dest_dir))
        logger.debug2("%s" % (cmd))
        try:
            subprocess.check_output(cmd, shell=True, cwd=dest_dir,
                                    stderr=subprocess.STDOUT, universal_newlines=True)
        except subprocess.CalledProcessError as e:
            raise UnpackError("Unpack command %s failed with return value %s\n%s" % (cmd, e.returncode, e.stdout), ud.url)

    def clean(self, ud, d):
        logger.debug2("Cleaning CIPD package %s" % (ud.localpath))
        bb.utils.remove(ud.localpath, recurse=True)
