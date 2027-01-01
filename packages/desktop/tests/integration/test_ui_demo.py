import penzo

from penzo_desktop import _demo

_PASSWORD = "test-password-123"  # noqa: S105
_DATA = {
    "family": "Demo Family",
    "password": _PASSWORD,
    "institutions": [
        {"name": "Penzo", "kind": "bank", "country": "GB"},
        {"name": "Riverside Credit Union", "kind": "building_society", "country": "US"},
    ],
    "categories": [
        {"name": "Pets", "subcategories": [{"name": "Vet"}]},
        {"name": "groceries", "subcategories": [{"name": "Farm shop"}]},
    ],
    "merchants": [
        {"name": "Hillside Vets", "category": "Pets", "subcategory": "Vet", "region": "uk"},
        {"name": "Green Acre Farm", "category": "Groceries"},
    ],
    "admin": {
        "name": "Alex",
        "age": 40,
        "accounts": [
            {
                "name": "Everyday",
                "type": "current",
                "currency": "GBP",
                "institution": "Monzo",
                "country": "GB",
            }
        ],
    },
    "members": [
        {
            "name": "Sam",
            "type": "adult",
            "age": 38,
            "avatar": "bird",
            "accounts": [
                {
                    "name": "Rainy day",
                    "type": "savings",
                    "currency": "INR",
                    "institution": "HDFC",
                    "country": "IN",
                }
            ],
        },
        {
            "name": "Riley",
            "type": "junior",
            "age": 10,
            "avatar": "bug",
            "accounts": [
                {
                    "name": "Piggy bank",
                    "type": "cash",
                    "currency": "GBP",
                    "country": "GB",
                    "transactions": [
                        {"description": "Pocket money", "amount_minor": 1000, "day_of_month": 1},
                        {
                            "description": "Comic",
                            "amount_minor": -599,
                            "days_ago": 20,
                            "category": "Pets",
                            "subcategory": "Vet",
                        },
                    ],
                }
            ],
        },
    ],
}


def test_every_demo_profile_can_sign_in() -> None:
    with _demo._demo_data(_DATA) as folder, penzo.client(folder) as client:
        family = client.families.list()[0]
        profiles = client.families.sign_ins(family.id)

        assert [p.name for p in profiles] == ["Alex", "Sam", "Riley"]
        for profile in profiles:
            client.families.login(family.name, _PASSWORD, profile.id).profiles.list()

    assert not folder.exists()


def test_demo_adults_have_an_account_in_different_countries() -> None:
    with _demo._demo_data(_DATA) as folder, penzo.client(folder) as client:
        family = client.families.list()[0]
        held = {}
        for profile in client.families.sign_ins(family.id):
            session = client.families.login(family.name, _PASSWORD, profile.id)
            held[profile.name] = [
                (str(a.type), str(a.currency), a.country.code) for a in session.accounts.list()
            ]

    assert held == {
        "Alex": [("current", "GBP", "GB")],
        "Sam": [("savings", "INR", "IN")],
        "Riley": [("cash", "GBP", "GB")],
    }


def test_demo_family_has_its_own_banks_waiting_for_approval() -> None:
    with _demo._demo_data(_DATA) as folder, penzo.client(folder) as client:
        family = client.families.list()[0]
        institutions = client.families.login(family.name, _PASSWORD).institutions
        own = [each.name for each in institutions.list() if each.custom]
        waiting = institutions.pending()

    assert own == ["Penzo", "Riverside Credit Union"]
    assert len(waiting) == 2


def test_demo_has_its_own_categories_and_merchants() -> None:
    with _demo._demo_data(_DATA) as folder, penzo.client(folder) as client:
        family = client.families.list()[0]
        session = client.families.login(family.name, _PASSWORD)
        categories = session.categories.list()
        names = {each.id: each.name for each in categories}
        own = {(each.name, names.get(each.parent_id or "")) for each in categories if each.custom}
        merchants = {
            each.name: names[each.category_id or ""]
            for each in session.merchants.list()
            if each.name in ("Hillside Vets", "Green Acre Farm")
        }

    assert own == {("Pets", None), ("Vet", "Pets"), ("Farm shop", "Groceries")}
    assert merchants == {"Hillside Vets": "Vet", "Green Acre Farm": "Groceries"}


def test_demo_transactions_cover_two_years() -> None:
    with _demo._demo_data(_DATA) as folder, penzo.client(folder) as client:
        family = client.families.list()[0]
        riley = client.families.sign_ins(family.id)[2]
        session = client.families.login(family.name, _PASSWORD, riley.id)
        account = session.accounts.list()[0]

    # Pocket money on the 1st of this month and the 23 before it, and the one comic.
    assert account.net_minor == 24 * 1000 - 599
