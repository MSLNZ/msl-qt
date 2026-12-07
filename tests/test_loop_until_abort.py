from __future__ import annotations

import pytest

from msl.qt import LoopUntilAbort, loop_until_abort


def test_default_kwargs(monkeypatch: pytest.MonkeyPatch) -> None:
    def critical(msg: str) -> None:
        data.append(msg)

    def yes_no(msg: str) -> bool:
        """Yes, close window."""
        data.append(msg)
        return True

    monkeypatch.setattr(loop_until_abort, "critical", critical)
    monkeypatch.setattr(loop_until_abort, "yes_no", yes_no)

    class Looper(LoopUntilAbort):
        count: int = 0

        def loop(self) -> None:  # pyright: ignore[reportImplicitOverride]
            self.count += 1

        def cleanup(self) -> None:  # pyright: ignore[reportImplicitOverride]
            _ = 1 / 0

    data: list[str] = []

    loop = Looper()
    assert loop.current_time.year > 2000
    assert loop.start_time.year == 1970  # hasn't started yet
    assert loop.elapsed_time.seconds > 0
    assert loop.iteration == 0
    assert loop.loop_delay == 0
    assert not loop.loop_timer.isActive()
    assert loop.main_window.windowTitle() == "Looper"
    assert loop.max_iterations == -1
    assert loop.user_label.text() == ""
    loop.set_label_text("hi")
    assert loop.user_label.text() == "hi"

    loop.set_status_bar_text("foo")

    with pytest.raises(RuntimeError, match=r"Single shots are not enabled"):
        loop.loop_once()

    loop._call_loop()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001
    loop._update_elapsed_time_label()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001

    _ = loop.main_window.close()
    assert len(data) == 2
    assert data[0] == "Are you sure that you want to abort the loop?"
    assert data[1].endswith("division by zero\n")


def test_set_kwargs() -> None:
    class Looper(LoopUntilAbort):
        count: int = 0

        def loop(self) -> None:  # pyright: ignore[reportImplicitOverride]
            self.count += 1

    loop = Looper(
        loop_delay=100,
        max_iterations=1,
        single_shot=True,
        title="Foo",
        bg_color="white",
        text_color="black",
        font=24,
    )
    loop.cleanup()
    assert loop.main_window.windowTitle() == "Foo"
    assert loop.iteration == 0
    assert loop.loop_delay == 100
    assert loop.max_iterations == 1


def test_loop_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def critical(msg: str) -> None:
        data.append(msg)

    monkeypatch.setattr(loop_until_abort, "critical", critical)

    class Looper(LoopUntilAbort):
        count: int = 0

        def loop(self) -> None:  # pyright: ignore[reportImplicitOverride]
            _ = 1 / 0

    data: list[str] = []

    loop = Looper()
    loop._call_loop()  # pyright: ignore[reportPrivateUsage]  # noqa: SLF001

    assert len(data) == 1
    assert data[0].endswith("division by zero\n")
    assert loop.main_window.statusBar().currentMessage().startswith("Error occurred on")


def test_start(monkeypatch: pytest.MonkeyPatch) -> None:
    def information(msg: str) -> None:
        data.append(msg)

    monkeypatch.setattr(loop_until_abort, "information", information)

    def mock() -> None:
        return

    class Looper(LoopUntilAbort):
        count: int = 0

        def loop(self) -> None:  # pyright: ignore[reportImplicitOverride]
            self.count += 1

    data: list[str] = []
    loop = Looper(single_shot=True, max_iterations=1)
    loop.main_window.show = mock  # type: ignore[method-assign]
    loop._app.exec = mock  # type: ignore[method-assign, assignment]  # pyright: ignore[reportAttributeAccessIssue, reportPrivateUsage]  # noqa: SLF001
    loop.start()
    loop.loop_once()

    loop = Looper(loop_delay=10, max_iterations=1)
    loop.main_window.show = mock  # type: ignore[method-assign]
    loop._app.exec = mock  # type: ignore[method-assign, assignment]  # pyright: ignore[reportAttributeAccessIssue, reportPrivateUsage]  # noqa: SLF001
    loop.start()
    loop.start()

    assert data == ["Maximum number of iterations reached (1)"]
    assert loop.main_window.statusBar().currentMessage() == "Maximum number of iterations reached (1)"

    _ = loop.main_window.close()
