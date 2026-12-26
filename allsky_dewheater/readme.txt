Dew Heater Control Module

Status: Stable
Level: Experienced
Runs In: Periodic, Day, Night

Controls a dew heater through a Raspberry Pi GPIO pin. Automatic modes use
published temperature and humidity variables to calculate the dew margin.
Configure an Environment module sensor or another source of those variables.
Direct sensor backends from older versions are no longer supported.

The default variables are AS_TEMP and AS_HUMIDITY. The selected temperature
variable must have a known unit. Auto uses Allsky's temperature setting, and
can also use AS_OWUNITS when available for OpenWeather variables. Select the
unit explicitly when the source uses its own unit setting.

Control modes: automatic on/off, automatic PWM, manual off, manual on, and
manual PWM. Additional settings include dew margin thresholds, daytime disable,
inverted GPIO, an optional extra pin, sensor fault behavior, and on/off timers.
The maximum on time is checked on each module invocation, including when the
sensor read interval has not elapsed.
