from __future__ import annotations

from msl.qt import CheckBox, Qt, Slot, binding


def test_default_kwargs() -> None:
    cb = CheckBox()
    assert cb.text() == ""
    assert cb.toolTip() == ""
    assert cb.isCheckable()
    assert cb.checkState() == Qt.CheckState.Unchecked


def test_not_checkable() -> None:
    cb = CheckBox(checkable=False)
    assert not cb.isCheckable()


def test_initially_checked() -> None:
    cb = CheckBox(initial=True)
    assert cb.checkState() == Qt.CheckState.Checked


def test_initially_partial() -> None:
    cb = CheckBox(initial=Qt.CheckState.PartiallyChecked)
    assert cb.checkState() == Qt.CheckState.PartiallyChecked


def test_text_and_tooltip() -> None:
    cb = CheckBox(text="foo", tooltip="bar")
    assert cb.text() == "foo"
    assert cb.toolTip() == "bar"


def test_state_changed() -> None:
    @Slot(Qt.CheckState)
    def handler(state: Qt.CheckState) -> None:
        data.append(state)

    data: list[Qt.CheckState | int] = []

    cb = CheckBox(state_changed=handler)
    cb.setCheckState(Qt.CheckState.Checked)

    if binding.qt_version_info[:2] >= (6, 7):
        assert data == [Qt.CheckState.Checked]
    else:
        assert data == [2]
