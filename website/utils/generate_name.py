import uuid
from typing import Tuple


def generate_unique_name(director: str, base_name: str, extension: str) -> Tuple[str]:
    unique_name = str(uuid.uuid4())
    filename = f"{base_name}_{unique_name}.{extension}"
    filepath = f"{director}/{filename}"
    return filepath, filename
