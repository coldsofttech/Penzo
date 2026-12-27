import penzo

from penzo_desktop import _demo


def test_every_demo_profile_can_sign_in() -> None:
    with _demo._demo_data(seed=True) as folder, penzo.client(folder) as client:
        family = client.family.list()[0]
        profiles = client.family.sign_ins(family.id)

        assert [p.name for p in profiles] == ["Alex", "Sam", "Riley"]
        for profile in profiles:
            client.family.login(family.name, _demo._PASSWORD, profile.id).profiles.list()

    assert not folder.exists()


def test_demo_adults_have_an_account_in_different_countries() -> None:
    with _demo._demo_data(seed=True) as folder, penzo.client(folder) as client:
        family = client.family.list()[0]
        held = {}
        for profile in client.family.sign_ins(family.id):
            session = client.family.login(family.name, _demo._PASSWORD, profile.id)
            held[profile.name] = [
                (str(a.type), str(a.currency), a.country.code) for a in session.accounts.list()
            ]

    assert held == {
        "Alex": [("current", "GBP", "GB")],
        "Sam": [("savings", "INR", "IN")],
        "Riley": [],
    }


def test_demo_family_has_its_own_banks_and_nothing_to_approve() -> None:
    with _demo._demo_data(seed=True) as folder, penzo.client(folder) as client:
        family = client.family.list()[0]
        institutions = client.family.login(family.name, _demo._PASSWORD).institutions
        own = [each.name for each in institutions.list() if each.custom]
        waiting = institutions.pending()

    assert own == ["Penzo", "Riverside Credit Union"]
    assert waiting == []
