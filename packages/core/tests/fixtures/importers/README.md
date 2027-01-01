# Statement samples

Every file is invented: no real person, account or transaction is in any of them.

The PDF samples (`*_3.pdf`) are **best guesses** at each bank's column headings, built from public
descriptions, mostly third-party copies. None has been checked against a statement from the bank,
except Monzo's current and savings. `gb/hsbc/current_4.pdf` and `credit_4.pdf` copy the layout of
real HSBC statements, with invented contents, and `in/hdfc/credit_4.pdf` and
`savings_4.pdf` those of real HDFC statements, and `in/axis/savings_4.pdf` that of a real Axis one. Passing tests show that Penzo reads the sample, not that it reads the real PDF.

| Bank and account type | Basis for the headings |
| --- | --- |
| Monzo current and savings (Pot) | A real statement |
| Monzo credit card | Guesswork, using the account headings |
| HSBC current (`current_4.pdf`) and credit card (`credit_4.pdf`) | Real statements |
| HDFC credit card (`credit_4.pdf`) and savings (`savings_4.pdf`) | Real statements |
| Axis savings (`savings_4.pdf`) | A real statement |
| HSBC and Lloyds current and savings | Third-party samples |
| NatWest current and savings | Third-party description |
| HDFC, ICICI, SBI, Axis and Kotak current and savings (India) | Third-party samples |
| HDFC, ICICI, Axis and SBI credit cards (India) | Third-party samples, simplified |
| Kotak credit card (India) | Guesswork |
| Bank of America, Wells Fargo and Citi current and savings (US) | Third-party copies |
| Citi and Capital One credit cards (US) | Third-party copies |
| Chase current and savings (US) | Third-party copies |
| Bank of America, Chase and Wells Fargo credit cards (US) | Guesswork |
| Barclays, Chase (all types) and the other UK credit cards | Guesswork |
| Halifax, Bank of Scotland and MBNA | Guesswork, using the Lloyds headings |

In the folder above, `statement_large.pdf` holds the 4,000 rows of `statement_large.csv` in Monzo's
layout, and `statement_locked.pdf` holds the first 12, locked with the password `penzo-demo-password`.
