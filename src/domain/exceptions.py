class ChessError(Exception):
    """Domain-specific exception raised for invalid chess operations."""

    def __str__(self) -> str:
        message = self.args[0] if self.args else "Unknown error"
        return f"ChessError: {message}"
