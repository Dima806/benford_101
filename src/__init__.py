"""benford_101: Benford's law as an arena on planted genuine / fabricated / non-applicable data.

For data spanning several orders of magnitude the leading digit follows Benford
(1 about 30%, 9 under 5%), not a uniform distribution. Fabricated numbers come out
too uniform, so the leading-digit test is a cheap fraud screen. Assigned, bounded or
few-magnitude data does not follow Benford, so testing it false-alarms on honest data.
A departure is a screen that says "investigate here", never proof of fraud.
"""

__version__ = "0.1.0"
