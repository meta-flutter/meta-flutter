#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_remote_config_ffi_example"
DESCRIPTION = "Minimal firebase_remote_config app for desktop Linux. Sets a \
default, fetches, and shows whichever value wins."

FLUTTER_APPLICATION_PATH = "packages/firebase_remote_config_ffi/example"
PUBSPEC_APPNAME = "firebase_remote_config_ffi_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-remote-config-ffi-example"
FIREBASE_FFI_PRODUCTS = "auth database remote_config"

require firebase-ffi.inc
