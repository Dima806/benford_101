# Benford's Law 101: Why 1 Leads in Real Data

> The leading digit of real data is not uniform. I used it to catch numbers I faked, and watched it false-alarm on honest data it never fit.

I generated twenty thousand figures that span several orders of magnitude, from small sums up to values a million times larger, and looked at nothing but the first digit of each one. The digit 1 led 29 percent of the time. The digit 9 came in at 4.5 percent. If you had asked me to bet beforehand I would have said the digits split evenly, about 11 percent each, and I would have been wrong at both ends: the digit 1 turns up more than six times as often as the digit 9.

This is Benford's law, also called the first-digit law. For quantities that span several orders of magnitude, each order being a factor of ten, the leading digit is not uniform. One leads about 30 percent of the time, two about 18, and the frequency falls to under 5 percent for nine. Auditors and tax authorities treat a clear departure from it as a reason to look harder at where the numbers came from.

The test fails from both directions. Most people have never heard of it, so a column of fabricated figures that reads as plausible is never checked. The smaller group who know it tend to run it on data that never had a chance of following the law, such as assigned ids or ratings from one to five, and raise a false alarm on honest numbers.

For numbers that span orders of magnitude the leading digit is lopsided and predictable, and people inventing numbers rarely reproduce that. **The digit test turns that into a cheap fabrication screen, a quick first-pass flag rather than a verdict. It also misfires on data that was never a candidate for the law.**

![01_uniform_vs_benford.png](outputs/figures/01_uniform_vs_benford.png)

The blue bars are the observed first digits of the twenty thousand values. They trace Benford's law in orange. The digit 1 towers over the flat grey line most people expect, and by digit 4 the bars have dropped below it.

To test what the law catches and what it falsely accuses, I built an arena where I set the truth myself. Three generators feed it. The first builds each genuine amount by multiplying many positive numbers together. A second invents or tampers with rows and labels every fake. The third produces honest data that does not qualify at all. Every run uses a fixed seed, so it reproduces exactly. I wrote the frequencies, distributions and diagnostics from scratch, which is what a 101 is for.

## Why the digits pile up on the low end

The pile-up has a mechanism, and it runs on logarithms. The base-ten logarithm of a value is the power you raise 10 to, so log 1000 is 3 and log 2500 about 3.4, and it turns multiplying into adding: the log of a product is the sum of the logs of its parts. Each amount built from many multiplied numbers therefore has a log that is a sum of many small pieces, and across amounts spanning several orders of magnitude those sums spread out evenly rather than bunching up. Keep just the part after the decimal point, the 0.4 in 3.4, because that is what fixes the leading digit.

![02_log_is_uniform.png](outputs/figures/02_log_is_uniform.png)

The fractional part of the logarithm is flat. Everything in the law follows from that flat distribution.

That fractional part also fixes the first digit. Any number starting with 1, be it 1 or 17 or 190, has a log whose decimal part lands between log 1 (which is 0) and log 2 (about 0.301). Numbers starting with 9 land in the thin strip from 0.954 up to 1. Because the decimal part is spread evenly, the chance of leading with a digit is just the width of its strip: 0.301 for the 1s, 0.046 for the 9s. The width of each digit band is its probability.

```python
import numpy as np

# Benford's expected first-digit frequencies, the whole law in one line
digits = np.arange(1, 10)
expected = np.log10(1 + 1 / digits)   # 1 -> 0.301, 2 -> 0.176, ... 9 -> 0.046
```

That one line reproduces the law exactly, because the width of the band from log d to log (d+1) works out to log(1 + 1/d). It also pins down the conditions the law needs: break the multiplicative, magnitude-spanning picture and the digits have no reason to follow it. The same logic extends to the first two digits together, a prefix from 10 to 99, which splits the data into ninety finer bins and makes a subtle fake easier to catch.

## A ledger I faked on purpose

Now the other side, where I set the answer in advance again. I keep a genuine ledger of three thousand amounts and plant two thousand fabricated rows beside it, the way someone padding a report does, typing numbers that feel random, whose leading digits come out far too evenly spread. Each row carries a label, so every flag can be checked against the truth.

![03_genuine_vs_fabricated_first_digit.png](outputs/figures/03_genuine_vs_fabricated_first_digit.png)

The genuine rows in blue follow the law. The fabricated rows in red are almost flat, exactly what a human picking plausible numbers produces.

Run the diagnostics on the combined ledger and both digit tests reject it. The mean absolute deviation on the first two digits, the average gap between each prefix's observed and expected frequency, comes to 0.0027, past the 0.0022 line the forensic accountant Mark Nigrini calls nonconforming. A chi-square test asks whether a gap this large could be chance, and here it says no. But chi-square gets stricter the more data you feed it: with thousands of rows even a tiny, harmless gap counts as significant, so on a sample this big the deviation band is the number to trust. No single invented amount looks wrong. They stand out only across the whole distribution.

![03_ledger_first_two.png](outputs/figures/03_ledger_first_two.png)

The same ledger on the first-two-digits test. The fabricated block lifts the tail and flattens the curve the law says should fall.

The order matters: check whether the data qualifies first, and only then read a departure.

```python
def screen(values, test="first_two"):
    if not is_applicable(values):            # spans magnitudes, not assigned, not bounded
        return "withheld: data does not qualify for a Benford test"
    result = evaluate(values, test)          # chi-square and Nigrini MAD, from scratch
    return "investigate" if result.flagged else "conforms"
```

## The round-number tell

Not all fabrication spreads the first digit. Some keeps Benford-like first digits and rounds everything to a clean number, and the first-digit test waves it through.

**Round-number padding passes the first-digit test, but the second digit gives it away.**

![03_round_number_second_digit.png](outputs/figures/03_round_number_second_digit.png)

A ledger padded with round numbers reads as conforming on the first digit, but its second digit is 0 about 35 percent of the time against an expected 12.

This is why the first-two-digits and second-digit tests are worth preferring. Scale each test so that 1.0 is exactly its flag line: anything below passes, anything above fails. The round-number ledger scores 0.18 on the first digit and clears it, but 2.3 on the first two digits and 3.8 on the second.

![06_sensitivity.png](outputs/figures/06_sensitivity.png)

The same three tests, drawn as multiples of their flag lines.

## When the test accuses the innocent

The opposite failure gets less attention. Run the same test on honest data that never fit Benford and it fails badly. I generated four such columns, all genuine: zip codes, ratings from one to five, adult ages, and a quantity that sits in a narrow band.

![04_non_applicable_panel.png](outputs/figures/04_non_applicable_panel.png)

Every panel departs from the law, and not one of them is dishonest. Zip codes are assigned, labels handed out like ids, not measurements of anything. Ratings and ages are bounded, capped to a small range. The narrow quantity never spans enough range.

**On data like this a departure from Benford says nothing about honesty, because the conditions the test needs are absent.**

The precondition that breaks is the one the law depends on most: spanning several orders of magnitude. Measure it per column and only the genuine ledger clears the line.

![04_orders_of_magnitude.png](outputs/figures/04_orders_of_magnitude.png)

The genuine ledger spans about nine orders of magnitude. Zip codes span one, ratings and ages span seven tenths, the narrow quantity less than half. The law needs at least three, and only the genuine data clears it.

## The arena

Put both sides on one scale. Catch-rate is how often the screen flags a ledger that hides fabrication. False-alarm-rate is how often it flags honest data that never qualified, measured once without the precondition check and once with it.

![arena_rates.png](outputs/figures/arena_rates.png)

The first-two-digits screen catches 88 percent of the planted fabrication. Without the precondition check it false-alarms on every non-applicable honest column. With the check first, that falls to zero, and the genuine ledger never produced a false flag.

**With the applicability check in front, the spurious flags disappear.**

## What I actually do with it

- For data that spans orders of magnitude the leading digit follows Benford, one about 30 percent and nine under 5. Fabricated numbers come out too uniform, so a digit histogram, a simple bar chart of how often each digit leads, is a cheap first screen.
- Check applicability before you read anything. Does the data span several orders of magnitude, and is it neither assigned nor bounded? If not, do not run the test.
- Prefer the first-two-digits test and the mean-absolute-deviation bands over a bare first-digit count. They catch more kinds of fabrication, including the round-number padding the first digit waves through.

Inside those conditions the test is only a screen. A flag means look closer at the data. By itself it is not evidence of fraud, since a missed precondition or a genuinely clustered process can trip it too. These numbers come from one seeded run where I planted every label. On your own figures the exact percentages will move, but the pattern holds: the test catches invented numbers that span magnitudes. Take the preconditions away and it will flag honest data just as readily.

Code, the six notebooks, the from-scratch tests and a small Streamlit app:

https://github.com/Dima806/benford_101

Related work in the same series. The wider detection arena this screen sits inside:

https://github.com/Dima806/anomaly_detection_arena

Why a screen is not a proof:

https://github.com/Dima806/metrics_101

Turning a flag into a decision:

https://github.com/Dima806/threshold_lab

Suggested Medium tags, in order: Benford's Law, Fraud Detection, Data Science, Forensic Analytics, Python

## References

1. Benford, F. (1938). The Law of Anomalous Numbers. Proceedings of the American Philosophical Society.
2. Nigrini, M. J. (2012). Benford's Law: Applications for Forensic Accounting, Auditing, and Fraud Detection. Wiley.
