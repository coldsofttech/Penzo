import penzo

from penzo_desktop import _demo

_LUNCH = {"description": "Lunch", "amount_minor": -500, "category": "Treats", "subcategory": "Cake"}
_DATA = {
    "family": "Test Family",
    "password": "test-password-123",
    "categories": [{"name": "Treats", "type": "spend", "subcategories": [{"name": "Cake"}]}],
    "merchants": [{"name": "Corner Bakery", "category": "Treats", "subcategory": "Cake"}],
    "admin": {
        "name": "Alex",
        "age": 40,
        "accounts": [
            {
                "name": "Wallet",
                "type": "cash",
                "currency": "GBP",
                "transactions": [
                    {**_LUNCH, "days_ago": 0},
                    {"description": "Rent", "amount_minor": -900, "day_of_month": 1, "months": 2},
                ],
            }
        ],
    },
    "members": [
        {
            "name": "Sam",
            "type": "adult",
            "age": 30,
            "accounts": [
                {
                    "name": "Purse",
                    "type": "cash",
                    "currency": "GBP",
                    "transactions": [{**_LUNCH, "days_ago": 1}],
                }
            ],
        }
    ],
}


def test_sample_accounts_and_catalog_are_added() -> None:
    with _demo._demo_data(_DATA) as folder, penzo.client(folder) as client:
        session = client.families.login("Test Family", "test-password-123")
        wallet = session.accounts.list()[0]
        merchants = [each.name for each in session.merchants.list()]

        assert wallet.name == "Wallet"
        assert "Corner Bakery" in merchants
