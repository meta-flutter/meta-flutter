#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "network_info_plus_example"
DESCRIPTION = "Demonstrates how to use the network_info_plus plugin."
AUTHOR = "Flutter Community"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=aaa4daf7a83c6896af2c007b59db56e4"

SRCREV = "907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf"
SRC_URI = "git://github.com/fluttercommunity/plus_plugins.git;lfs=1;branch=main;protocol=https"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "network_info_plus_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "fluttercommunity-plus-plugins-packages-network-info-plus-network-info-plus-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "packages/network_info_plus/network_info_plus/example"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://fluttercommunity-plus-plugins-packages-network-info-plus-network-info-plus-example-pubspec.lock"
require fluttercommunity-plus-plugins-packages-network-info-plus-network-info-plus-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "fluttercommunity-plus-plugins-packages-network-info-plus-network-info-plus-example-pubspec.lock"
SRC_URI += "file://fluttercommunity-plus-plugins-packages-network-info-plus-network-info-plus-example-pubspec_overrides.yaml"
PUBSPEC_OVERRIDES_FILE = "fluttercommunity-plus-plugins-packages-network-info-plus-network-info-plus-example-pubspec_overrides.yaml"
