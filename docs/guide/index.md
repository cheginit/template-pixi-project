# Guide

Each guide page explains one task. `pixi r -e dev guides` runs every `python` block of
each page in order, as one script per page, so the examples stay correct. A block whose
fence follows a `<!-- not run -->` line is shown and never run.

```python
import package_name

print(package_name.hello("guide"))
```
