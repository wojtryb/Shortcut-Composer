# SPDX-FileCopyrightText: © 2022-2026 Wojciech Trybus <wojtryb@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

"""Detect the platform krita is running on."""

from PyQt.QtGui import QGuiApplication


def is_wayland() -> bool:
    """Return True when krita uses the native Wayland platform plugin."""
    return QGuiApplication.platformName().startswith("wayland")
