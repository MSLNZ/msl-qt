from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pytest

from msl.qt import Qt, QtCore, QtGui, QtWidgets, prompt
from msl.qt.prompt import _Comment  # pyright: ignore[reportPrivateUsage]
from msl.qt.prompt import _Private as P  # pyright: ignore[reportPrivateUsage]


def test_get_file_filters() -> None:
    assert P.get_file_filters(None) == "All Files (*)"
    assert P.get_file_filters("") == "All Files (*)"
    assert P.get_file_filters([]) == "All Files (*)"
    assert P.get_file_filters({}) == "All Files (*)"

    assert P.get_file_filters("Text files (*.txt)") == "Text files (*.txt)"
    assert P.get_file_filters(["Text files (*.txt)"]) == "Text files (*.txt)"
    assert P.get_file_filters({"Text files": "*.txt"}) == "Text files (*.txt)"
    assert P.get_file_filters({"Text files": ("*.txt",)}) == "Text files (*.txt)"
    assert P.get_file_filters({"Text files": "txt"}) == "Text files (*.txt)"
    assert P.get_file_filters({"Text files": ".txt"}) == "Text files (*.txt)"
    assert P.get_file_filters({"Text files": "test*.txt"}) == "Text files (test*.txt)"

    assert P.get_file_filters("ABC files (abc*)") == "ABC files (abc*)"
    assert P.get_file_filters({"ABC files": "abc*"}) == "ABC files (abc*)"

    assert (
        P.get_file_filters({"Data files": ("txt", ".xml", "*.csv", "my*.hdf5")})
        == "Data files (*.txt *.xml *.csv my*.hdf5)"
    )

    f1 = {"Data files": ("txt", "ab*.xml", "*.csv", "my*.hdf5"), "XML files": "xml"}
    assert P.get_file_filters(f1) == "Data files (*.txt ab*.xml *.csv my*.hdf5);;XML files (*.xml)"

    f2 = {"Data files": "m*.xml", "All files": "*"}
    assert P.get_file_filters(f2) == "Data files (m*.xml);;All files (*)"

    assert P.get_file_filters("Image files (*.png);;") == "Image files (*.png)"

    assert (
        P.get_file_filters("Image files (*.png *.jpg);;Text files (*.txt)")
        == "Image files (*.png *.jpg);;Text files (*.txt)"
    )

    assert (
        P.get_file_filters(["Image files (*.png *.jpg)", "Text files (*.txt)"])
        == "Image files (*.png *.jpg);;Text files (*.txt)"
    )


def test_critical(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.Ok)

    prompt.critical("message")
    prompt.critical("message", title="title", font=24)

    try:
        _ = 1 / 0
    except ZeroDivisionError as e:
        prompt.critical(e)


def test_information(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.Ok)

    prompt.information("message")
    prompt.information("message", title="title", font=24)

    try:
        _ = 1 / 0
    except ZeroDivisionError as e:
        prompt.information(e)


def test_warning(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.Ok)

    prompt.warning("message")
    prompt.warning("message", title="title", font=24)

    try:
        _ = 1 / 0
    except ZeroDivisionError as e:
        prompt.warning(e)


def test_number_ok(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Accepted)

    assert prompt.number("message") == 0

    result = prompt.number("message", title="title", font=12, initial=-10, minimum=-20, maximum=0, step=2, decimals=1)
    assert isinstance(result, float)
    assert result == -10.0


def test_number_cancel(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Rejected)
    assert prompt.number("message") is None


def test_integer_ok(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Accepted)

    assert prompt.integer("message") == 0

    result = prompt.integer("message", title="title", font=12, initial=-10, minimum=-20, maximum=0, step=5)
    assert isinstance(result, int)
    assert result == -10


def test_integer_cancel(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Rejected)
    assert prompt.integer("message") is None


def test_item_ok(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Accepted)

    items = ["a", True, 100, 4.3]
    assert prompt.item("message", items) == "a"  # index 0 by default

    result = prompt.item("message", items, title="title", font=12, initial=0)
    assert isinstance(result, str)
    assert result == "a"

    result = prompt.item("message", items, initial=1)
    assert isinstance(result, bool)
    assert result is True

    result = prompt.item("message", items, initial=2)
    assert isinstance(result, int)
    assert result == 100

    result = prompt.item("message", items, initial=3)
    assert isinstance(result, float)
    assert result == 4.3


def test_item_cancel(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Rejected)
    assert prompt.item("message", [1, 2, 3]) is None


def test_item_empty() -> None:
    match = r"The `items` parameter cannot be an empty sequence"

    with pytest.raises(ValueError, match=match):
        _ = prompt.item("message", [])

    with pytest.raises(ValueError, match=match):
        _ = prompt.item("message", ())


def test_comment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Accepted)

    assert prompt.comment() == ""

    # invalid JSON
    path = tmp_path / "comment.json"
    _ = path.write_text("[1,2,]")
    assert prompt.comment(path=path, title="title") == ""

    # old JSON format
    path = tmp_path / "comment.json"
    _ = path.write_text('[{"timestamp": "2026-12-01 10:30:00", "comment": "hi"}]')
    assert prompt.comment(path=path, title="title") == ""

    # new JSON format
    path = tmp_path / "comment.json"
    _ = path.write_text('[["2026-12-01 10:30:00", "hi"]]')
    assert prompt.comment(path=path, title="title") == ""

    path = tmp_path / "does-not-exist.json"
    assert prompt.comment(path=path, title="title") == ""


def test_text(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Accepted)

    assert prompt.text("message") == ""

    echo = QtWidgets.QLineEdit.EchoMode.NoEcho
    t = prompt.text("message", title="title", font=11, initial="hi", multi_line=True, echo=echo)
    assert t == "hi"


def test_password(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QDialog.DialogCode.Accepted)

    assert prompt.password("message") == ""
    assert prompt.text("message", title="title", font=11) == ""


def test_ok_cancel_1(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.Ok)

    assert prompt.ok_cancel("message") is True

    # Default button is Cancel, but monkeypatch forces Ok to be returned
    assert prompt.ok_cancel("message", title="title", font=16, initial=False) is True


def test_ok_cancel_2(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.Cancel)

    # Default button is Ok, but monkeypatch forces Cancel to be returned
    assert prompt.ok_cancel("message") is False

    assert prompt.ok_cancel("message", title="title", font=16, initial=False) is False


def test_yes_no_1(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.Yes)

    assert prompt.yes_no("message") is True

    # Default button is No, but monkeypatch forces Yes to be returned
    assert prompt.yes_no("message", title="title", font=16, initial=False) is True


def test_yes_no_2(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.No)

    # Default button is Yes, but monkeypatch forces No to be returned
    assert prompt.yes_no("message") is False

    assert prompt.yes_no("message", title="title", font=16, initial=False) is False


def test_yes_no_cancel_1(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.Yes)

    assert prompt.yes_no_cancel("message") is True

    # Default button is No, but monkeypatch forces Yes to be returned
    assert prompt.yes_no_cancel("message", title="title", font=16, initial=False) is True

    # Default button is Cancel, but monkeypatch forces Yes to be returned
    assert prompt.yes_no_cancel("message", title="title", font=16, initial=None) is True


def test_yes_no_cancel_2(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.No)

    # Default button is Yes, but monkeypatch forces No to be returned
    assert prompt.yes_no_cancel("message") is False

    assert prompt.yes_no_cancel("message", title="title", font=16, initial=False) is False

    # Default button is Cancel, but monkeypatch forces No to be returned
    assert prompt.yes_no_cancel("message", title="title", font=16, initial=None) is False


def test_yes_no_cancel_3(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.Cancel)

    # Default button is Yes, but monkeypatch forces Cancel to be returned
    assert prompt.yes_no_cancel("message") is None

    # Default button is No, but monkeypatch forces Cancel to be returned
    assert prompt.yes_no_cancel("message", title="title", font=16, initial=False) is None

    assert prompt.yes_no_cancel("message", title="title", font=16, initial=None) is None


def test_comment_class_filter_delete(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # monkeypatch required because _Comment() has methods that call prompt.critical() and prompt.yes_no()
    monkeypatch.setattr(P, "exec_result", QtWidgets.QMessageBox.StandardButton.No)

    path = tmp_path / "comment.json"
    _ = path.write_text(
        '[["2026-12-01 10:30:00", "Hello"], ["2025-07-14 14:15:47", "world"], ["2025-07-14 14:15:47", "foo"]]'
    )

    c = _Comment(path)
    assert c.table.rowCount() == 3
    assert c.filter_ignore_case.checkState() == Qt.CheckState.Checked

    c.apply_filter()
    assert c.table.rowCount() == 3

    c.filter_edit.setText("hello")
    c.apply_filter()
    assert c.table.rowCount() == 1

    c.filter_ignore_case.setChecked(False)
    c.apply_filter()
    assert c.table.rowCount() == 0

    # bad regex pattern
    c.filter_edit.setText("*")
    c.apply_filter()

    c.filter_edit.setText("")
    c.apply_filter()
    assert c.table.rowCount() == 3

    c.table_double_click(1, 0)
    assert c.text() == "world"

    c.table_key_press(None)

    # Select a single row then delete it.
    # Since monkeypatch has set QtWidgets.QMessageBox.StandardButton.No, the row won't be deleted
    c.table.selectRow(1)
    event = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, Qt.Key.Key_Delete, Qt.KeyboardModifier.NoModifier)
    c.table_key_press(event)
    assert c.table.rowCount() == 3

    # Select a single row then delete it.
    P.exec_result = QtWidgets.QMessageBox.StandardButton.Yes
    c.table.selectRow(1)
    event = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, Qt.Key.Key_Delete, Qt.KeyboardModifier.NoModifier)
    c.table_key_press(event)
    assert c.table.rowCount() == 2

    # Select all rows then press a key that is not Delete
    event = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
    c.table_key_press(event)
    event = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, Qt.Key.Key_C, Qt.KeyboardModifier.NoModifier)
    c.table_key_press(event)

    # Now delete them
    event = QtGui.QKeyEvent(QtCore.QEvent.Type.KeyPress, Qt.Key.Key_Delete, Qt.KeyboardModifier.NoModifier)
    c.table_key_press(event)
    assert c.table.rowCount() == 0

    c.comment.setPlainText("bar")
    c.prepend_and_close()

    data = json.loads(path.read_text())
    assert data == [
        [datetime.now().replace(microsecond=0).isoformat(sep=" "), "bar"],  # noqa: DTZ005
    ]


def test_comment_class_cancelled(tmp_path: Path) -> None:
    path = tmp_path / "comment.json"

    c = _Comment(path)
    assert c.table.rowCount() == 0
    assert c.filter_ignore_case.checkState() == Qt.CheckState.Checked

    c.comment.setPlainText("bar")
    c.cancelled()

    assert not path.is_file()
    assert c.text() == ""


def test_comment_class_prepend_and_close(tmp_path: Path) -> None:
    content = '[["2026-12-01 10:30:00", "Hello"]]'

    path = tmp_path / "comment.json"
    _ = path.write_text(content)

    c = _Comment(path)
    assert c.table.rowCount() == 1

    c.prepend_and_close()

    assert path.read_text() == content


def test_file(monkeypatch: pytest.MonkeyPatch) -> None:
    def get(
        window: QtWidgets.QWidget | None,
        title: str,
        initial: str,
        filters: str,
        options: QtWidgets.QFileDialog.Option | None = None,
    ) -> tuple[str, str]:
        assert window is None
        data.append((title, initial, filters, options))
        return "foo.bar", "ignored"

    monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileName", get)

    data: list[tuple[str, str, str, QtWidgets.QFileDialog.Option | None]] = []
    assert prompt.file() == "foo.bar"
    assert (
        prompt.file(
            title="t",
            initial="d",
            filters="Python (*.py)",
            options=QtWidgets.QFileDialog.Option.DontResolveSymlinks,
        )
        == "foo.bar"
    )
    assert prompt.file(initial=Path("folder")) == "foo.bar"

    assert data == [
        ("Select File", "", "All Files (*)", None),
        ("t", "d", "Python (*.py)", QtWidgets.QFileDialog.Option.DontResolveSymlinks),
        ("Select File", "folder", "All Files (*)", None),
    ]


def test_files(monkeypatch: pytest.MonkeyPatch) -> None:
    def get(
        window: QtWidgets.QWidget | None,
        title: str,
        initial: str,
        filters: str,
        options: QtWidgets.QFileDialog.Option | None = None,
    ) -> tuple[list[str], str]:
        assert window is None
        data.append((title, initial, filters, options))
        return ["foo", "bar"], "ignored"

    monkeypatch.setattr(QtWidgets.QFileDialog, "getOpenFileNames", get)

    data: list[tuple[str, str, str, QtWidgets.QFileDialog.Option | None]] = []
    assert prompt.files() == ["foo", "bar"]
    assert prompt.files(
        title="t",
        initial="d",
        filters="Python (*.py)",
        options=QtWidgets.QFileDialog.Option.ShowDirsOnly,
    ) == ["foo", "bar"]
    assert prompt.files(initial=Path("folder")) == ["foo", "bar"]

    assert data == [
        ("Select Files", "", "All Files (*)", None),
        ("t", "d", "Python (*.py)", QtWidgets.QFileDialog.Option.ShowDirsOnly),
        ("Select Files", "folder", "All Files (*)", None),
    ]


def test_folder(monkeypatch: pytest.MonkeyPatch) -> None:
    def get(
        window: QtWidgets.QWidget | None,
        title: str,
        initial: str,
        options: QtWidgets.QFileDialog.Option | None = None,
    ) -> str:
        assert window is None
        data.append((title, initial, options))
        return "foo"

    monkeypatch.setattr(QtWidgets.QFileDialog, "getExistingDirectory", get)

    data: list[tuple[str, str, QtWidgets.QFileDialog.Option | None]] = []
    assert prompt.folder() == "foo"
    assert (
        prompt.folder(
            title="t",
            initial="d",
            options=QtWidgets.QFileDialog.Option.DontResolveSymlinks,
        )
        == "foo"
    )
    assert prompt.folder(initial=Path("folder")) == "foo"

    assert data == [
        ("Select Folder", "", None),
        ("t", "d", QtWidgets.QFileDialog.Option.DontResolveSymlinks),
        ("Select Folder", "folder", None),
    ]


def test_save(monkeypatch: pytest.MonkeyPatch) -> None:
    def get(
        window: QtWidgets.QWidget | None,
        title: str,
        initial: str,
        filters: str,
        options: QtWidgets.QFileDialog.Option | None = None,
    ) -> tuple[str, str]:
        assert window is None
        data.append((title, initial, filters, options))
        return "foo.bar", "ignored"

    monkeypatch.setattr(QtWidgets.QFileDialog, "getSaveFileName", get)

    data: list[tuple[str, str, str, QtWidgets.QFileDialog.Option | None]] = []
    assert prompt.save() == "foo.bar"
    assert (
        prompt.save(
            title="t",
            initial="d",
            filters="Python (*.py)",
            options=QtWidgets.QFileDialog.Option.DontConfirmOverwrite,
        )
        == "foo.bar"
    )
    assert prompt.save(initial=Path("folder")) == "foo.bar"

    assert data == [
        ("Save File", "", "All Files (*)", None),
        ("t", "d", "Python (*.py)", QtWidgets.QFileDialog.Option.DontConfirmOverwrite),
        ("Save File", "folder", "All Files (*)", None),
    ]
