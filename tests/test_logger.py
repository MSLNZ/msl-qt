from __future__ import annotations

import logging
from datetime import datetime
from typing import TYPE_CHECKING

from msl.qt import Logger, QtGui, QtWidgets
from msl.qt.widgets import logger as logger_module

if TYPE_CHECKING:
    from pathlib import Path
    from typing import Any

    import pytest


def test_default_kwargs() -> None:
    log = Logger()
    assert len(log.records) == 0
    assert log.parent() is None
    log.set_level_color(20, QtGui.QColor("cyan"))
    log.set_level_color("INFO", QtGui.QColor("cyan"))

    root = logging.getLogger()
    root.debug("debug")
    root.info("info")
    root.warning("warning")
    root.error("error")
    root.critical("critical")

    # DEBUG and INFO ignored since default `root` Logger level is WARN
    assert len(log.records) == 3
    assert log.records[0].levelname == "WARNING"
    assert log.records[0].message == "warning"
    assert log.records[1].levelname == "ERROR"
    assert log.records[1].message == "error"
    assert log.records[2].levelname == "CRITICAL"
    assert log.records[2].message == "critical"


def test_level_logger(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: PLR0915
    def auto_save(**_: Any) -> str:  # noqa: ANN401
        return str(path2)

    def auto_info(_: str) -> None:
        return None

    monkeypatch.setattr(logger_module, "save", auto_save)
    monkeypatch.setattr(logger_module, "information", auto_info)

    today = datetime.now().date()  # noqa: DTZ005
    path = tmp_path / "out.log"
    path2 = tmp_path / "out2"

    logger = logging.getLogger("msl-test")
    parent = QtWidgets.QWidget()

    log = Logger(level="DEBUG", logger=logger, fmt="%(levelname)s %(name)s %(message)s", parent=parent)
    assert len(log.records) == 0
    assert log.parent() is parent

    # Save button clicked
    log._save_button.clicked.emit()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert not path2.is_file()

    root = logging.getLogger()
    root.debug("debug")
    root.info("info")
    root.warning("warning")
    root.error("error")
    root.critical("critical")

    logger.debug("test-debug")
    logger.info("test-info")
    logger.warning("test-warning")
    logger.error("test-error")
    logger.critical("test-critical")

    # root-logger messages ignored
    assert len(log.records) == 5
    assert log.records[0].levelname == "DEBUG"
    assert log.records[0].message == "test-debug"
    assert log.records[1].levelname == "INFO"
    assert log.records[1].message == "test-info"
    assert log.records[2].levelname == "WARNING"
    assert log.records[2].message == "test-warning"
    assert log.records[3].levelname == "ERROR"
    assert log.records[3].message == "test-error"
    assert log.records[4].levelname == "CRITICAL"
    assert log.records[4].message == "test-critical"

    log._level_combobox.setCurrentText("ERROR")  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001

    # All records kept
    assert len(log.records) == 5
    assert log.records[0].levelname == "DEBUG"
    assert log.records[0].message == "test-debug"
    assert log.records[1].levelname == "INFO"
    assert log.records[1].message == "test-info"
    assert log.records[2].levelname == "WARNING"
    assert log.records[2].message == "test-warning"
    assert log.records[3].levelname == "ERROR"
    assert log.records[3].message == "test-error"
    assert log.records[4].levelname == "CRITICAL"
    assert log.records[4].message == "test-critical"

    # But only ERROR and above displayed
    text = log._text_browser.toPlainText()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert text == "ERROR msl-test test-error\nCRITICAL msl-test test-critical"

    log.save(path, level=logging.WARNING)
    lines = path.read_text().splitlines()
    assert len(lines) == 5
    assert lines[0].startswith(f"# Saved {today}")
    assert lines[1:] == [
        "WARNING msl-test test-warning",
        "ERROR msl-test test-error",
        "CRITICAL msl-test test-critical",
        "",
    ]

    # Save button clicked
    # only ERROR and above displayed in _text_browser.toPlainText()
    log._save_button.clicked.emit()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    lines = path2.with_suffix(".log").read_text().splitlines()
    assert len(lines) == 4
    assert lines[0].startswith(f"# Saved {today}")
    assert lines[1:] == [
        "ERROR msl-test test-error",
        "CRITICAL msl-test test-critical",
        "",
    ]


def test_new_level() -> None:  # noqa: PLR0915
    trace_level = logging.DEBUG - 5
    demo_level = logging.INFO + 5
    yikes_level = logging.CRITICAL + 5

    def log_for_trace(self: logging.Logger, message: str, *args: Any, **kwargs: Any) -> None:  # noqa: ANN401
        self._log(trace_level, message, args, **kwargs)

    def log_for_demo(self: logging.Logger, message: str, *args: Any, **kwargs: Any) -> None:  # noqa: ANN401
        self._log(demo_level, message, args, **kwargs)

    def log_for_yikes(self: logging.Logger, message: str, *args: Any, **kwargs: Any) -> None:  # noqa: ANN401
        self._log(yikes_level, message, args, **kwargs)

    logging.addLevelName(trace_level, "TRACE")
    setattr(logging.getLoggerClass(), "trace", log_for_trace)  # noqa: B010
    logging.addLevelName(demo_level, "DEMO")
    setattr(logging.getLoggerClass(), "demo", log_for_demo)  # noqa: B010
    logging.addLevelName(yikes_level, "YIKES")
    setattr(logging.getLoggerClass(), "yikes", log_for_yikes)  # noqa: B010

    logger = logging.getLogger("msl-test2")
    logger.setLevel(trace_level)

    log = Logger(level=0, logger=logger, fmt="%(message)s")
    log.set_level_color(demo_level, QtGui.QColor("white"))

    logger.trace("baz")  # type: ignore[attr-defined] # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
    logger.info("foo")
    logger.demo("hi")  # type: ignore[attr-defined] # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
    logger.info("bar")
    logger.yikes("oops!")  # type: ignore[attr-defined] # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
    logger.trace("baz")  # type: ignore[attr-defined] # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]

    assert len(log.records) == 6
    assert log.records[0].levelname == "TRACE"
    assert log.records[0].message == "baz"
    assert log.records[1].levelname == "INFO"
    assert log.records[1].message == "foo"
    assert log.records[2].levelname == "DEMO"
    assert log.records[2].message == "hi"
    assert log.records[3].levelname == "INFO"
    assert log.records[3].message == "bar"
    assert log.records[4].levelname == "YIKES"
    assert log.records[4].message == "oops!"
    assert log.records[5].levelname == "TRACE"
    assert log.records[5].message == "baz"

    cb = log._level_combobox  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert cb.count() == 8
    assert cb.itemText(0) == "TRACE"
    assert cb.itemData(0) == trace_level
    assert cb.itemText(1) == "DEBUG"
    assert cb.itemData(1) == logging.DEBUG
    assert cb.itemText(2) == "INFO"
    assert cb.itemData(2) == logging.INFO
    assert cb.itemText(3) == "DEMO"
    assert cb.itemData(3) == demo_level
    assert cb.itemText(4) == "WARN"
    assert cb.itemData(4) == logging.WARNING
    assert cb.itemText(5) == "ERROR"
    assert cb.itemData(5) == logging.ERROR
    assert cb.itemText(6) == "CRITICAL"
    assert cb.itemData(6) == logging.CRITICAL
    assert cb.itemText(7) == "YIKES"
    assert cb.itemData(7) == yikes_level

    # DEMO color explicitly set above so it doesn't get a random color
    assert log._color_map[demo_level] == QtGui.QColor("white")  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001


def test_single_level_only() -> None:
    log = Logger(fmt="%(message)s", level="WARNING")
    assert len(log.records) == 0

    root = logging.getLogger()
    root.debug("debug1")
    root.info("info1")
    root.warning("warning1")
    root.error("error1")
    root.critical("critical1")
    root.debug("debug2")
    root.info("info2")
    root.warning("warning2")
    root.error("error2")
    root.critical("critical2")

    # DEBUG and INFO ignored since default `root` Logger level is WARN
    lines = log._text_browser.toPlainText().splitlines()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert lines == ["warning1", "error1", "critical1", "warning2", "error2", "critical2"]

    log._level_checkbox.setChecked(True)  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001

    lines = log._text_browser.toPlainText().splitlines()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    assert lines == ["warning1", "warning2"]
