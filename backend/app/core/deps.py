"""Reusable FastAPI dependencies: DB session, current user, RBAC guards."""
from __future__ import annotations

from collections.abc import Callable, Iterable

from fastapi import Depends, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.exceptions import AuthenticationError, PermissionDeniedError
from app.core.rbac import ADMIN_ROLES, Permission, Role
from app.core.security import decode_token
from app.models.user import User

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.API_V1_PREFIX}/auth/login", auto_error=False
)


def get_current_user(
    request: Request,
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not token:
        raise AuthenticationError("Not authenticated.")
    try:
        payload = decode_token(token, expected_type="access")
    except ValueError as exc:
        raise AuthenticationError(str(exc)) from exc

    user_id = payload.get("sub")
    if not user_id:
        raise AuthenticationError("Invalid token payload.")

    user = db.get(User, int(user_id))
    if not user or not user.is_active:
        raise AuthenticationError("User not found or inactive.")

    request.state.user_id = user.id
    return user


def get_current_active_verified_user(
    user: User = Depends(get_current_user),
) -> User:
    if not user.is_email_verified:
        raise PermissionDeniedError("Email address is not verified.")
    return user


def get_optional_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User | None:
    if not token:
        return None
    try:
        payload = decode_token(token, expected_type="access")
        return db.get(User, int(payload["sub"]))
    except (ValueError, KeyError, TypeError):
        return None


def require_roles(*roles: Role | str) -> Callable[..., User]:
    """Dependency factory: require the user to have at least one of ``roles``."""
    role_values = {r.value if isinstance(r, Role) else r for r in roles}

    def _dep(user: User = Depends(get_current_user)) -> User:
        if not user.role_names.intersection(role_values):
            raise PermissionDeniedError(
                f"Requires one of roles: {', '.join(sorted(role_values))}."
            )
        return user

    return _dep


def require_permissions(*perms: Permission | str) -> Callable[..., User]:
    """Dependency factory: require the user to hold all listed permissions."""
    perm_values = {p.value if isinstance(p, Permission) else p for p in perms}

    def _dep(user: User = Depends(get_current_user)) -> User:
        missing = perm_values - user.permission_codes
        if missing:
            raise PermissionDeniedError(
                f"Missing required permission(s): {', '.join(sorted(missing))}."
            )
        return user

    return _dep


def require_admin(user: User = Depends(get_current_user)) -> User:
    if not user.role_names.intersection({r.value for r in ADMIN_ROLES}):
        raise PermissionDeniedError("Administrator access required.")
    return user


def require_super_admin(user: User = Depends(get_current_user)) -> User:
    if Role.SUPER_ADMINISTRATOR.value not in user.role_names:
        raise PermissionDeniedError("Super administrator access required.")
    return user


def user_ids_with_role(db: Session, role: Role) -> Iterable[int]:
    stmt = select(User.id).join(User.roles).where(User.roles.any(name=role.value))
    return [row[0] for row in db.execute(stmt).all()]
