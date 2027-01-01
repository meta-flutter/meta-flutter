# Host tar with the CVE-2025-45582 fix (Ubuntu 22.04 tar 1.34+dfsg-1ubuntu0.1.22.04.7
# and later) calls openat2 through syscall(). This release's pseudo neither
# wraps nor refuses it, so the directory fd tar gets back is one pseudo never
# saw, and the next *at() call relative to it fails with EFAULT:
#
#   got *at() syscall for unknown directory, fd 4
#   tar: ./usr/share: Cannot mkdir: Bad address
#
# Every do_package copy runs that tar under pseudo. Upstream pseudo returns
# ENOSYS for it since 472c897, and tar falls back to openat.
FILESEXTRAPATHS_prepend := "${THISDIR}/pseudo:"
SRC_URI += "file://0001-ports-linux-pseudo_wrappers-Avoid-openat2-usage-via-.patch"
