"""Soft assertions.

A hard ``assert`` stops at the first failure; a soft assertion records every failure and
reports them together at the end of the test. This is invaluable for UI checks where you
want to know *all* the things wrong with a screen in one run, not just the first.
"""

from __future__ import annotations


class SoftAssertionError(AssertionError):
    """Raised at the end of a test if any soft check failed."""


class SoftAssert:
    """Collect assertion failures and raise them as a group via :meth:`assert_all`."""

    def __init__(self) -> None:
        self._failures: list[str] = []

    def check(self, condition: bool, message: str) -> bool:
        if not condition:
            self._failures.append(message)
        return condition

    def equals(self, actual: object, expected: object, label: str = "value") -> bool:
        return self.check(
            actual == expected,
            f"{label}: expected {expected!r} but got {actual!r}",
        )

    @property
    def failures(self) -> list[str]:
        return list(self._failures)

    def assert_all(self) -> None:
        if self._failures:
            summary = "\n".join(f"  - {item}" for item in self._failures)
            raise SoftAssertionError(
                f"{len(self._failures)} soft assertion(s) failed:\n{summary}"
            )
