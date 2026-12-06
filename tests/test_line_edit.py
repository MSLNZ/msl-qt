from __future__ import annotations

from msl.qt import LineEdit, Qt, QtCore, QtGui, Slot


def test_default_kwargs() -> None:
    le = LineEdit()
    assert le.text() == ""
    assert le.toolTip() == ""
    assert le.parent() is None
    assert not le.rescale
    assert not le.isReadOnly()
    assert le.alignment() == Qt.AlignmentFlag.AlignLeft


def test_text_tooltip_align_read_only() -> None:
    le = LineEdit(initial="foo", tooltip="bar", read_only=True, align=Qt.AlignmentFlag.AlignCenter)
    assert le.text() == "foo"
    assert le.toolTip() == "bar"
    assert le.alignment() == Qt.AlignmentFlag.AlignCenter
    assert le.isReadOnly()


def test_text_changed() -> None:
    @Slot(str)
    def handler(value: str) -> None:
        data.append(value)

    data: list[str] = []

    le = LineEdit(text_changed=handler)
    le.setText("foo")
    assert data == ["foo"]


def test_rescale() -> None:
    le = LineEdit(initial="foo", rescale=True)
    assert le.rescale
    assert le.text() == "foo"

    size = le.size()
    le.resize(QtCore.QSize(size.width() + 50, size.height() + 50))

    le.setText("")

    size = le.size()
    le.resize(QtCore.QSize(size.width() + 10, size.height() + 10))

    event = QtGui.QResizeEvent(QtCore.QSize(50, 50), QtCore.QSize(50, 50))
    le.resizeEvent(event)

    le.rescale = False
    le.resizeEvent(event)
