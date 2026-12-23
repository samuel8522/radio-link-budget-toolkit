# Radio Link Budget Toolkit

A small, dependency-free Python toolkit for radio link-budget planning and
learning. It is built for students, hobbyists, and field engineers who want
transparent formulas instead of a black-box spreadsheet.

## What it calculates

- Free-space path loss (FSPL)
- EIRP
- Received power from a simple link budget
- Link margin above receiver sensitivity
- Thermal noise power for a receiver bandwidth
- First Fresnel-zone radius at the midpoint or at an obstruction
- CSV batch budgets: many links at once, results added as new columns
- Earth bulge, radio horizon, and Fresnel clearance over an obstruction
  (effective-earth-radius k = 4/3 by default)

## Quick start

No installation is needed to try the command-line calculator:

```bash
PYTHONPATH=src python -m radio_link_budget.cli \
  --distance-km 10 \
  --frequency-mhz 5800 \
  --tx-power-dbm 20 \
  --tx-gain-dbi 16 \
  --rx-gain-dbi 16 \
  --tx-cable-loss-db 1 \
  --rx-cable-loss-db 1 \
  --misc-loss-db 3 \
  --sensitivity-dbm -85
```

Example output:

```text
Free-space path loss: 127.71 dB
Received power:       -80.71 dBm
First Fresnel radius (midpoint): 11.37 m
Link margin:          4.29 dB
```

## CSV batch budgets

One link per row; only `name`, `distance_km`, `frequency_mhz` and
`tx_power_dbm` are required, blank optional cells count as 0:

```bash
PYTHONPATH=src python -m radio_link_budget.cli --csv examples/links.csv
```

The output repeats your columns and adds `fspl_db`,
`received_power_dbm`, `fresnel_midpoint_m` and `link_margin_db`
(when a `sensitivity_dbm` is given), ready to open in a spreadsheet.

## Use as a library

```python
from radio_link_budget import free_space_path_loss_db, received_power_dbm

fspl = free_space_path_loss_db(distance_km=10, frequency_mhz=5800)
rx = received_power_dbm(
    tx_power_dbm=20,
    tx_antenna_gain_dbi=16,
    rx_antenna_gain_dbi=16,
    path_loss_db=fspl,
    tx_cable_loss_db=1,
    rx_cable_loss_db=1,
    misc_loss_db=3,
)
print(round(fspl, 2), round(rx, 2))
```

## Formulas

- FSPL(dB) = 32.44 + 20log10(distance in km) + 20log10(frequency in MHz)
- EIRP = transmitter power + transmit antenna gain − transmit cable loss
- Received power = transmitter power + both antenna gains − path loss
  − cable losses − miscellaneous losses
- Thermal noise = 10log10(k × T × B / 1 mW) + noise figure
- First Fresnel radius uses the standard wavelength/path-geometry formula
- Earth bulge = d1 x d2 / (2 x k x R); radio horizon =
  sqrt(2kR h_tx) + sqrt(2kR h_rx); clearance checks the antenna-to-antenna
  line against bulge + obstruction + 60% of the first Fresnel radius

## Important limits

Free-space loss is only one part of a real link. Terrain, buildings,
vegetation, rain, interference, antenna patterns, alignment, regulatory
power limits, and equipment behaviour can dominate the result. Use this
toolkit for first-pass planning and education, then verify with a site
survey, suitable propagation modelling, and vendor/regulatory data.

## Development

```bash
python -m pip install pytest
PYTHONPATH=src python -m pytest
```

## Roadmap

- Rain-attenuation estimates with clearly cited models
- Worked examples for Wi-Fi, LoRa, LTE/5G, and railway radio bands
  using generic public parameters only

## Contributing

Issues and pull requests are welcome. Please include the formula source,
units, and a test for any new calculation.

## Licence

MIT — see [LICENSE](LICENSE).
