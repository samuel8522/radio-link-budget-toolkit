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


EARTH_RADIUS_KM = 6371.0
STANDARD_K_FACTOR = 4.0 / 3.0


def earth_bulge_m(
    distance_km: float,
    obstruction_distance_from_tx_km: float | None = None,
    k_factor: float = STANDARD_K_FACTOR,
    earth_radius_km: float = EARTH_RADIUS_KM,
) -> float:
    """Return earth bulge in metres at a point on the path.

    bulge = d1 * d2 / (2 * k * R), with d1/d2 the distances from the
    point to each end. k = 4/3 is the standard effective-earth-radius
    factor for average atmospheric refraction.
    """
    _positive("distance_km", distance_km)
    _positive("k_factor", k_factor)
    _positive("earth_radius_km", earth_radius_km)
    d1_km = distance_km / 2 if obstruction_distance_from_tx_km is None else obstruction_distance_from_tx_km
    if not 0 < d1_km < distance_km:
        raise ValueError("obstruction_distance_from_tx_km must be inside the path")
    d2_km = distance_km - d1_km
    return (d1_km * d2_km) / (2 * k_factor * earth_radius_km) * 1000


def radio_horizon_km(
    tx_height_m: float,
    rx_height_m: float,
    k_factor: float = STANDARD_K_FACTOR,
    earth_radius_km: float = EARTH_RADIUS_KM,
) -> float:
    """Return the combined radio horizon in km for two antenna heights.

    horizon = sqrt(2 * k * R * h_tx) + sqrt(2 * k * R * h_rx).
    With k = 4/3 this is the familiar 4.12 * (sqrt(h_tx) + sqrt(h_rx))
    for heights in metres. Heights are above the local terrain/datum
    the path crosses; this is a smooth-earth estimate only.
    """
    if tx_height_m < 0 or rx_height_m < 0:
        raise ValueError("antenna heights must not be negative")
    _positive("k_factor", k_factor)
    _positive("earth_radius_km", earth_radius_km)
    return (
        math.sqrt(2 * k_factor * earth_radius_km * tx_height_m / 1000)
        + math.sqrt(2 * k_factor * earth_radius_km * rx_height_m / 1000)
    )


def fresnel_clearance_m(
    distance_km: float,
    frequency_mhz: float,
    tx_height_m: float,
    rx_height_m: float,
    obstruction_height_m: float,
    obstruction_distance_from_tx_km: float | None = None,
    clearance_fraction: float = 0.6,
    k_factor: float = STANDARD_K_FACTOR,
) -> float:
    """Return clearance in metres above an obstruction.

    Positive means the straight line between the antennas clears the
    obstruction (including earth bulge) by at least
    ``clearance_fraction`` of the first Fresnel radius at that point —
    0.6 is the common planning rule. Heights must share one datum
    (for example metres above sea level, or above flat local ground).
    """
    if not 0 <= clearance_fraction <= 1:
        raise ValueError("clearance_fraction must be between 0 and 1")
    _positive("distance_km", distance_km)
    d1_km = distance_km / 2 if obstruction_distance_from_tx_km is None else obstruction_distance_from_tx_km
    if not 0 < d1_km < distance_km:
        raise ValueError("obstruction_distance_from_tx_km must be inside the path")
    line_height_m = tx_height_m + (rx_height_m - tx_height_m) * (d1_km / distance_km)
    bulge_m = earth_bulge_m(distance_km, d1_km, k_factor=k_factor)
    radius_m = first_fresnel_radius_m(distance_km, frequency_mhz, d1_km)
    return line_height_m - bulge_m - obstruction_height_m - clearance_fraction * radius_m
