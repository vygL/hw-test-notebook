#!usr/bin/env python3

import math

U_pct = 0

## Last three parameters found in meter specs
def limit(reading, pct, counts, resolution):
    if pct < 0 or counts < 0 or resolution <= 0:
        raise ValueError("Invalid Spec")
    l = pct/100 * abs(reading) + counts * resolution
    return l

## Uniform
def std_unc(limit):
    if limit < 0:
        raise ValueError("Limit should be positive")
    return limit/math.sqrt(3)


def rss(*terms):
    r = 0
    for i in terms:
        r += i ** 2
    return math.sqrt(r)

def u_pct(reading, pct, counts, resolution):
    if reading == 0:
        raise ValueError("Reading must be non-negatie to be expressed as a percentage")
    return std_unc(limit(reading, pct, counts, resolution)) / abs(reading) * 100

# predicted has to be non-negative for this function
def check(measured, predicted, u_pred, u_meas, k=2):
    if predicted == 0:
        raise ValueError("Predicted value must be non-negative")
    pct_diff  = (measured - predicted) / predicted * 100
    U_pct = k * rss(u_pred, u_meas)
    agree = False
    if abs(pct_diff) <= U_pct:
        agree = True
    return (pct_diff, U_pct, agree)

