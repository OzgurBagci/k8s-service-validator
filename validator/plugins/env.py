from ..plugin import *

class EnvPlugin:
    """Validates the 'env' field."""
    
    def validate(self, config: Dict[str, Any], file_path: Path) -> List[str]:
        errors: List[str] = []
        env_vars = config.get('env')  # 'env' is optional

        if env_vars is None:
            return []  # Not present, which is valid

        if not isinstance(env_vars, dict):
            return ["'env' field must be a dictionary (key-value pairs)"]
        
        for key in env_vars:
            # Check for uppercase keys
            if not isinstance(key, str) or not key.isupper() or not key.isidentifier():
                errors.append(
                    f"Environment variable key '{key}' is not a valid "
                    "uppercase identifier"
                )
        return errors
