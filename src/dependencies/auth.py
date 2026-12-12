
from src.config import settings


def get_current_user_id() -> int:
    return settings.dev_user_id
