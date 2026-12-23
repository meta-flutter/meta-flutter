#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_ml_model_downloader_example"
DESCRIPTION = "Demonstrates how to use the firebase_ml_model_downloader plugin."
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=93a5f7c47732566fb2849f7dcddabeaf"

SRCREV = "d41e30a808b47458d7ebd402862bcd55d8563ccb"
SRC_URI = "git://github.com/firebase/flutterfire.git;lfs=0;branch=master;protocol=https"

PUBSPEC_APPNAME = "firebase_ml_model_downloader_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-flutterfire-packages-firebase-ml-model-downloader-firebase-ml-model-downloader-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "packages/firebase_ml_model_downloader/firebase_ml_model_downloader/example"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://firebase-flutterfire-packages-firebase-ml-model-downloader-firebase-ml-model-downloader-example-pubspec.lock"
require firebase-flutterfire-packages-firebase-ml-model-downloader-firebase-ml-model-downloader-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "firebase-flutterfire-packages-firebase-ml-model-downloader-firebase-ml-model-downloader-example-pubspec.lock"
SRC_URI += "file://firebase-flutterfire-packages-firebase-ml-model-downloader-firebase-ml-model-downloader-example-pubspec_overrides.yaml"
PUBSPEC_OVERRIDES_FILE = "firebase-flutterfire-packages-firebase-ml-model-downloader-firebase-ml-model-downloader-example-pubspec_overrides.yaml"
