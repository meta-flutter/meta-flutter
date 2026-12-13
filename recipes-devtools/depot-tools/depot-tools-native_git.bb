#
# Copyright (c) 2020-2024 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=dc17b2650f2be2e1a49dac28a7997209"

SRCREV = "fd07034753e903c95c7ccd3419c5a85d61856f67"

# depot_tools bootstraps its tools from CIPD on first use: the cipd client,
# then everything in cipd_manifest.txt into .cipd_bin. This recipe fetches
# the part its consumers use in do_fetch instead, so do_configure needs no
# network:
#
# - the cipd client, which the cipd fetcher and gclient's cipd deps run
# - vpython3, which gclient runs under in the consumers' do_fetch
# - cpython3 into .cipd_bin/3.11, the PYTHON3_PATH python that gn-fetcher
#   puts on PATH for configure and compile
# - luci-auth, which gsutil wraps gcs deps in.  Not logged in, it falls
#   back to a plain download; missing, the dep fails with 127.
#
# Versions are the ones this SRCREV pins: cipd_client_version and its
# .digests, cipd_manifest.txt, and bootstrap/manifest.txt. Recheck all
# three on a roll.
CIPD_CLIENT_VERSION = "git_revision:43615ea9acdcc6c1c213c5c7a30a568fdeb7c3dc"
VPYTHON3_VERSION = "git_revision:c43a96b8aec508b4e026cf2eaa1065ff6a08d3f9"
CPYTHON3_VERSION = "version:2@3.11.8.chromium.35"
LUCI_AUTH_VERSION = "git_revision:9fe5fef212ec9c376f658dce50162514dababfe4"

CIPD_PLATFORM = "${@{'x86_64': 'linux-amd64', 'aarch64': 'linux-arm64'}.get(d.getVar('BUILD_ARCH'), 'linux-' + d.getVar('BUILD_ARCH'))}"

CIPD_CLIENT_FILE = "cipd-client-${CIPD_PLATFORM}-43615ea9"
VPYTHON3_FILE = "cipd-vpython3-${CIPD_PLATFORM}-c43a96b8.pkg"
CPYTHON3_FILE = "cipd-cpython3-${CIPD_PLATFORM}-3.11.8.chromium.35.pkg"
LUCI_AUTH_FILE = "cipd-luci-auth-${CIPD_PLATFORM}-9fe5fef2.pkg"

SRC_URI = "\
    git://chromium.googlesource.com/chromium/tools/depot_tools;protocol=https;branch=main \
    https://chrome-infra-packages.appspot.com/client?platform=${CIPD_PLATFORM}&version=${CIPD_CLIENT_VERSION};downloadfilename=${CIPD_CLIENT_FILE};name=${CIPD_PLATFORM} \
    cipd://infra/tools/luci/vpython3/${CIPD_PLATFORM};version=${VPYTHON3_VERSION};downloadfilename=${VPYTHON3_FILE};unpack=0 \
    cipd://infra/3pp/tools/cpython3/${CIPD_PLATFORM};version=${CPYTHON3_VERSION};downloadfilename=${CPYTHON3_FILE};unpack=0 \
    cipd://infra/tools/luci-auth/${CIPD_PLATFORM};version=${LUCI_AUTH_VERSION};downloadfilename=${LUCI_AUTH_FILE};unpack=0 \
"

SRC_URI[linux-amd64.sha256sum] = "7296d878d6ef509e59838769b79b29d7cc76a4a97f0678c5376ac26190924ec7"
SRC_URI[linux-arm64.sha256sum] = "89e056dc7779aaaa3257c319566d09697083fd5a853ccccd207532e418f01e7b"

# The cipd:// entries are fetched with the client above, which fetch2
# downloads first since it comes first in SRC_URI.
CIPD_CLIENT = "${DL_DIR}/${CIPD_CLIENT_FILE}"

python () {
    import cipd
    bb.fetch2.methods.append(cipd.CIPD())
}

inherit native

do_configure() {
    cd ${S}

    install -m 0755 ${UNPACKDIR}/${CIPD_CLIENT_FILE} ${S}/.cipd_client

    # pkg-deploy installs from the local file and records the package the
    # way "cipd ensure" would, so the ensure the vpython3 wrapper runs later
    # finds it current.
    export XDG_CONFIG_HOME=${UNPACKDIR}
    ${S}/.cipd_client pkg-deploy ${UNPACKDIR}/${VPYTHON3_FILE} -root ${S}/.cipd_bin
    ${S}/.cipd_client pkg-deploy ${UNPACKDIR}/${LUCI_AUTH_FILE} -root ${S}/.cipd_bin
    ${S}/.cipd_client pkg-deploy ${UNPACKDIR}/${CPYTHON3_FILE} -root ${S}/.cipd_bin/3.11

    # vpython3 takes .cipd_bin/3.11 as its base python and copies it into
    # its store, and fails on the _current symlink in the deploy state:
    #   failed to create file: .cipd/pkgs/0/_current: ... is a directory
    # Nothing ensures that root, so the state can go.
    rm -rf ${S}/.cipd_bin/3.11/.cipd

    # bootstrap.py writes this; depot_tools' ninja wrapper and the rest of
    # python-bin read it to find python3, and fail without it.
    printf '%s' .cipd_bin/3.11/bin > ${S}/python3_bin_reldir.txt

    # That ensure reads cipd_manifest.txt. Trimmed to its directives,
    # vpython3 and luci-auth it is a no-op, resolved through
    # cipd_manifest.versions, and does not pull the rest of the manifest
    # (other luci tools, reclient) into every consumer's sysroot.
    sed -i -n -e '/^\$/p' -e '/^infra\/tools\/luci\/vpython3\//p' -e '/^infra\/tools\/luci-auth\//p' ${S}/cipd_manifest.txt
}

do_install() {

    install -d ${D}/${datadir}/depot_tools
    cp -rTv ${S}/. ${D}${datadir}/depot_tools
}

INSANE_SKIP:${PN} = "already-stripped"

# vim:set ts=4 sw=4 sts=4 expandtab:
