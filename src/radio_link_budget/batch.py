"""CSV batch link budgets.

Input columns (one link per row):
    name,distance_km,frequency_mhz,tx_power_dbm,tx_gain_dbi,rx_gain_dbi,
    tx_cable_loss_db,rx_cable_loss_db,misc_loss_db,sensitivity_dbm

Only name, distance_km, frequency_mhz and tx_power_dbm are required.
Blank optional cells count as 0, except sensitivity_dbm: leave it blank
when no margin is wanted. The output repeats the input columns and adds
fspl_db, received_power_dbm, fresnel_midpoint_m and, when a sensitivity
was given, link_margin_db.
"""

from __future__ import annotations

import csv
import io

from .core import (
    first_fresnel_radius_m,
    free_space_path_loss_db,
    link_margin_db,
    received_power_dbm,
)

REQUIRED_COLUMNS = ("name", "distance_km", "frequency_mhz", "tx_power_dbm")
OPTIONAL_COLUMNS = (
    "tx_gain_dbi",
    "rx_gain_dbi",
    "tx_cable_loss_db",
    "rx_cable_loss_db",
    "misc_loss_db",
    "sensitivity_dbm",
)
OUTPUT_COLUMNS = (
    *REQUIRED_COLUMNS,
    *OPTIONAL_COLUMNS,
    "fspl_db",
    "received_power_dbm",
    "fresnel_midpoint_m",
    "link_margin_db",
)


def _number(row: dict, column: str, row_number: int, default=None):
    raw = (row.get(column) or "").strip()
    if raw == "":
        if default is not None:
            return default
        raise ValueError(f"row {row_number}: {column} is required")
    try:
        return float(raw)
    except ValueError:
        raise ValueError(f"row {row_number}: {column}={raw!r} is not a number") from None


def calculate_batch(csv_text: str) -> str:
    """Return a CSV string with link-budget results added to each row."""
    reader = csv.DictReader(io.StringIO(csv_text))
    if reader.fieldnames is None:
        raise ValueError("input CSV has no header row")
    missing = [c for c in REQUIRED_COLUMNS if c not in reader.fieldnames]
    if missing:
        raise ValueError(f"input CSV is missing columns: {', '.join(missing)}")

    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
    writer.writeheader()

    for row_number, row in enumerate(reader, start=2):
        if not any((value or "").strip() for value in row.values()):
            continue
        distance_km = _number(row, "distance_km", row_number)
        frequency_mhz = _number(row, "frequency_mhz", row_number)
        fspl = free_space_path_loss_db(distance_km, frequency_mhz)
        rx = received_power_dbm(
            tx_power_dbm=_number(row, "tx_power_dbm", row_number),
            tx_antenna_gain_dbi=_number(row, "tx_gain_dbi", row_number, 0.0),
            rx_antenna_gain_dbi=_number(row, "rx_gain_dbi", row_number, 0.0),
            path_loss_db=fspl,
            tx_cable_loss_db=_number(row, "tx_cable_loss_db", row_number, 0.0),
            rx_cable_loss_db=_number(row, "rx_cable_loss_db", row_number, 0.0),
            misc_loss_db=_number(row, "misc_loss_db", row_number, 0.0),
        )
        sensitivity_raw = (row.get("sensitivity_dbm") or "").strip()
        margin = ""
        if sensitivity_raw:
            margin = f"{link_margin_db(rx, _number(row, 'sensitivity_dbm', row_number)):.2f}"
        writer.writerow(
            {
                **{c: (row.get(c) or "").strip() for c in REQUIRED_COLUMNS + OPTIONAL_COLUMNS},
                "fspl_db": f"{fspl:.2f}",
                "received_power_dbm": f"{rx:.2f}",
                "fresnel_midpoint_m": f"{first_fresnel_radius_m(distance_km, frequency_mhz):.2f}",
                "link_margin_db": margin,
            }
        )
    return out.getvalue()
