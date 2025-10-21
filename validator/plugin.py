import re

from typing import (Any, Dict, List, Protocol, Set)
from pathlib import Path

class ValidatorPlugin(Protocol):
    """
    Protocol defining the standard interface for a validation plugin.
    """
    def validate(self, config: Dict[str, Any], file_path: Path) -> List[str]:
        """
        Validates the configuration and returns a list of error messages.
        An empty list signifies a successful validation.
        """
        ...
