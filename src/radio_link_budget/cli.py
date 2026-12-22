"""Command-line interface: python -m radio_link_budget.cli --help"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .batch import calculate_batch
from .core import (
    first_fresnel_radius_m,
    free_space_path_loss_db,
    link_margin_db,
    received_power_dbm,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Simple radio link-budget calculator")
    parser.add_argument(
        "--csv",
        metavar="FILE",
        help="calculate a CSV batch (one link per row; see examples/links.csv) "
        "and print the results as CSV",
    )
    parser.add_argument("--distance-km", type=float)
    parser.add_argument("--frequency-mhz", type=float)
    parser.add_argument("--tx-power-dbm", type=float)
    parser.add_argument("--tx-gain-dbi", type=float, default=0.0)
    parser.add_argument("--rx-gain-dbi", type=float, default=0.0)
    parser.add_argument("--tx-cable-loss-db", type=float, default=0.0)
    parser.add_argument("--rx-cable-loss-db", type=float, default=0.0)
    parser.add_argument("--misc-loss-db", type=float, default=0.0)
    parser.add_argument("--sensitivity-dbm", type=float)
    args = parser.parse_args()

    if args.csv:
        try:
            sys.stdout.write(calculate_batch(Path(args.csv).read_text(encoding="utf-8")))
        except (OSError, ValueError) as error:
            parser.exit(2, f"error: {error}\n")
        return
    missing = [
        flag
        for flag, value in (
            ("--distance-km", args.distance_km),
            ("--frequency-mhz", args.frequency_mhz),
            ("--tx-power-dbm", args.tx_power_dbm),
        )
        if value is None
    ]
    if missing:
        parser.error(f"the following arguments are required: {', '.join(missing)}")

    fspl = free_space_path_loss_db(args.distance_km, args.frequency_mhz)
    rx = received_power_dbm(
        args.tx_power_dbm,
        args.tx_gain_dbi,
        args.rx_gain_dbi,
        fspl,
        args.tx_cable_loss_db,
        args.rx_cable_loss_db,
        args.misc_loss_db,
    )
    print(f"Free-space path loss: {fspl:.2f} dB")
    print(f"Received power:       {rx:.2f} dBm")
    print(
        "First Fresnel radius (midpoint): "
        f"{first_fresnel_radius_m(args.distance_km, args.frequency_mhz):.2f} m"
    )
    if args.sensitivity_dbm is not None:
        print(f"Link margin:          {link_margin_db(rx, args.sensitivity_dbm):.2f} dB")


if __name__ == "__main__":
    main()
