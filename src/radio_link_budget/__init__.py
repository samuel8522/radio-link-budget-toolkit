"""Radio link-budget calculations for planning and education."""

from .core import (
    earth_bulge_m,
    eirp_dbm,
    fresnel_clearance_m,
    first_fresnel_radius_m,
    free_space_path_loss_db,
    link_margin_db,
    radio_horizon_km,
    received_power_dbm,
    thermal_noise_dbm,
)

__all__ = [
    "earth_bulge_m",
    "eirp_dbm",
    "fresnel_clearance_m",
    "first_fresnel_radius_m",
    "free_space_path_loss_db",
    "link_margin_db",
    "radio_horizon_km",
    "received_power_dbm",
    "thermal_noise_dbm",
]
__version__ = "0.1.0"
