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
