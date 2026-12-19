#!usr/env/bin python3

import math

import pytest

from main import check, limit, rss, std_unc, u_pct

FLUKE_PCT, FLUKE_COUNTS = 0.5, 3


# -- Limit --
@pytest.mark.parametrize(
        "reading, resolution, expected",
        [
            (0.874, 0.001, 0.00737), # divider V_OUT
            (4.91, 0.01, 0.05455),   # 5 V rail
        # coarser range
            (3.365, 0.001, 0.019825), # 3.3 V rail
            (219.5, 0.1, 1.3975),     # R2, ohms
            (1007, 1, 8.035)          # R1, ohms
            ],
        ids=["divider_vout", "rail_5v", "rail_3.3v", "r2", "r1"]
        )

def test_limit_lab2_readings(reading, resolution, expected):
    assert limit(reading, FLUKE_PCT, FLUKE_COUNTS, resolution) == pytest.approx(expected)

def test_limit_negative_reading_same_as_positive():
    assert limit(-2.0, 0.5, 3, 0.001) == pytest.approx(limit(2.0, 0.5, 3, 0.001))

def test_limit_zero_reading_is_counts_only():
    assert limit(0.0, 0.5, 3, 0.001) == pytest.approx(0.003)

def test_limit_coarser_range_is_worse():
    assert limit(4.91, 0.5, 3, 0.01) > limit(4.910, 0.5, 3, 0.001)

@pytest.mark.parametrize(
        "pct, counts, resolution",
        [(-0.5, 3, 0.001), (0.5, -3, 0.001), (0.5, 3, 0), (0.5, 3, -0.001)],
        )

def test_limit_rejects_bad_spec(pct, counts, resolution):
    with pytest.raises(ValueError):
        limit(1.0, pct, counts, resolution)


# -- Standard Uncertainty --

def test_std_unc_rectangular():
    assert std_unc(1.0) == pytest.approx(1/math.sqrt(3))

def test_std_unc_divider_reading():
    assert std_unc(0.00737) == pytest.approx(0.004255, rel=1e-3)

def test_std_unc_zero():
    assert std_unc(0.0) == 0.0

def test_std_unc_rejects_negative_limit():
    with pytest.raises(ValueError):
        std_unc(-0.01)


# -- Root Sum Square --

@pytest.mark.parametrize(
        "terms, expected",
        [
            ((3, 4), 5),
            ((5, 12), 13),
            ((2,), 2),
            ((0,0,0), 0),
            ((1, 1, 1, 1), 2),
            ],
        )

def test_rss_cases(terms, expected):
    assert rss(*terms) == pytest.approx(expected)

def test_rss_sign_does_not_matter():
    assert rss(-3, 4) == pytest.approx(5)

def test_rss_lab2_divider_prediction():
    assert rss(1 * 0.64, 0.82 * 0.46, 0.82 * 0.37) == pytest.approx(0.80, abs=0.005)

def test_rss_never_exceeds_linear_sun():
    terms = (0.64, 0.38, 0.30)
    assert rss(*terms) <= sum(terms)


# -- Uncertainty Percentage --

@pytest.mark.parametrize(
        "reading, resolution, expected_pct",
        [
            (0.874, 0.001, 0.49),
            (4.91, 0.01, 0.64),
            (1007, 1, 0.46),
            (219.5, 0.1, 0.37),
            (3.365, 0.001, 0.34),
            ],
        )

def test_u_pct_lab2(reading, resolution, expected_pct):
    assert u_pct(reading, FLUKE_PCT, FLUKE_COUNTS, resolution) == pytest.approx(expected_pct, abs=0.005)

def test_u_pct_rejects_zero_reading():
    with pytest.raises(ValueError):
        u_pct(0.0, 0.5, 3, 0.001)


# -- Check --

def test_check_lab2_divider_agrees():
    diff, U, agree = check(0.874, 0.879, u_pred=0.80, u_meas=0.49)
    assert diff == pytest.approx(-0.57, abs=0.01)
    assert U == pytest.approx(1.88, abs=0.01)
    assert agree

def test_check_lab2_led_agrees():
    diff, U, agree = check(6.34, 6.39, u_pred=1.04, u_meas=0.56)
    assert diff == pytest.approx(-0.78, abs=0.01)
    assert U == pytest.approx(2.36, abs=0.01)
    assert agree

def test_check_lab2_before_rail_measured_disagrees():
    u_pred = rss(0.82 * 0.46, 0.82 * 0.37)
    diff, U, agree = check(0.874, 0.8948, u_pred=u_pred, u_meas=0.49)
    assert diff == pytest.approx(-2.32, abs=0.01)
    assert not agree

def test_check_exact_match():
    diff, U, agree = check(1.0, 1.0, u_pred=0.5, u_meas=0.5)
    assert diff == 0
    assert agree

def test_check_boundary_counts_as_agree():
    diff, U, agree = check(1.5, 1.0, u_pred=15, u_meas=20)
    assert U == pytest.approx(50)
    assert diff == pytest.approx(50)
    assert agree

def test_check_larger_k_widens_window():
    _, U2, agree2 = check(1.03, 1.00, u_pred=1.0, u_meas=1.0, k=2)
    _, U3, agree3 = check(1.03, 1.00, u_pred=1.0, u_meas=1.0, k=3)
    assert U3 > U2
    assert not agree2 and agree3

def test_check_sign_of_difference():
    diff_low, _, _ = check(0.9, 1.0, 1, 1)
    diff_high, _, _= check(1.1, 1.0, 1, 1)
    assert diff_low < 0< diff_high

def test_check_rejects_zero_prediction():
    with pytest.raises(ValueError):
        check(0.1, 0.0, u_pred=1, u_meas=1)
