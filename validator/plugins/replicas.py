from ..plugin import *

class ReplicasPlugin:
    """Validates the 'replicas' field."""
    
    def validate(self, config: Dict[str, Any], file_path: Path) -> List[str]:
        if 'replicas' not in config:
            return []  # Handled by RequiredKeysPlugin
        
        replicas = config['replicas']
        if not isinstance(replicas, int) or not (1 <= replicas <= 50):
            return ["'replicas' must be an integer between 1 and 50"]
        return []
