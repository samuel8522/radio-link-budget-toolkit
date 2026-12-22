"""Radio link-budget calculations for planning and education."""

from .core import (
    eirp_dbm,
    first_fresnel_radius_m,
    free_space_path_loss_db,
    link_margin_db,
    received_power_dbm,
    thermal_noise_dbm,
)

__all__ = [
    "eirp_dbm",
    "first_fresnel_radius_m",
    "free_space_path_loss_db",
    "link_margin_db",
    "received_power_dbm",
    "thermal_noise_dbm",
]
__version__ = "0.1.0"
