#
# SPDX-License-Identifier: MIT
#

SUMMARY = "Flutter app whose only plugin is an FFI plugin"
DESCRIPTION = "Proves flutter-app's plugin registrant checks accept an app \
with nothing to register: its one plugin is loaded through dart:ffi, so \
flutter build writes no registrant for it. Built, not run. See \
meta-flutter#908."
AUTHOR = "meta-flutter"
HOMEPAGE = "https://github.com/meta-flutter/meta-flutter"
BUGTRACKER = "https://github.com/meta-flutter/meta-flutter/issues"
SECTION = "graphics"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"

# The app and its plugin sit beside the recipe, as dart-example-hello's
# source does. They exist to exercise the class and have no repository of
# their own to fetch from.
#
# The plugin is a path dependency of the app, ../ffi_plugin, so S holds both
# and FLUTTER_APPLICATION_PATH names the app. With the app as S and an empty
# FLUTTER_APPLICATION_PATH, build_app hands the AOT compile
# ${S}//.dart_tool/package_config.json, and the frontend resolves a path
# outside the app one directory short.
#
# The plugin is what `flutter create --template=plugin_ffi` makes: ffiPlugin
# for linux and no dartPluginClass. flutter lists it in
# .flutter-plugins-dependencies but writes no dart_plugin_registrant.dart,
# so the registrant checks in common.inc and flutter-app.inc have to tell it
# apart from a plugin whose registration went missing.
#
# ffi_plugin_test/pubspec.lock pins the framework's pub dependencies, so a
# roll does not resolve them afresh (#1313). The roll does not regenerate
# it: when Flutter changes those dependencies, --enforce-lockfile fails, and
# `flutter pub get` in ffi_plugin_test with the new SDK rewrites it.
SRC_URI = " \
    file://ffi_plugin_test \
    file://ffi_plugin \
    "

S = "${UNPACKDIR}"

FLUTTER_APPLICATION_PATH = "ffi_plugin_test"
PUBSPEC_APPNAME = "ffi_plugin_test"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "ffi-plugin-test"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://ffi-plugin-test-pubspec.lock"
require ffi-plugin-test-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "ffi-plugin-test-pubspec.lock"

# Unless flutter lists the plugin, the checks see no plugins and the build
# passes without testing anything. flutter writes the list only for a project
# with a platform directory, which is why the app carries linux/.
python ffi_plugin_test_listed() {
    import json
    import os

    path = os.path.join(d.getVar('S'), d.getVar('FLUTTER_APPLICATION_PATH'),
                        '.flutter-plugins-dependencies')
    linux = []
    if os.path.isfile(path):
        with open(path, 'r') as f:
            linux = [p['name'] for p in
                     json.load(f).get('plugins', {}).get('linux', [])]
    if 'ffi_plugin' not in linux:
        bb.fatal('flutter did not list ffi_plugin for linux, so the plugin '
                 'registrant checks were not exercised')
}
do_compile[postfuncs] += "ffi_plugin_test_listed"
