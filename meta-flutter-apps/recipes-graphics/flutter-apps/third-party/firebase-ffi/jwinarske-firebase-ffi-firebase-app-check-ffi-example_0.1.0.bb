#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_app_check_ffi_example"
DESCRIPTION = "Minimal firebase_app_check app for desktop Linux. Registers a \
provider that supplies its own token."

FLUTTER_APPLICATION_PATH = "packages/firebase_app_check_ffi/example"
PUBSPEC_APPNAME = "firebase_app_check_ffi_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-app-check-ffi-example"
FIREBASE_FFI_PRODUCTS = "auth database app_check"

require firebase-ffi.inc
