# Money

`Money` holds an amount in one currency exactly, as a whole number of minor units (pence, cents,
paise), so there are no floating point rounding surprises. It needs no family or sign-in.

- [Currencies](#currencies)
- [Make an amount](#make-an-amount)
- [Add, subtract and compare](#add-subtract-and-compare)
- [Money in and money out](#money-in-and-money-out)
- [Errors](#errors)

## Currencies

`Currency`, imported from `penzo.money`, has a member for every ISO currency code Penzo knows. Each
member is also its code, so you can pass `Currency.GBP` or `"GBP"`. `.code` gives the short form and
`.full_name` the full one.

```python
from penzo.money import Currency, currency_codes

print(Currency.GBP)  # GBP
print(Currency.GBP.code)  # GBP
print(Currency.GBP.full_name)  # Great British Pound
print(Currency.GBP == "GBP")  # True
print(Currency("INR").name)  # INR
print(len(currency_codes()) == len(Currency))  # True
```

## Make an amount

```python
from penzo.money import Money

price = Money.from_string("19.99", Currency.GBP)
print(price.minor_units)  # 1999
print(price.to_string(), price.currency)  # 19.99 GBP

print(Money(1999, Currency.GBP) == price)  # True: built from minor units
```

Currencies differ in how many decimal places they have:

```python
print(Money(500, Currency.JPY).to_string(), Money(500, Currency.JPY).exponent)  # 500 0
print(Money(500, Currency.GBP).to_string(), Money(500, Currency.GBP).exponent)  # 5.00 2
print(Money(500, Currency.BHD).to_string(), Money(500, Currency.BHD).exponent)  # 0.500 3
```

`from_string` takes plain digits with an optional `-` and decimal point. It refuses commas, spaces,
exponent notation and more decimal places than the currency has.

## Show an amount

`format` adds the currency's symbol and groups the digits with its default separators, for display
only. `symbol` gives the symbol alone, or the code where there is no common one. Store and send
`to_string`, which `from_string` can read back.

```python
print(Money(125000000, Currency.GBP).format())  # £1,250,000.00
print(Money(125000000, Currency.EUR).format())  # €1.250.000,00
print(Currency.EUR.decimal_separator, Currency.EUR.thousands_separator)  # , .
```

There is one default per currency. Countries that share a currency can write it differently, and
digits are always grouped in threes.

## Add, subtract and compare

```python
rent = Money.from_string("850", Currency.GBP)
bills = Money.from_string("120.50", Currency.GBP)

print((rent + bills).to_string())  # 970.50
print((rent - bills).to_string())  # 729.50
print((-rent).to_string())  # -850.00
print(rent > bills)  # True
```

Both sides must be in the same currency. Penzo does not convert between currencies.

## Money in and money out

Money out is negative and money in is positive, as seen from the account.

```python
from penzo.money import direction_of, inflow, outflow, to_account_sign

coffee = outflow(Money.from_string("3.20", Currency.GBP))
salary = inflow(Money.from_string("2500", Currency.GBP))

print(coffee.to_string(), direction_of(coffee).value)  # -3.20 out
print(salary.to_string(), direction_of(salary).value)  # 2500.00 in
```

`direction_of` returns a `Direction`: `IN`, `OUT`, or `NONE` for zero.

`outflow` and `inflow` take an amount without a sign. Some statements, such as many card
statements, show spending as positive; `inverted=True` turns it round:

```python
charge = Money.from_string("45.00", Currency.GBP)
print(to_account_sign(charge, inverted=True).to_string())  # -45.00
```

## Errors

A bad amount or currency raises `MoneyError`, which is a `ValueError`.

```python
from penzo.money import MoneyError

for amount, currency in [("1,000", Currency.GBP), ("1.5", Currency.JPY), ("1", "XYZ")]:
    try:
        Money.from_string(amount, currency)
    except MoneyError as error:
        print(error)

try:
    Money(100, Currency.GBP) + Money(100, Currency.EUR)
except MoneyError as error:
    print(error)  # currencies must match
```
