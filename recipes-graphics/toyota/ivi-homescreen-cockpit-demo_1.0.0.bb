#
# Copyright (c) 2020-2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "cockpit_demo"
DESCRIPTION = "A cockpit demo for driving ivi-homescreen from an LLM, offering both the \
generic verbs derived from the semantics tree and tools the application \
declares for itself."

# An example rather than a test, but the same revision and build as the test
# apps.  Depends on packages/ihs_mcp_app_tools by path from the same checkout.

PUBSPEC_APPNAME = "cockpit_demo"
FLUTTER_APPLICATION_DIR = "examples"
require ivi-homescreen-test.inc
