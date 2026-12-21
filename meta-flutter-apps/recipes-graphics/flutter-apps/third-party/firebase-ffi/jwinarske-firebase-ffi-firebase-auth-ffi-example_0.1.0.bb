#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_auth_ffi_example"
DESCRIPTION = "Minimal firebase_auth app for desktop Linux. Signs in \
anonymously and shows the uid."

FLUTTER_APPLICATION_PATH = "packages/firebase_auth_ffi/example"
PUBSPEC_APPNAME = "firebase_auth_ffi_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-auth-ffi-example"
FIREBASE_FFI_PRODUCTS = "auth database"

require firebase-ffi.inc
