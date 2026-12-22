import math

import pytest

from radio_link_budget import (
    eirp_dbm,
    first_fresnel_radius_m,
    free_space_path_loss_db,
    link_margin_db,
    received_power_dbm,
    thermal_noise_dbm,
)


def test_fspl_known_value():
    # 1 km at 2400 MHz is about 100.04 dB.
    assert free_space_path_loss_db(1, 2400) == pytest.approx(100.04, abs=0.01)


def test_eirp_and_received_power():
    assert eirp_dbm(20, 6, 2) == 24
    assert received_power_dbm(20, 6, 6, 100, 2, 2, 3) == -75


def test_link_margin():
    assert link_margin_db(-75, -90) == 15


def test_thermal_noise_1mhz():
    # kTB at 290 K in 1 MHz is about -114 dBm before noise figure.
    assert thermal_noise_dbm(1_000_000) == pytest.approx(-113.98, abs=0.05)
    assert thermal_noise_dbm(1_000_000, noise_figure_db=5) == pytest.approx(-108.98, abs=0.05)


def test_fresnel_midpoint():
    # 10 km at 5800 MHz: midpoint first-Fresnel radius is about 11.4 m.
    assert first_fresnel_radius_m(10, 5800) == pytest.approx(11.37, abs=0.05)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        free_space_path_loss_db(0, 900)
    with pytest.raises(ValueError):
        first_fresnel_radius_m(10, 900, obstruction_distance_from_tx_km=10)
    assert math.isfinite(free_space_path_loss_db(0.1, 450))
