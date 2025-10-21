from typing import List

from ..plugin import ValidatorPlugin

# Import modules here
from .env import EnvPlugin
from .image import ImagePlugin
from .replicas import ReplicasPlugin
from .required_keys import RequiredKeysPlugin

ENABLED_MODULES: List[ValidatorPlugin] = [EnvPlugin(), ImagePlugin(), ReplicasPlugin(), RequiredKeysPlugin()] # Add module instances here to enable them

def get_plugins() -> List[ValidatorPlugin]:
    return ENABLED_MODULES
