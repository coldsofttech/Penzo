"""How much of each of the plan's limits the family and the signed-in profile use."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

    from .._session import FamilySession
    from ._home_model import PlanUsage

__all__: list[str] = []


def _plan_usage(family: FamilySession) -> tuple[PlanUsage, ...]:
    """Return every limit of the plan with how much of it is used."""
    from penzo.accounts._validation._rules import _group_of

    from ._home_model import PlanUsage

    plan = family._families
    profiles = family.profiles.list()
    types = [profile.type.value for profile in profiles]
    own = next(p.type.value for p in profiles if p.id == family.profile_id)
    groups = [_group_of(account.type.value) for account in family.accounts.list()]
    with family._sessions()() as session:
        custom = _custom_counts(session)
    return (
        PlanUsage("families", len(plan.list()), plan._limit()),
        PlanUsage("adults", types.count("adult"), plan._profile_limit("adult")),
        PlanUsage("juniors", types.count("junior"), plan._profile_limit("junior")),
        *(
            PlanUsage(group, groups.count(group), plan._account_limit(group, own))
            for group in ("current", "savings", "credit")
        ),
        PlanUsage("institutions", custom["institutions"], plan._custom_institution_limit()),
        PlanUsage("merchants", custom["merchants"], plan._custom_merchant_limit()),
        PlanUsage("categories", custom["categories"], plan._category_limit("custom")),
        PlanUsage("subcategories", custom["subcategories"], plan._category_limit("subcategory")),
    )


def _custom_counts(session: Session) -> dict[str, int]:
    """Count what the family added itself. Subcategories: the most in any one category."""
    from sqlalchemy import func, select

    from penzo._db._vault_migrations._tables._category_tables import _CategoryRow, _MerchantRow
    from penzo._db._vault_migrations._tables._institution_tables import _InstitutionRow

    def count(table: Any, *where: Any) -> int:
        query = select(func.count()).select_from(table).where(table.deleted_at.is_(None), *where)
        return session.scalar(query) or 0

    per_category = (
        select(func.count())
        .where(
            _CategoryRow.deleted_at.is_(None),
            _CategoryRow.key.is_(None),
            _CategoryRow.parent_id.is_not(None),
        )
        .group_by(_CategoryRow.parent_id)
    )
    return {
        "institutions": count(_InstitutionRow),
        "merchants": count(_MerchantRow, _MerchantRow.system.is_(False)),
        "categories": count(
            _CategoryRow, _CategoryRow.key.is_(None), _CategoryRow.parent_id.is_(None)
        ),
        "subcategories": max(session.scalars(per_category), default=0),
    }
