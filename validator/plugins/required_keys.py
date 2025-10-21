from ..plugin import *

class RequiredKeysPlugin:
    """Validates that required keys exist."""
    
    def __init__(self, keys: Set[str] = {'service', 'image', 'replicas'}):
        self.required_keys = keys

    def validate(self, config: Dict[str, Any], file_path: Path) -> List[str]:
        errors: List[str] = []
        for key in self.required_keys:
            if key not in config:
                errors.append(f"Missing required key: '{key}'")
        return errors
