from __future__ import annotations

import pytest

from msl.qt import ComboBox, QtWidgets, Slot, to_qicon


def test_default_kwargs() -> None:
    cb = ComboBox()
    assert cb.count() == 0
    assert cb.parent() is None
    assert cb.toolTip() == ""


def test_tooltip() -> None:
    cb = ComboBox(tooltip="foo")
    assert cb.toolTip() == "foo"


def test_items_string() -> None:
    cb = ComboBox(items="foo")
    assert cb.count() == 1
    assert cb.itemText(0) == "foo"
    assert cb.itemData(0) is None
    assert cb.itemIcon(0).isNull()


def test_items_sequence() -> None:
    cb = ComboBox(items=["foo", "bar", "baz"])
    assert cb.count() == 3

    assert cb.itemText(0) == "foo"
    assert cb.itemData(0) is None
    assert cb.itemIcon(0).isNull()

    assert cb.itemText(1) == "bar"
    assert cb.itemData(1) is None
    assert cb.itemIcon(1).isNull()

    assert cb.itemText(2) == "baz"
    assert cb.itemData(2) is None
    assert cb.itemIcon(2).isNull()


def test_items_dict() -> None:
    items = {
        "foo": to_qicon(QtWidgets.QStyle.StandardPixmap.SP_DriveNetIcon),
        "bar": 6.7,
        "baz": (to_qicon(QtWidgets.QStyle.StandardPixmap.SP_ArrowBack), "SP_ArrowBack"),
    }

    cb = ComboBox(items=items)
    assert cb.count() == 3

    assert cb.itemText(0) == "foo"
    assert cb.itemData(0) is None
    assert not cb.itemIcon(0).isNull()

    assert cb.itemText(1) == "bar"
    assert cb.itemData(1) == 6.7
    assert cb.itemIcon(1).isNull()

    assert cb.itemText(2) == "baz"
    assert cb.itemData(2) == "SP_ArrowBack"
    assert not cb.itemIcon(2).isNull()


def test_items_raises() -> None:
    with pytest.raises(TypeError, match=r"Unsupported type <class 'int'> for 'items' parameter"):
        _ = ComboBox(items=5)  # type: ignore[arg-type] # pyright: ignore[reportArgumentType]

    with pytest.raises(TypeError, match=r"The first item in the sequence must be a QIcon instance"):
        _ = ComboBox(items={"foo": (1, 2)})


def test_items_sequence_initial() -> None:
    cb = ComboBox(items=["foo", "bar", "baz"], initial=2)
    assert cb.currentText() == "baz"

    cb = ComboBox(items=["foo", "bar", "baz"], initial="bar")
    assert cb.currentText() == "bar"


def test_signals() -> None:
    @Slot(str)
    def text_changed(value: str) -> None:
        data["text"] = value

    @Slot(int)
    def index_changed(value: int) -> None:
        data["index"] = value

    data = {"text": "", "index": -1}

    cb = ComboBox(items=["foo", "bar", "baz"], text_changed=text_changed, index_changed=index_changed)
    assert cb.currentText() == "foo"

    cb.setCurrentText("bar")
    assert data == {"text": "bar", "index": 1}

    cb.setCurrentIndex(2)
    assert data == {"text": "baz", "index": 2}
