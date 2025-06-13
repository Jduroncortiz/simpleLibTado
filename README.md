# simpleLibTado
Simple library to retrieve your devices info from Tado's cloud

# How to use it

-Requirements:
 Have a user account already at Tado.com

1.- Use first the first called "auth_manager.py" as is, this is actually the core of the library. Execute and it will print in console a link to the tado site to authorize the access using your account credentials.
Once done this, you should not need to worry anymore about the token expiration, consumtion or rotation.

2.- Copy your "CLIENT ID" retrieved to the field with this name in the file "tado_config.py"

3.- Execute the file "get_zones.py" to retrieve what are your zones available, and copy only one of them to the same file "tado_config.py" file fields "ZONE_ID".
(So far, only one zone at a time is supported).

4.- Use the scripts "get_ambient.py", "get_weather.py", "get_dashboard_data.py"... to get what you need.
The script "auth_manager.py" is used in all the other files, and has an option to print debug info. To activate it, run any script adding this in front of the command:

DEBUG_AUTH=1 python3 get_whateverYouRun.py

5.- That's all.
