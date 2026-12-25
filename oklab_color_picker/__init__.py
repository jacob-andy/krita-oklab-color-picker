#
#  OKLAB Color Picker (OKLAB 拾色器)
#  Author: @画画的小杰
#  License: CC-BY-NC-SA-4.0 (Free for personal & non-commercial sharing only)
#

from krita import DockWidgetFactory, DockWidgetFactoryBase
from builtins import Application
from .oklab_color_picker import OklabColorPickerDocker

Application.addDockWidgetFactory(
    DockWidgetFactory(
        "oklab_color_picker",
        DockWidgetFactoryBase.DockPosition.DockRight,
        OklabColorPickerDocker,
    )
)
