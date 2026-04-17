from dataclasses import dataclass


@dataclass
class Document:
    """Представляет собой текстовый документ, подлежащий анализу."""

    name: str
    content: str
