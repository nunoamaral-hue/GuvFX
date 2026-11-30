"""Application-boundary read authorization for the TIM IS6FX #50 SEALED store (GFX-TIM-IS6-50-SEAL, ADR-0140).

The sealed store (``tim_is6_50_sealed_store``) is the MECHANISM: it returns payload rows only when the role it is
handed permits it. This module is the BOUNDARY that supplies that role, and it does so from the AUTHENTICATED
service principal -- never from caller input:

  * ``IdentityRoleRegistry`` maps authenticated service principals (OS/service identities) to reader roles. An
    unmapped principal resolves to NOTHING -> the store denies it (deny-unknown). Only roles the store recognises
    (``capture`` + the blocked ``evaluator``/``researcher``/``release_builder``) may be registered.
  * ``SealedReadAuthority.read_rows`` resolves the CURRENT authenticated principal via an injected
    ``principal_provider`` (default: the OS account of the EFFECTIVE UID via a trusted ``pwd`` lookup -- NOT
    ``$LOGNAME``/``$USER``), derives the role through the registry, and reads at the TRUSTED current time from an
    injected ``clock_provider`` (default: the system UTC clock). An unresolved principal/clock fails closed. It
    exposes NEITHER a role NOR a time argument, so a blocked principal cannot read rows by supplying an alternate
    role nor by asserting a post-close clock, and an unknown identity cannot read at all.

Deployment contract: run each service identity as its own OS account and register that account here. The barrier
is then enforced at TWO layers -- the OS ACLs on the sealed root (only ``capture`` can traverse/read the files)
AND this application boundary (the role is derived from the authenticated principal). Both must hold; see
``docs/TIM_IS6_50_RUNNER_AND_READ_AUTHORITY.md`` for how the operator tests the real identities on the chosen
filesystem. This module performs no network, MT5, broker, or evaluator call and reads no secret.
"""
from __future__ import annotations

from typing import Callable, Mapping

from .tim_is6_50_sealed_store import READER_ROLES, SealedAccessDenied, SealedStore


class ReadAuthorityError(RuntimeError):
    """Base class for a fail-closed read-authority configuration or resolution error."""


class UnknownIdentityError(ReadAuthorityError):
    """A principal is not a registered reader identity. Fail closed -- never a silent allow."""


class IdentityRoleRegistry:
    """An explicit, immutable {authenticated principal -> reader role} map. Fail-closed on an unknown principal
    or an unrecognised role. The registry is the ONLY place a principal becomes a role."""

    def __init__(self, mapping: Mapping[str, str]) -> None:
        if not isinstance(mapping, Mapping) or not mapping:
            raise ReadAuthorityError("identity->role mapping must be a non-empty mapping")
        clean: dict[str, str] = {}
        for principal, role in mapping.items():
            if not isinstance(principal, str) or not principal.strip():
                raise ReadAuthorityError("principal must be a non-empty string")
            if role not in READER_ROLES:
                raise ReadAuthorityError(
                    f"role {role!r} is not a known reader role {sorted(READER_ROLES)}")
            if principal in clean:
                raise ReadAuthorityError(f"duplicate principal {principal!r}")
            clean[principal] = role
        self._map = clean

    def role_for(self, principal: str) -> str:
        """Return the reader role bound to ``principal``; raise :class:`UnknownIdentityError` if unmapped.
        Suitable directly as the store's ``role_resolver``."""
        role = self._map.get(principal)
        if role is None:
            raise UnknownIdentityError("identity is not a registered reader principal")
        return role


def _default_principal_provider() -> str:
    """The authenticated OS identity, resolved from the EFFECTIVE UID via a TRUSTED OS lookup (``pwd``) -- NOT from
    ``$LOGNAME``/``$USER``/``$USERNAME`` (which a caller can set, e.g. ``getpass.getuser`` would honour them). In
    deployment each service identity runs as its own OS account, so this returns that account's name.

    Raises on a platform without POSIX uid semantics (e.g. Windows, which must inject its own trusted provider) or
    an unresolvable uid; ``SealedReadAuthority.read_rows`` turns any such failure into a fail-closed denial."""
    import os
    import pwd  # POSIX-only; ModuleNotFoundError on Windows -> fail closed (inject a trusted provider there)
    return pwd.getpwuid(os.geteuid()).pw_name


def _default_clock_provider() -> str:
    """The TRUSTED current time as a canonical UTC 'Z' instant. The pre-close gate compares against this, so a
    caller cannot assert the clock (e.g. a future post-close instant) any more than it can assert its role."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class SealedReadAuthority:
    """The application boundary for reading sealed rows. The effective role is derived from the authenticated
    principal AND the close comparison uses a TRUSTED clock -- NEITHER is caller-asserted."""

    def __init__(self, store: SealedStore, registry: IdentityRoleRegistry, *,
                 principal_provider: Callable[[], str] = _default_principal_provider,
                 clock_provider: Callable[[], str] = _default_clock_provider) -> None:
        self._store = store
        self._registry = registry
        self._principal_provider = principal_provider
        self._clock_provider = clock_provider

    def effective_principal(self) -> str:
        return self._principal_provider()

    def effective_role(self) -> str:
        """The role the current authenticated principal resolves to (raises for an unknown identity)."""
        return self._registry.role_for(self._principal_provider())

    def read_rows(self, *, artifact_key: str) -> bytes:
        """Return sealed payload bytes iff the CURRENT authenticated principal's derived role is permitted at the
        TRUSTED current time. There is NO role argument AND NO time argument, so a blocked principal can assert
        neither an alternate role nor a post-close clock. If the principal or the clock cannot be resolved from
        their trusted sources, the read is DENIED (unresolved identity -> fail closed); an unregistered identity is
        denied by the registry. Fail closed throughout."""
        try:
            principal = self._principal_provider()
            now_utc = self._clock_provider()
        except Exception as exc:  # unresolved identity / clock -> deny, never leak
            raise SealedAccessDenied("reader identity or clock could not be resolved from a trusted source") from exc
        return self._store.read_payload(reader_principal=principal, role_resolver=self._registry.role_for,
                                        artifact_key=artifact_key, now_utc=now_utc)
