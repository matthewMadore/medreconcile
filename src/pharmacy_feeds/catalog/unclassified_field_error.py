"""Error for a field that nobody classified."""


class UnclassifiedFieldError(Exception):
    """A field has no classification, so the run must stop."""
