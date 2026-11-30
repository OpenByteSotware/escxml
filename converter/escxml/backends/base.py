from abc import ABC, abstractmethod
from pathlib import Path

class Backend(ABC):
    """Target-language generation boundary. Backends consume normalized IR only."""
    name = "abstract"

    @abstractmethod
    def emit(self, machine, output: Path, options):
        raise NotImplementedError
