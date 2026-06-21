"""
Compatibility shim for app.api.dependencies.

Eight endpoint modules import from this path. This module re-exports
every name they need from the canonical locations so that no endpoint
file needs to be modified just to fix the import.
"""
# Auth dependencies
from app.api.deps import (  # noqa: F401
    get_current_user,
    get_current_active_user,
    require_role,
)

# Database dependency
from app.db.session import get_db  # noqa: F401
