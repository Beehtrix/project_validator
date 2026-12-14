"""What a CMake variable settles to in one CI build: its compiler, platform and build type, and the variables the
configure command defines with `-D`.

Read from the `BuildSetting` facts: a `set()` the build files make wins, then the command's `-D`, then an `option()` or
cache default. A setting counts where its compiler, platform and build type allow the build and every switch it
requires holds; a switch the build files don't settle (a compiler check such as `HAS_ASAN_LINK_SUPPORT`) is taken to
hold, as `facts.practices` takes it. Settings that disagree leave the value unsettled.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass

from project_validator.build_systems.cmake.conditions import constant
from project_validator.facts import Facts
from project_validator.facts.build import BuildSetting
from project_validator.facts.conditions import DIMENSIONS, NOT, OTHER

# An expression CI leaves unresolved in a `-D` name (`${{ env.PROJECT_NAME }}_X`, `${PREFIX}_X`).
_UNRESOLVED = re.compile(r"\$\{\{.*?\}\}|\$\{\w+\}|\$\w+")


@dataclass(frozen=True, slots=True, kw_only=True)
class Build:
    """One CI build: its compiler, platform and build type (`debug`, `release`; None: not known)."""

    compiler: str
    platform: str
    configuration: str | None = None


def defined(names: Mapping[str, str], facts: Facts) -> dict[str, str]:
    """`-D` definitions by the names the build files give them: a name with an unresolved part matches the one
    variable the build files set or test it can be (`${{ env.PROJECT_NAME }}_X` is `myproject_X`); else it is kept
    as is."""
    settings = [setting for setting in facts.of(BuildSetting) if setting.build_system == "CMake"]
    known = {setting.name for setting in settings} | {
        switch.removeprefix(NOT) for setting in settings for switch in setting.applies.requires
    }
    found: dict[str, str] = {}
    for name, value in names.items():
        matches = []
        if _UNRESOLVED.search(name):
            pattern = re.compile(r"\w*".join(map(re.escape, _UNRESOLVED.split(name))))
            matches = [candidate for candidate in known if pattern.fullmatch(candidate)]
        found[matches[0] if len(matches) == 1 else name] = value
    return found


def settled(name: str, build: Build, definitions: Mapping[str, str], facts: Facts) -> bool | None:
    """Whether variable `name` is on in `build`, configured with `definitions` (by the build files' names); None
    when nothing settles it."""
    return _value(name, build, definitions, facts, frozenset())


def _value(name: str, build: Build, definitions: Mapping[str, str], facts: Facts, seen: frozenset[str]) -> bool | None:
    if name in seen:
        return None
    seen |= {name}
    settings = [
        setting for setting in facts.of(BuildSetting) if setting.build_system == "CMake" and setting.name == name
    ]
    # A setting the build files make wins over a `-D`, which wins over a default (`option()`, a cache default).
    if made := _values([setting for setting in settings if not setting.default], build, definitions, facts, seen):
        return _one(made)
    if name in definitions:
        return constant(definitions[name])
    return _one(_values([setting for setting in settings if setting.default], build, definitions, facts, seen))


def _values(
    settings: list[BuildSetting], build: Build, definitions: Mapping[str, str], facts: Facts, seen: frozenset[str]
) -> set[bool | None]:
    """The values `settings` give where they apply in `build`."""
    return {
        constant(setting.value)
        for setting in settings
        if _applies(setting, build) and _holds(setting, build, definitions, facts, seen)
    }


def _one(values: set[bool | None]) -> bool | None:
    """The value all agree on; None when they disagree or there is none."""
    return values.pop() if len(values) == 1 else None


def _applies(setting: BuildSetting, build: Build) -> bool:
    applies = setting.applies
    return (
        _known("compilers", build.compiler) in applies.allowed("compilers")
        and _known("platforms", build.platform) in applies.allowed("platforms")
        and (build.configuration is None or build.configuration in applies.allowed("configurations"))
    )


def _known(dimension: str, value: str) -> str:
    """`value` as the dimension names it: one it does not name is "other"."""
    return value if value in DIMENSIONS[dimension] else OTHER


def _holds(
    setting: BuildSetting, build: Build, definitions: Mapping[str, str], facts: Facts, seen: frozenset[str]
) -> bool:
    for switch in setting.applies.requires:
        name = switch.removeprefix(NOT)
        # A switch nothing settles holds, so its negation does not.
        value = _value(name, build, definitions, facts, seen)
        if (True if value is None else value) is (switch != name):
            return False
    return True


__all__ = ["Build", "defined", "settled"]
