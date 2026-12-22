"""Core radio-engineering formulas.

All inputs use explicit units in their names. These are planning
calculations, not a substitute for site survey, propagation modelling,
regulatory checks, or vendor data.
"""

from __future__ import annotations

import math

SPEED_OF_LIGHT_M_S = 299_792_458.0
BOLTZMANN_J_K = 1.380_649e-23


def _positive(name: str, value: float) -> None:
    if value <= 0:
        raise ValueError(f"{name} must be greater than zero")


def free_space_path_loss_db(distance_km: float, frequency_mhz: float) -> float:
    """Return free-space path loss in dB.

    FSPL(dB) = 32.44 + 20log10(distance_km) + 20log10(frequency_MHz)
    """
    _positive("distance_km", distance_km)
    _positive("frequency_mhz", frequency_mhz)
    return 32.44 + 20 * math.log10(distance_km) + 20 * math.log10(frequency_mhz)


def eirp_dbm(
    tx_power_dbm: float,
    tx_antenna_gain_dbi: float,
    tx_cable_loss_db: float = 0.0,
) -> float:
    """Return effective isotropic radiated power in dBm."""
    return tx_power_dbm + tx_antenna_gain_dbi - tx_cable_loss_db


def received_power_dbm(
    tx_power_dbm: float,
    tx_antenna_gain_dbi: float,
    rx_antenna_gain_dbi: float,
    path_loss_db: float,
    tx_cable_loss_db: float = 0.0,
    rx_cable_loss_db: float = 0.0,
    misc_loss_db: float = 0.0,
) -> float:
    """Return received power in dBm from a simple link budget."""
    return (
        tx_power_dbm
        + tx_antenna_gain_dbi
        + rx_antenna_gain_dbi
        - path_loss_db
        - tx_cable_loss_db
        - rx_cable_loss_db
        - misc_loss_db
    )


def link_margin_db(received_power_dbm_value: float, receiver_sensitivity_dbm: float) -> float:
    """Return margin above receiver sensitivity in dB."""
    return received_power_dbm_value - receiver_sensitivity_dbm


def thermal_noise_dbm(
    bandwidth_hz: float,
    temperature_k: float = 290.0,
    noise_figure_db: float = 0.0,
) -> float:
    """Return thermal noise power in dBm for a receiver bandwidth."""
    _positive("bandwidth_hz", bandwidth_hz)
    _positive("temperature_k", temperature_k)
    watts = BOLTZMANN_J_K * temperature_k * bandwidth_hz
    return 10 * math.log10(watts / 1e-3) + noise_figure_db


def first_fresnel_radius_m(
    distance_km: float,
    frequency_mhz: float,
    obstruction_distance_from_tx_km: float | None = None,
) -> float:
    """Return first Fresnel-zone radius in metres at a point on the path.

    If no obstruction position is given, the midpoint radius is returned.
    """
    _positive("distance_km", distance_km)
    _positive("frequency_mhz", frequency_mhz)
    d1_km = distance_km / 2 if obstruction_distance_from_tx_km is None else obstruction_distance_from_tx_km
    if not 0 < d1_km < distance_km:
        raise ValueError("obstruction_distance_from_tx_km must be inside the path")
    d2_km = distance_km - d1_km
    wavelength_m = SPEED_OF_LIGHT_M_S / (frequency_mhz * 1e6)
    return math.sqrt(wavelength_m * (d1_km * 1000) * (d2_km * 1000) / (distance_km * 1000))
