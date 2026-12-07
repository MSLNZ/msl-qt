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

    monkeypatch.setattr(logger_module, "save", auto_save)

    logger = logging.getLogger("msl-test")
    parent = QtWidgets.QWidget()

    log = Logger(level="DEBUG", logger=logger, fmt="%(levelname)s %(name)s %(message)s", parent=parent)
    assert len(log.records) == 0
    assert log.parent() is parent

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

    today = datetime.now().date()  # noqa: DTZ005
    path = tmp_path / "out.log"
    path2 = tmp_path / "out2"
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


def test_new_level() -> None:
    trace_level = logging.DEBUG - 5

    def log_for_level(self: logging.Logger, message: str, *args: Any, **kwargs: Any) -> None:  # noqa: ANN401
        if self.isEnabledFor(trace_level):
            self._log(trace_level, message, args, **kwargs)

    logging.addLevelName(trace_level, "TRACE")
    setattr(logging.getLoggerClass(), "trace", log_for_level)  # noqa: B010

    logger = logging.getLogger("msl-test2")
    logger.setLevel(trace_level)

    log = Logger(level=0, logger=logger, fmt="%(message)s")

    logger.trace("baz")  # type: ignore[attr-defined] # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]
    logger.info("foo")
    logger.info("bar")
    logger.trace("baz")  # type: ignore[attr-defined] # pyright: ignore[reportUnknownMemberType, reportAttributeAccessIssue]

    assert len(log.records) == 4
    assert log.records[0].levelname == "TRACE"
    assert log.records[0].message == "baz"
    assert log.records[1].levelname == "INFO"
    assert log.records[1].message == "foo"
    assert log.records[2].levelname == "INFO"
    assert log.records[2].message == "bar"
    assert log.records[3].levelname == "TRACE"
    assert log.records[3].message == "baz"


def test_single_level_only() -> None:
    log = Logger(fmt="%(message)s", level="WARN")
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
