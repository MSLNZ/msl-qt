# Qt Abstraction

Whether you use [PySide6] or [PyQt6] as the [binding][] to the [Qt] Framework, the following [Qt] modules and classes are importable from the top level.

```python
from msl.qt import (
    Property,
    Qt,
    QtCore,
    QtGui,
    QtSvg,
    QtWidgets,
    Signal,
    Slot,
)
```

The binding is chosen when `msl.qt` is imported. If only one of [PySide6] or [PyQt6] is installed, then that binding is used. If both are installed in the Python environment then [PySide6] is used by default. To explicitly specify a binding, define a `QT_API` environment variable with the value being the name of the binding that you want to use, e.g., `QT_API=PyQt6`. If you want to specify the binding, then the `QT_API` environment variable must be defined before `msl.qt` is imported.

## PyQt6 Compatibility

If you are using [PyQt6] as the [binding][], the following aliases should be used instead.

| PyQt6                 | Alias                               |
| --------------------- | ----------------------------------- |
| `QtCore.pyqtProperty` | [Property][msl.qt.binding.Property] |
| `QtCore.pyqtSignal`   | [Signal][msl.qt.binding.Signal]     |
| `QtCore.pyqtSlot`     | [Slot][msl.qt.binding.Slot]         |

Unscoped enum access is supported for the `QtCore`, `QtWidgets`, `QtGui`, `QtSvg` modules. For example,

```pycon
>>> from msl.qt import Qt
>>> assert Qt.AlignmentFlag.AlignLeft == Qt.AlignLeft

```

## Qt Application

You can create, or get the instance of, the [QApplication][msl.qt.binding.QtWidgets.QApplication] by calling the [application][msl.qt.binding.application] function. There is a single [QApplication][msl.qt.binding.QtWidgets.QApplication] instance during the lifetime of your application. Calling this function multiple times will return the same instance.

```pycon
>>> from msl.qt import application
>>> app = application()
>>> assert app is application()

```

## Qt Binding

You can access information about which [binding][] is used,

```pycon
>>> from msl.qt import binding

```

which is an instance of [Binding][msl.qt.binding.Binding].

<!--
>>> from msl.qt.binding import Binding
>>> binding = Binding(name='PySide6', version='', qt_version='6.12.0', version_info=(), qt_version_info=())

-->

```pycon
>>> binding.name
'PySide6'
>>> binding.qt_version
'6.12.0'

```

[Qt]: https://www.qt.io/
[PySide6]: https://doc.qt.io/qtforpython-6/
[PyQt6]: https://www.riverbankcomputing.com/software/pyqt/
