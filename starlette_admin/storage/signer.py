"""Signed, expiring URLs for private files.

Storage keys and record ids are predictable, so knowledge of a URL path
alone must not grant access. URL builders generate `?expires=<ts>&sig=<hmac>`
(`expires` is the epoch encoding of a timezone-aware UTC `datetime`);
serve handlers reject missing, invalid, or expired signatures with 403 before
touching the backend. Public `LocalStorage` (`public=True`) serves permanent
unsigned URLs.
"""

import hashlib
import hmac
import secrets
from datetime import UTC, datetime, timedelta

from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.status import HTTP_403_FORBIDDEN

DEFAULT_SIGNED_URL_LIFETIME = 300

_MESSAGE_FMT = "{storage}:{key}:{expires_at}"


def _get_secret(request: Request) -> str:
    """Read the admin secret from `request.app.state`.

    Raises:
        RuntimeError: If `BaseAdmin.mount_to()` has not run yet.
    """
    secret = getattr(getattr(request.app, "state", None), "ADMIN_SECRET_KEY", None)
    if not secret:
        raise RuntimeError("ADMIN_SECRET_KEY is not set on request.app.state. ")
    return secret


def _as_utc(expires_at: datetime | int) -> datetime:
    """Normalize `expires_at` to a timezone-aware UTC datetime."""
    if isinstance(expires_at, int):
        return datetime.fromtimestamp(expires_at, tz=UTC)
    if isinstance(expires_at, datetime):
        if expires_at.tzinfo is None:
            return expires_at.replace(tzinfo=UTC)
        return expires_at.astimezone(UTC)
    raise TypeError(f"expires_at must be datetime or int, got {type(expires_at)!r}")


def _as_timestamp(expires_at: datetime | int) -> int:
    """Encode `expires_at` as epoch seconds for URLs and HMAC messages."""
    if isinstance(expires_at, int):
        return expires_at
    return int(_as_utc(expires_at).timestamp())


def sign(request: Request, storage: str, key: str, expires_at: datetime | int) -> str:
    """Compute the hex HMAC-SHA256 for `storage:key:expires_at`.

    The secret is read from `request` via the private secret helper.
    `expires_at` is a timezone-aware UTC datetime (an epoch `int` is
    accepted for backwards compatibility); it is encoded as epoch
    seconds in the signed message.
    """
    secret = _get_secret(request)
    ts = _as_timestamp(expires_at)
    msg = _MESSAGE_FMT.format(storage=storage, key=key, expires_at=ts).encode()
    return hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()


def verify(
    request: Request, storage: str, key: str, expires_at: datetime | int, sig: str
) -> bool:
    """Return True only if `sig` matches and `expires_at` is still in the future.

    Expiry is compared as timezone-aware UTC datetimes
    (`expires_at` vs `datetime.now(UTC)`).
    """
    if _as_utc(expires_at) < datetime.now(UTC):
        return False
    expected = sign(request, storage, key, expires_at)
    return secrets.compare_digest(expected, sig)


def sign_resource(request: Request, resource: str, expires_at: datetime | int) -> str:
    """Compute the hex HMAC-SHA256 for `resource:expires_at`.

    The secret is read from `request` via the private secret helper.
    `expires_at` is a timezone-aware UTC datetime (an epoch `int` is
    accepted for backwards compatibility); it is encoded as epoch
    seconds in the signed message.
    """
    secret = _get_secret(request)
    ts = _as_timestamp(expires_at)
    msg = f"{resource}:{ts}".encode()
    return hmac.new(secret.encode(), msg, hashlib.sha256).hexdigest()


def verify_resource(
    request: Request, resource: str, expires_at: datetime | int, sig: str
) -> bool:
    """Return True only if `sig` matches and `expires_at` is still in the future.

    Expiry is compared as timezone-aware UTC datetimes
    (`expires_at` vs `datetime.now(UTC)`).
    """
    if _as_utc(expires_at) < datetime.now(UTC):
        return False
    return secrets.compare_digest(sign_resource(request, resource, expires_at), sig)


def signed_params(
    request: Request, resource: str, lifetime: int = DEFAULT_SIGNED_URL_LIFETIME
) -> tuple[datetime, str]:
    """Return the `(expires_at, sig)` pair to append to a file URL.

    `expires_at` is `datetime.now(UTC) + lifetime`; callers encode it as
    epoch seconds (`int(expires_at.timestamp())`) in the `?expires=` query.
    """
    expires_at = datetime.now(UTC).replace(microsecond=0) + timedelta(seconds=lifetime)
    return expires_at, sign_resource(request, resource, expires_at)


def require_resource_signature(request: Request, resource: str) -> datetime:
    """Check the `?expires=&sig=` query against `resource`.

    Returns the valid `expires_at` as a timezone-aware UTC datetime.
    Raises 403 when the query is missing, malformed, expired, or forged.
    Check before any backend lookup so bad signatures never reveal whether
    the file exists.
    """
    try:
        raw = request.query_params.get("expires", "")
        expires_at = datetime.fromtimestamp(int(raw), tz=UTC)
        sig = request.query_params.get("sig", "")
    except (ValueError, OverflowError, OSError, TypeError):
        raise HTTPException(HTTP_403_FORBIDDEN) from None
    if not sig or not verify_resource(request, resource, expires_at, sig):
        raise HTTPException(HTTP_403_FORBIDDEN)
    return expires_at
