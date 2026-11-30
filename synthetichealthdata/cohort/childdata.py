"""The parameters of the cohort's children (children.toml)."""

from __future__ import annotations

import tomllib
from functools import cache
from importlib.resources import files
from typing import Any


@cache
def parameters() -> dict[str, Any]:
    text = files("synthetichealthdata.data").joinpath("children.toml").read_text("utf-8")
    return tomllib.loads(text)
