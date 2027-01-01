# Countries

`Country` has a member for every ISO 3166-1 country and territory. It needs no family or sign-in.

- [Use a country](#use-a-country)
- [List the countries](#list-the-countries)
- [Where countries are used](#where-countries-are-used)

## Use a country

Each member is also its two letter code, so you can pass `Country.GB` or `"GB"`. `.code` gives the
code and `.full_name` the name.

```python
from penzo.countries import Country

print(Country.GB)  # GB
print(Country.GB.code)  # GB
print(Country.GB.full_name)  # United Kingdom
print(Country.GB == "GB")  # True
print(Country("IN").full_name)  # India
```

The UK's code is `GB`, not `UK`. A code that is not in the list raises `ValueError`.

## List the countries

`country_codes()` returns every code, in order.

```python
from penzo.countries import Country, country_codes

print(country_codes()[:3])  # ['AD', 'AE', 'AF']
print(len(country_codes()) == len(Country))  # True
```

## Where countries are used

- [Accounts](accounts/adding.md#country): the country an account is held in.
- [Institutions](institutions/README.md): where a shipped institution operates, and the country of one you
  add.
- [Profiles](profiles/README.md): a tax region belongs to a country, so `TaxRegion.UK.country` is
  `Country.GB`.
