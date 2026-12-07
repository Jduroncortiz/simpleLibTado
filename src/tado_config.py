# tado_config.py
#
# Configuration parameters for connection with Tado devices.
# Values can be supplied via environment variables (recommended) or edited here directly.

import os

# Tado public OAuth2 Device Flow client ID (override via TADO_CLIENT_ID if needed)
CLIENT_ID = os.environ.get("TADO_CLIENT_ID", "1bb50063-6b0c-4d11-bd99-387f4a91cc46")

# Home ID (retrieve with `python3 src/get_home_info.py`)
HOME_ID = os.environ.get("TADO_HOME_ID", "")

# Zone ID (retrieve with `python3 src/get_zones.py`)
ZONE_ID = os.environ.get("TADO_ZONE_ID", "")