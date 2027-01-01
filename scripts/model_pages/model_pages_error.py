"""Expected failure while building the model pages."""

from __future__ import annotations


class ModelPagesError(Exception):
    """The model pages could not be built from the given checkout."""
