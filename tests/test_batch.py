import csv
import io

import pytest

from radio_link_budget.batch import calculate_batch

HEADER = (
    "name,distance_km,frequency_mhz,tx_power_dbm,tx_gain_dbi,rx_gain_dbi,"
    "tx_cable_loss_db,rx_cable_loss_db,misc_loss_db,sensitivity_dbm\n"
)


def rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def test_batch_matches_readme_example():
    result = rows(calculate_batch(HEADER + "demo,10,5800,20,16,16,1,1,3,-85\n"))
    assert result[0]["fspl_db"] == "127.71"
    assert result[0]["received_power_dbm"] == "-80.71"
    assert result[0]["fresnel_midpoint_m"] == "11.37"
    assert result[0]["link_margin_db"] == "4.29"


def test_batch_optional_cells_default_to_zero():
    result = rows(calculate_batch(HEADER + "simple,1,2400,20,,,,,,\n"))
    assert result[0]["fspl_db"] == "100.04"
    assert result[0]["received_power_dbm"] == "-80.04"
    assert result[0]["link_margin_db"] == ""


def test_batch_rejects_missing_column_and_bad_number():
    with pytest.raises(ValueError, match="missing columns"):
        calculate_batch("name,distance_km\nx,1\n")
    with pytest.raises(ValueError, match="row 2"):
        calculate_batch(HEADER + "bad,far,2400,20,,,,,,\n")
