from __future__ import annotations

from msl.qt import LED, Qt, QtCore, QtGui, QtWidgets, Slot


def test_default_kwargs() -> None:
    led = LED()
    assert led.parent() is None
    assert not led.is_clickable
    assert led.toolTip() == ""
    assert led.on_color() == QtGui.QColor("green")
    assert led.off_color() == QtGui.QColor("grey")
    assert led.shape() == led.Circle
    assert not led.is_on


def test_tooltip_colors_clickable_initial_parent_shape() -> None:
    p = QtWidgets.QWidget()
    led = LED(
        clickable=True,
        parent=p,
        tooltip="foo",
        on_color="red",
        off_color="black",
        shape=LED.Triangle,
        initial=True,
    )
    assert led.parent() is p
    assert led.is_clickable
    assert led.toolTip() == "foo"
    assert led.on_color() == QtGui.QColor("red")
    assert led.off_color() == QtGui.QColor("black")
    assert led.shape() == led.Triangle
    assert led.is_on

    led.is_clickable = False
    assert not led.is_clickable

    led.set_off_color("cyan")
    assert led.off_color() == QtGui.QColor("cyan")

    led.set_on_color("blue")
    assert led.on_color() == QtGui.QColor("blue")

    led.set_shape("Rounded")
    assert led.shape() == led.Rounded

    led.set_shape(led.Square)
    assert led.shape() == led.Square


def test_toggled_clicked() -> None:
    @Slot(bool)
    def on_clicked(state: bool) -> None:  # noqa: FBT001
        data["clicked"] = state

    @Slot(bool)
    def on_toggled(state: bool) -> None:  # noqa: FBT001
        data["toggled"] = state

    data: dict[str, bool] = {}
    led = LED(clicked=on_clicked, toggled=on_toggled)

    assert len(data) == 0
    assert not led.is_on

    led.toggle()
    assert data == {"toggled": True}

    led.toggle()
    assert data == {"toggled": False}

    led.toggled.emit(True)  # noqa: FBT003
    assert data == {"toggled": True}

    led.clicked.emit(False)  # noqa: FBT003
    assert data == {"toggled": True, "clicked": False}

    assert not led.is_on
    led.turn_on()
    assert data == {"toggled": True, "clicked": False}
    led.turn_on()
    assert data == {"toggled": True, "clicked": False}

    led.turn_off()
    assert data == {"toggled": False, "clicked": False}
    led.turn_off()
    assert data == {"toggled": False, "clicked": False}


def test_size_hint() -> None:
    led = LED()

    # Just checking that an error is not raised
    # Don't care about the actual numbers because they depend on the screen geometry
    size = led.sizeHint()
    assert size.width() > 0
    assert size.height() > 0

    led.set_shape(led.Rounded)
    size = led.sizeHint()
    assert size.width() > 0
    assert size.height() > 0

    led.set_shape("Triangle")
    size = led.sizeHint()
    assert size.width() > 0
    assert size.height() > 0


def test_mouse_event() -> None:
    @Slot(bool)
    def on_clicked(state: bool) -> None:  # noqa: FBT001
        data["clicked"] = state

    @Slot(bool)
    def on_toggled(state: bool) -> None:  # noqa: FBT001
        data["toggled"] = state

    data: dict[str, bool] = {}
    led = LED(clicked=on_clicked, toggled=on_toggled)

    event = QtGui.QMouseEvent(
        QtCore.QEvent.Type.MouseButtonRelease,
        QtCore.QPointF(10, 10),
        QtCore.QPointF(10, 10),
        QtCore.QPointF(10, 10),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.RightButton,
        Qt.KeyboardModifier.NoModifier,
    )

    assert not data
    assert not led.is_on
    assert not led.is_clickable

    led.mouseReleaseEvent(event)
    assert data == {"clicked": False}

    led.mouseReleaseEvent(event)
    assert data == {"clicked": False}

    led.is_clickable = True

    led.mouseReleaseEvent(event)
    assert data == {"clicked": True, "toggled": True}


def test_paint_event() -> None:
    led = LED()

    event = QtGui.QPaintEvent(QtCore.QRect(50, 50, 100, 100))
    led.paintEvent(event)

    led.set_shape(led.Triangle)
    led.paintEvent(event)

    led.set_shape(led.Rounded)
    led.paintEvent(event)

    led.set_shape(led.Circle)
    led.paintEvent(event)

    led.set_shape(led.Square)
    led.paintEvent(event)
