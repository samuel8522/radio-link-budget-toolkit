import pytest

from radio_link_budget.core import (
    earth_bulge_m,
    fresnel_clearance_m,
    radio_horizon_km,
)


def test_earth_bulge_midpoint_10km():
    # 5 * 5 / (2 * 4/3 * 6371) km = 1.47 m
    assert earth_bulge_m(10) == pytest.approx(1.47, abs=0.01)


def test_earth_bulge_grows_with_distance():
    assert earth_bulge_m(20) > earth_bulge_m(10)


def test_radio_horizon_two_10m_masts():
    # 4.12 * (sqrt(10) + sqrt(10)) = 26.06 km
    assert radio_horizon_km(10, 10) == pytest.approx(26.06, abs=0.05)


def test_fresnel_clearance_positive_when_clear():
    # 30 m masts, 10 m obstruction at midpoint of 10 km / 5800 MHz:
    # line 30 - bulge 1.47 - obstruction 10 - 0.6 * 11.37 = 11.71 m
    clearance = fresnel_clearance_m(10, 5800, 30, 30, 10)
    assert clearance == pytest.approx(11.71, abs=0.05)


def test_fresnel_clearance_negative_when_blocked():
    assert fresnel_clearance_m(10, 5800, 12, 12, 10) < 0


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        earth_bulge_m(10, obstruction_distance_from_tx_km=10)
    with pytest.raises(ValueError):
        radio_horizon_km(-1, 10)
    with pytest.raises(ValueError):
        fresnel_clearance_m(10, 5800, 30, 30, 10, clearance_fraction=1.5)
