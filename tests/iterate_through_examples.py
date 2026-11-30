"""Sequentially run each example and prompt function."""

from __future__ import annotations

from functools import partial
from inspect import getmembers, isfunction

from msl.examples.qt import mapping
from msl.qt import binding, prompt


def run() -> None:
    # Move LoopSleep to the end since it can sometimes crash when iterating through examples.
    # Running LoopSleep alone doesn't crash
    loop_sleep_func = mapping.pop("LoopSleep")

    for name, item in getmembers(prompt, isfunction):
        if name.startswith("_") or name in {
            "application",
            "comment",
            "rescale_icon",
            "screen_geometry",
            "to_qcolor",
            "to_qfont",
            "to_qicon",
        }:
            continue

        if name in ["file", "files", "folder", "save"]:
            mapping[name] = item
        elif name == "item":
            mapping[name] = partial(item, name, items=[1, 2, 3])
        else:
            mapping[name] = partial(item, name)

    mapping["LoopSleep"] = loop_sleep_func

    print(f"Using {binding}")  # noqa: T201
    n = len(mapping)
    for i, example in enumerate(mapping.values(), start=1):
        example()
        if i > 0 and not prompt.yes_no(f"{n - i} examples remain.\nContinue?"):
            break


if __name__ == "__main__":
    run()
