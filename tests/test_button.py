from __future__ import annotations

import sys
from pathlib import Path

import pytest

from msl.qt import Button, Qt, QtCore, QtWidgets, Slot, icon_to_base64, to_qicon


def test_text() -> None:
    b = Button(text="hello")
    assert b.text() == "hello"
    assert b.icon().isNull()
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextOnly


def test_icon() -> None:
    path = Path(__file__).parent / "gamma.png"
    gamma_size = QtCore.QSize(191, 291)

    standard_pixmap = QtWidgets.QStyle.StandardPixmap.SP_DriveNetIcon

    icon = to_qicon(standard_pixmap)
    sizes = icon.availableSizes()
    if sys.platform == "win32":
        assert len(sizes) > 1

    b = Button(icon=standard_pixmap)
    assert b.text() == ""
    assert not b.icon().isNull()
    assert b.iconSize() == sizes[0]
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly

    b = Button(icon=int(standard_pixmap))
    assert b.text() == ""
    assert not b.icon().isNull()
    assert b.iconSize() == sizes[0]
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly

    b = Button(icon=path)
    assert b.text() == ""
    assert not b.icon().isNull()
    assert b.iconSize() == gamma_size
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly

    b = Button(icon=icon_to_base64(to_qicon(path)))
    assert b.text() == ""
    assert not b.icon().isNull()
    assert b.iconSize() == gamma_size
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly


def test_icon_size() -> None:
    standard_pixmap = QtWidgets.QStyle.StandardPixmap.SP_DriveNetIcon

    icon = to_qicon(standard_pixmap)
    sizes = icon.availableSizes()
    if sys.platform == "win32":
        assert len(sizes) > 1

    #
    # specify the size to the to_qicon() function
    #

    b = Button(icon=to_qicon(standard_pixmap))
    assert b.text() == ""
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly
    assert b.iconSize() == sizes[0]

    b = Button(icon=to_qicon(standard_pixmap, size=789))
    assert b.iconSize() == QtCore.QSize(789, 789)

    b = Button(icon=to_qicon(standard_pixmap, size=3.0))
    # specifying a scale factor will use the largest available size
    assert b.iconSize() == QtCore.QSize(3 * sizes[-1].width(), 3 * sizes[-1].height())

    b = Button(icon=to_qicon(standard_pixmap, size=QtCore.QSize(50, 50)))
    assert b.iconSize() == QtCore.QSize(50, 50)

    for size in [(256,), (256, 256, 256)]:
        with pytest.raises(TypeError, match=r"QSize"):
            _ = Button(icon=to_qicon(standard_pixmap, size=size))  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]

    #
    # use the icon_size kwarg
    #

    b = Button(icon=to_qicon(standard_pixmap), icon_size=1234)
    assert b.iconSize() == QtCore.QSize(1234, 1234)

    b = Button(icon=15, icon_size=1234)
    assert b.iconSize() == QtCore.QSize(1234, 1234)

    b = Button(icon=to_qicon(standard_pixmap), icon_size=3.0)
    # specifying a scale factor will use the largest available size
    assert b.iconSize() == QtCore.QSize(3 * sizes[-1].width(), 3 * sizes[-1].height())

    b = Button(icon=to_qicon(standard_pixmap), icon_size=(312, 312))
    assert b.iconSize() == QtCore.QSize(312, 312)

    b = Button(icon=to_qicon(standard_pixmap), icon_size=QtCore.QSize(500, 500))
    assert b.iconSize() == QtCore.QSize(500, 500)

    for size in [(256,), (256, 256, 256)]:
        with pytest.raises(TypeError, match=r"QSize"):
            _ = Button(icon=to_qicon(standard_pixmap), icon_size=size)  # type: ignore[arg-type]  # pyright: ignore[reportArgumentType]


def test_text_and_icon() -> None:
    b = Button(text="hello", icon=QtWidgets.QStyle.StandardPixmap.SP_DriveNetIcon)
    assert b.text() == "hello"
    assert not b.icon().isNull()
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextUnderIcon

    b = Button(text="world", icon=QtWidgets.QStyle.StandardPixmap.SP_DriveNetIcon, is_text_under_icon=False)
    assert b.text() == "world"
    assert not b.icon().isNull()
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextBesideIcon

    b = Button(text="world", icon=14, is_text_under_icon=True)
    assert b.text() == "world"
    assert not b.icon().isNull()
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonTextUnderIcon


def test_tooltip() -> None:
    b = Button(tooltip="hello")
    assert b.text() == ""
    assert b.icon().isNull()
    assert b.toolTip() == "hello"
    assert b.toolButtonStyle() == Qt.ToolButtonStyle.ToolButtonIconOnly


def test_left_right_click() -> None:
    @Slot()
    def left_clicked() -> None:
        clicks["left"] = True

    @Slot()
    def right_clicked() -> None:
        clicks["right"] = True

    clicks = {"left": False, "right": False}

    b = Button(left_click=left_clicked, right_click=right_clicked)

    b.clicked.emit()
    assert clicks == {"left": True, "right": False}

    b.customContextMenuRequested.emit(QtCore.QPoint(0, 0))
    assert clicks == {"left": True, "right": True}


def test_add_menu_item() -> None:
    @Slot()
    def handler() -> None:
        data.append(1)

    data: list[int] = []

    b = Button()

    a1 = b.add_menu_item()
    assert a1.text() == ""
    assert a1.icon().isNull()
    assert a1.shortcut() == ""
    assert a1.toolTip() == ""
    assert not a1.isEnabled()

    b.add_menu_separator()
    a2 = b.add_menu_item(
        text="Hi",
        triggered=handler,
        icon=QtWidgets.QStyle.StandardPixmap.SP_DriveNetIcon,
        shortcut="Ctrl+D",
        tooltip="Help",
    )
    assert a2.text() == "Hi"
    assert not a2.icon().isNull()
    assert a2.shortcut() == "Ctrl+D"
    assert a2.toolTip() == "Help"
    assert a2.isEnabled()
    assert len(data) == 0
    a2.triggered.emit()
    assert data == [1]


def test_add_menu_separator_show() -> None:
    b = Button()
    b.add_menu_separator()
    _ = b.add_menu_item()
    b.menu().show()
