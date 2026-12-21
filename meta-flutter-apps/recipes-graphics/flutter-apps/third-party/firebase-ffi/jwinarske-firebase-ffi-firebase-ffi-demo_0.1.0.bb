#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#
SUMMARY = "firebase_ffi_demo"
DESCRIPTION = "Firebase workbench for embedded Linux: sign in, browse and edit \
the Realtime Database, move objects in and out of Storage, call a function, \
read Remote Config and mint an App Check token, through the ordinary \
FlutterFire plugins over firebase_ffi's Linux implementations."

FLUTTER_APPLICATION_PATH = "example"
PUBSPEC_APPNAME = "firebase_ffi_demo"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-ffi-demo"
FIREBASE_FFI_PRODUCTS = "auth database firestore storage functions remote_config app_check"

# The roll names this app's fragments with its app name, as "example" alone
# does not say which app it is.
PUBVENDOR_NAME = "jwinarske-firebase-ffi-example-firebase-ffi-demo"

require firebase-ffi.inc
