from __future__ import annotations

from msl.qt import Qt, QtCore, QtGui, Slot, ToggleSwitch


def test_default_kwargs() -> None:
    ts = ToggleSwitch()
    assert not ts.is_on
    assert ts.parent() is None
    assert ts.height() > 0
    assert ts.toolTip() == ""
    assert ts.on_color() == QtGui.QColor("#009688")
    assert ts.off_color() == QtGui.QColor("#B4B4B4")

    ts.set_off_color("red")
    assert ts.off_color() == QtGui.QColor("red")

    ts.set_on_color("blue")
    assert ts.on_color() == QtGui.QColor("blue")


def test_height_initial_tooltip_on_off_colors() -> None:
    ts = ToggleSwitch(height=123, initial=True, tooltip="foo", on_color="red", off_color="green")
    assert ts.is_on
    assert ts.height() > 0
    assert ts._height == 123  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert ts.toolTip() == "foo"
    assert ts.on_color() == QtGui.QColor("red")
    assert ts.off_color() == QtGui.QColor("green")

    assert ts.sizeHint() == QtCore.QSize(2 * 127, 123 + 8)


def test_turn_on_off() -> None:
    ts = ToggleSwitch()
    assert not ts.is_on

    ts.turn_on()
    assert ts.is_on

    ts.turn_on()  # type: ignore[unreachable]
    assert ts.is_on

    ts.turn_off()
    assert not ts.is_on

    ts.turn_off()
    assert not ts.is_on

    ts.toggle()
    assert ts.is_on


def test_toggled() -> None:
    @Slot(bool)
    def handler(state: bool) -> None:  # noqa: FBT001
        data.append(state)

    data: list[bool] = []
    ts = ToggleSwitch(toggled=handler)

    assert len(data) == 0

    ts.toggle()
    assert data == [True]

    ts.toggled.emit(True)  # noqa: FBT003
    assert data == [True, True]

    ts.toggled.emit(False)  # noqa: FBT003
    assert data == [True, True, False]


def test_paint_event() -> None:
    ts = ToggleSwitch()

    event = QtGui.QPaintEvent(QtCore.QRect(50, 50, 100, 100))
    ts.paintEvent(event)

    ts.toggle()
    ts.paintEvent(event)

    ts.setEnabled(False)
    ts.paintEvent(event)

    ts.toggle()
    ts.paintEvent(event)


def test_enter_event() -> None:
    ts = ToggleSwitch()
    assert ts.cursor().shape() == Qt.CursorShape.ArrowCursor

    event = QtGui.QEnterEvent(QtCore.QPointF(1, 1), QtCore.QPointF(2, 2), QtCore.QPointF(3, 3))
    ts.enterEvent(event)
    assert ts.cursor().shape() == Qt.CursorShape.PointingHandCursor
