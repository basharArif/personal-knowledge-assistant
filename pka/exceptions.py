class PKABaseError(Exception):
    """Base exception for all PKA errors."""


class PKAFileError(PKABaseError):
    """Raised when a file operation fails."""


class PKADatabaseError(PKABaseError):
    """Raised when a database operation fails."""


class PKALLMError(PKABaseError):
    """Raised when an LLM operation fails."""
