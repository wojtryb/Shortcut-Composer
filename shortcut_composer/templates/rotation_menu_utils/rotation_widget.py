# SPDX-FileCopyrightText: © 2022-2026 Wojciech Trybus <wojtryb@gmail.com>
# SPDX-License-Identifier: GPL-3.0-or-later

from typing import TypeVar, Generic

from PyQt.QtCore import Qt
from PyQt.QtGui import QPaintEvent

from api_krita.pyqt import Painter, AnimatedWidget, BaseWidget, is_wayland
from composer_utils import Config
from .rotation_widget_utils import RotationPainter, WidgetState
from .rotation_config import RotationConfig
from .rotation_style import RotationStyle

T = TypeVar('T')


class RotationWidget(AnimatedWidget, BaseWidget, Generic[T]):
    """PyQt widget for selecting an angle."""

    def __init__(
        self,
        config: RotationConfig,
        style: RotationStyle,
        parent=None
    ) -> None:
        AnimatedWidget.__init__(
            self,
            animation_time_s=Config.PIE_ANIMATION_TIME.read(),
            fps_limit=Config.FPS_LIMIT.read(),
            parent=parent)

        self._config = config
        self._style = style

        self.state = WidgetState()

        self._config.register_callback(self._resize)
        self._resize()

        self.setAcceptDrops(True)
        if is_wayland():
            # Wayland compositors ignore the position requested for
            # a toplevel window. A popup anchored to a parent window
            # is the only way to display the widget under the cursor.
            self.setWindowFlags((
                Qt.WindowType.Popup |
                Qt.WindowType.FramelessWindowHint |
                Qt.WindowType.NoDropShadowWindowHint))
        else:
            self.setWindowFlags((
                self.windowFlags() |
                Qt.WindowType.Tool |
                Qt.WindowType.FramelessWindowHint |
                Qt.WindowType.WindowStaysOnTopHint |
                Qt.WindowType.NoDropShadowWindowHint))
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("background: transparent;")
        # Name can be used by window compositor although the bar is hidden
        self.setWindowTitle("Rotation Widget")

        self._rotation_painter = RotationPainter(style=self._style)

    def paintEvent(self, event: QPaintEvent) -> None:
        """Paint the entire widget using the Painter wrapper."""
        with Painter(self, event) as painter:
            self._rotation_painter.paint(
                painter=painter,
                state=self.state)

    def _resize(self) -> None:
        """Change the widget window to value required by its configuration."""
        self.resize(self._diameter, self._diameter)

    @property
    def _diameter(self) -> int:
        """Diameter being both width and height of the widget."""
        diameter = self._style.widget_radius * 2
        # make sure there is a place for settings button
        return max(diameter, self._style.settings_button_radius*2)
