#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "cloud_functions_ffi_example"
DESCRIPTION = "Minimal cloud_functions app for desktop Linux. Calls a callable \
named echo."

FLUTTER_APPLICATION_PATH = "packages/cloud_functions_ffi/example"
PUBSPEC_APPNAME = "cloud_functions_ffi_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "cloud-functions-ffi-example"
FIREBASE_FFI_PRODUCTS = "auth database functions"

require firebase-ffi.inc
