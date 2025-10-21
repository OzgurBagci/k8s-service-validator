from ..plugin import *

class ImagePlugin:
    """Validates the 'image' field format."""
    
    # Pattern: <registry>/<service>:<version>
    IMAGE_PATTERN = re.compile(r"^[a-zA-Z0-9.-]+/[a-zA-Z0-9.-]+:[a-zA-Z0-9.-]+$")

    def validate(self, config: Dict[str, Any], file_path: Path) -> List[str]:
        if 'image' not in config:
            return []  # Handled by RequiredKeysPlugin
        
        image = config.get('image')
        if not isinstance(image, str) or not self.IMAGE_PATTERN.match(image):
            return [
                f"'image' field ('{image}') does not match pattern "
                "'<registry>/<service>:<version>'"
            ]
        return []
