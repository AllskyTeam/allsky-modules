# Extra/User Modules

Allsky comes with several modules that help with basic image processing and overlays.
This repository includes many additional (or "extra") modules, submitted by users and/or the Allsky Team.
These modules require installation whereas the core Allsky modules do not.

## Installation

To install an extra module, go to the WebUI's `Module Manager` page and click on the **Module Package Manager** icon.

<br>

## Modules Available

<br>
<!-- EVERYTHING BELOW THIS LINE SHOULD BE REPLACED BY THE OUTPUT OF THE tools/make-toc.sh COMMAND. -->

Name<br>(Directory) | Description | Documentation |
---- | ----------- | ------------- |
| **Add Image Border**<br>(_allsky_border_) | Add a border to an image. | [README](allsky_border/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/border.html) |
| **ADS-B Aircraft Tracking Data**<br>(_allsky_adsb_) | Provide aircraft data for display on images | [README](allsky_adsb/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/adsb.html) |
| **Allsky Example 1 API Module**<br>(_allsky_example1_) | A simple example module for Allsky to access an API. | [Documentation](https://allskyteam.github.io/allsky/developer_guide/building_module/3rd_party_api.html) |
| **Allsky Example 2 i2c Module**<br>(_allsky_example2_) | A simple example module to read an sht40 sensor. | [Documentation](https://allskyteam.github.io/allsky/developer_guide/building_module/accessing_sensor.html) |
| **Allsky Example 3 Database Module**<br>(_allsky_example3_) | A simple example module for Allsky to save data to the database. | [Documentation](https://allskyteam.github.io/allsky/developer_guide/building_module/database.html) |
| **Allsky Example Module**<br>(_allsky_example_) | A simple example module for Allsky. | [Documentation](https://allskyteam.github.io/allsky/developer_guide/building_module/simple_module.html) |
| **Allsky Kamera**<br>(_allsky_allskykamera_) | Send mapped Allsky variable data to the Allsky Kamera API |  |
| **Alpaca Telescope**<br>(_allsky_alpacatelescope_) | Visualizes telescope position via ASCOM Alpaca Alt/Az data. | [README](allsky_alpacatelescope/README.md) |
| **Boilerplate Module**<br>(_allsky_boilerplate_)<br><br>:warning: **Deprecated**, replaced by allsky_power | Example module for Allsky module developers |  |
| **Cloud Forecast**<br>(_allsky_cloudforecast_) | Cloud cover from the image day and night (red/blue ratio by day, missing stars at night), with a short-term nowcast and charts | [README](allsky_cloudforecast/README.md) |
| **Create Keolapse**<br>(_allsky_keotimelapse_) | Creates Timelapse video with additional keolapse overlays. | [README](allsky_keotimelapse/README.md) |
| **Create Round Image**<br>(_allsky_esp32round_) | Creates an image for use on a round OLED display. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/esp32round.html) |
| **Detect Aurora**<br>(_allsky_aurora_) | Flag possible aurora. | [README](allsky_aurora/README.md) |
| **Detect Lightning**<br>(_allsky_lightning_) | Detects lightning using an as3935 sensor | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/lightning.html) |
| **Detect Rain**<br>(_allsky_rain_) | Detect rain via an external digital sensor. | [README](allsky_rain/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/rain.html) |
| **Detect Rain - YOLO**<br>(_allsky_raindetector_) | Detect raindrops using NCNN-converted YOLO model and updates overlay. | [README](allsky_raindetector/README.md) |
| **Determine Cloud Cover**<br>(_allsky_cloud_)<br><br>:warning: **Deprecated** | Determine the cloud cover using an MLX90614 |  |
| **Dew Heater**<br>(_allsky_dewheater_) | Control a dew heater via a temperature and humidity sensor | [README](allsky_dewheater/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/dew_heater.html) |
| **Email Images**<br>(_allsky_emailsend_) | Email nightly startrails/keogram/timelapse via SMTP or Gmail | [README](allsky_emailsend/README.md) |
| **Environment Monitor**<br>(_allsky_temp_) | Obtain environment data (temperature/humidity) from external sensors | [README](allsky_temp/readme.txt)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/environment.html) |
| **Generate Keogram**<br>(_allsky_keogram_) | Creates a keogram.  Intended to replace the original creation mechanism. |  |
| **Generate Keolapse (old)**<br>(_allsky_keolapse_)<br><br>:warning: **Deprecated**, replaced by allsky_keotimelapse | Creates a timelapse video with the keogram wrapped as a ring around the sky image | [README](allsky_keolapse/README.md) |
| **Generate Thermal Image**<br>(_allsky_mlx90640_) | Generate a thermal image from the MLX90640 IR Sensor. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/mlx90640.html) |
| **Get GPS Data**<br>(_allsky_pigps_) | Set date/time and position from an attached GPS | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/gps.html) |
| **Get MQTT Messages**<br>(_allsky_mqttsubscribe_) | Obtain data from an MQTT topic for use in overlays. | [README](allsky_mqttsubscribe/README.md) |
| **Get Solar System Data**<br>(_allsky_solarsystem_) | Obtain data for Solar System objects | [README](allsky_solarsystem/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/solar_system.html) |
| **Image Tuning**<br>(_allsky_imagetuning_) | Advanced control: Saturation, Contrast, Gamma, Sharpening, and Denoise | [README](allsky_imagetuning/README.md) |
| **Import JSON Data**<br>(_allsky_jsonimport_) | Read data from a JSON web source for use in overlays | [README](allsky_jsonimport/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/json_import.html) |
| **Lens Check**<br>(_allsky_lenscheck_) | Measures how sharp the stars are and warns of dew, frost or a lens out of focus | [README](allsky_lenscheck/README.md) |
| **Light Graph**<br>(_allsky_lightgraph_) | Draw a 24-hour light graph on the overlay | [README](allsky_lightgraph/README.md) |
| **Light Meter**<br>(_allsky_light_) | Estimate sky brightness from a light sensor (tls2591/tsl2561/ltr390) | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/light.html) |
| **Local Cloud Detection**<br>(_allsky_localai_) | Detect clouds using local AI modules |  |
| **LTR390 (UV Level)**<br>(_allsky_ltr390_)<br><br>:warning: **Deprecated**, replaced by allsky_light | Estimate UV Levels from an LTR390 sensor |  |
| **Meteor Detection (temporal)**<br>(_allsky_meteordetect_) | Detects meteors via frame differencing and separates them from satellites/aircraft | [README](allsky_meteordetect/README.md) |
| **Monitor Air Quality**<br>(_allsky_pmsx003_) | Monitor air quality using a pms5003, pms7003, or pmsa003 sensor. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/air_quality.html) |
| **Monitor Pi Current and Voltage**<br>(_allsky_ina3221_)<br><br>:warning: **Deprecated**, replaced by allsky_power | Monitor Pi current and voltage using an ina3221 | [README](allsky_ina3221/README.md) |
| **Monitor Pi Power**<br>(_allsky_power_) | Monitor Pi current and voltage using an ina219/ina260/ina3221 sensor. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/power.html) |
| **Moon Dial**<br>(_allsky_moondial_) | Generates a 24-hour 'moondial' image for overlays that shows the moon's phase and when it is visible in the sky relative to time of day. | [README](allsky_moondial/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/moondial.html) |
| **Night Recap**<br>(_allsky_nightrecap_) | Every morning one picture and one short video of the night: clear hours, meteors, satellites, aurora | [README](allsky_nightrecap/README.md) |
| **Open Weather Map**<br>(_allsky_openweathermap_) | Obtain weather data from the Open Weather Map service | [README](allsky_openweathermap/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/owm.html) |
| **Output Disk Drive Temperature**<br>(_allsky_hddtemp_) | Output Disk Drive Temperature for use in overlays. | [README](allsky_hddtemp/readme.txt)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/hddtemp.html) |
| **Pi Fan Control**<br>(_allsky_fans_) | Control a Pi fan based on CPU or external sensor temperature | [README](allsky_fans/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/fans.html) |
| **Post to Discord**<br>(_allsky_discordsend_) | Post an image to a Discord server. | [README](allsky_discordsend/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/discord.html) |
| **Publish Allsky Data**<br>(_allsky_publishdata_) | Publish Allsky data to Redis, MQTT, REST, or influxDB | [README](allsky_publishdata/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/publish_data.html) |
| **Run a Script**<br>(_allsky_script_) | Run a custom script | [README](allsky_script/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/run_script.html) |
| **Save Data to influxdb**<br>(_allsky_influxdb_)<br><br>:warning: **Deprecated**, replaced by allsky_publishdata | Save data from Allsky to influxdb. | [README](allsky_influxdb/README.md) |
| **Set a GPIO Pin**<br>(_allsky_gpio_) | Set a GPIO Pin during day/night and night/day transition | [README](allsky_gpio/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/gpio.html) |
| **SharedSky**<br>(_allsky_sharedsky_) | Send images and meteors to SharedSky, measured with other cameras | [README](allsky_sharedsky/README.md) |
| **Sky Map**<br>(_allsky_skymap_) | Limiting magnitude and sky brightness direction by direction: light domes, dark directions and transparency | [README](allsky_skymap/README.md) |
| **Sky Quality**<br>(_allsky_sqm_) | Estimate sky quality from captured images | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/sky_quality.html) |
| **Sky Quality Meter**<br>(_allsky_skyquality_) | Sky brightness in mag/arcsec2 day and night, with SQM, limiting magnitude, stars and cloud cover at night, and charts | [README](allsky_skyquality/README.md) |
| **Sky Traffic**<br>(_allsky_skytraffic_) | Names the satellites and aircraft crossing the image and lists the next bright passes | [README](allsky_skytraffic/README.md) |
| **Space Weather**<br>(_allsky_spaceweather_) | Retrieve space weather data from NOAA SWPC | [README](allsky_spaceweather/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/space_weather.html) |
| **Startrails Cleanup**<br>(_allsky_startrails_mask_) | Cleanup Startrails images by applying a mask. | [README](allsky_startrails_mask/README.md) |
| **Target Watch**<br>(_allsky_targetwatch_) | Tells whether the sky around your targets (planets, Messier objects, your own) is clear, and whether clouds or a gap are coming | [README](allsky_targetwatch/README.md) |
| **Telescope Postion Marker**<br>(_allsky_telescopemarker_) | Display the current telescope postion from an ASCOM Remote Server | [README](allsky_telescopemarker/README.md) |
| **tphbme680 (Temperature, Humidity, Pressure)**<br>(_allsky_tphbme680_)<br><br>:warning: **Deprecated**, replaced by allsky_temp | Provides T,H,P levels |  |
| **WeatherUnderground**<br>(_allsky_weatherunderground_) | Obtain weather data from WeatherUnderground | [README](allsky_weatherunderground/README.md) |
| **WebUI Message Notification**<br>(_allsky_uimsgnotify_) | Sends notifications when new WebUI messages are posted.  (Push messages, emails, via variables for Allsky Publish Data module or Overlays.) | [README](allsky_uimsgnotify/README.md) |
