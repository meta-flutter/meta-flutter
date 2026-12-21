#
# Copyright (c) 2020-2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "Toyota IVI Homescreen v3.0 - AGL variant"

require ivi-homescreen-v3.inc

PACKAGECONFIG ??= "\
    backend-wayland-egl \
    egl-3d \
    egl-transparency \
    egl-multisample \
    \
    client-xdg \
    client-agl-shell \
    \
    ${@bb.utils.contains('DISTRO_FEATURES', 'systemd', 'wdt_systemd', '', d)} \
    \
    lto \
    \
    plugin-common \
    nav_render_view \
    \
    audioplayer_linux \
    go_router \
    url_launcher \
    "

# Opt in to the ihs_vss_location source, with AGL's KUKSA databroker:
#   PACKAGECONFIG:append:pn-flutter-auto = " vss-location"
