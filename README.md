# Extra/User Modules

## Installation

To install a module, please go to the WebUI's `Module Manager` page and click on the **Module Package Manager** icon.

<br>

## Module List

<br>

Name<br>(Directory) | Description | Documentation |
---- | ----------- | ------------- |
| **Add Image Border**<br>(allsky_border) | Add a border to an image. | [README](allsky_border/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/border.html) |
| **ADS-B Aircraft Tracking Data**<br>(allsky_adsb) | Provide aircraft data for display on images | [README](allsky_adsb/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/adsb.html) |
| **Allsky Example 1 API Module**<br>(allsky_example1) | A simple example module for Allsky to access an API. | [Documentation](https://allskyteam.github.io/allsky/developer_guide/building_module/3rd_party_api.html) |
| **Allsky Example 2 i2c Module**<br>(allsky_example2) | A simple example module to read an sht40 sensor. | [Documentation](https://allskyteam.github.io/allsky/developer_guide/building_module/accessing_sensor.html) |
| **Allsky Example 3 Database Module**<br>(allsky_example3) | A simple example module for Allsky to save data to the database. | [Documentation](https://allskyteam.github.io/allsky/developer_guide/building_module/database.html) |
| **Allsky Example Module**<br>(allsky_example) | A simple example module for Allsky. | [Documentation](https://allskyteam.github.io/allsky/developer_guide/building_module/simple_module.html) |
| **Allsky Kamera**<br>(allsky_allskykamera) | Send mapped Allsky variable data to the Allsky Kamera API |  |
| **Alpaca Telescope**<br>(allsky_alpacatelescope) | Visualizes telescope position via ASCOM Alpaca Alt/Az data. | [README](allsky_alpacatelescope/README.md) |
| **Boilerplate Module**<br>(allsky_boilerplate)<br><br>:warning: **Deprecated**, replaced by allsky_power | Example module for Allsky module developers |  |
| **Cloud Forecast**<br>(allsky_cloudforecast) | Cloud cover from the image day and night (red/blue ratio by day, missing stars at night), with a short-term nowcast and charts | [README](allsky_cloudforecast/README.md) |
| **Create Keolapse**<br>(allsky_keotimelapse) | Creates Timelapse video with additional keolapse overlays. | [README](allsky_keotimelapse/README.md) |
| **Create Round Image**<br>(allsky_esp32round) | Creates an image for use on a round OLED display. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/esp32round.html) |
| **Detect Aurora**<br>(allsky_aurora) | Flag possible aurora. | [README](allsky_aurora/README.md) |
| **Detect Lightning**<br>(allsky_lightning) | Detects lightning using an as3935 sensor | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/lightning.html) |
| **Detect Rain**<br>(allsky_rain) | Detect rain via an external digital sensor. | [README](allsky_rain/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/rain.html) |
| **Detect Rain - YOLO**<br>(allsky_raindetector) | Detect raindrops using NCNN-converted YOLO model and updates overlay. | [README](allsky_raindetector/README.md) |
| **Determine Cloud Cover**<br>(allsky_cloud)<br><br>:warning: **Deprecated** | Determine the cloud cover using an MLX90614 |  |
| **Dew Heater**<br>(allsky_dewheater) | Control a dew heater via a temperature and humidity sensor | [README](allsky_dewheater/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/dew_heater.html) |
| **Email images via SMTP or Gmail**<br>(allsky_emailsend) | Email nightly startrails/keogram/timelapse | [README](allsky_emailsend/README.md) |
| **Environment Monitor**<br>(allsky_temp) | Obtain environment data (temperature/humidity) from external sensors | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/environment.html) |
| **Generate Keogram**<br>(allsky_keogram) | Creates a keogram.  Intended to replace the original creation mechanism. |  |
| **Generate Keolapse (old)**<br>(allsky_keolapse)<br><br>:warning: **Deprecated**, replaced by allsky_keotimelapse | Creates a timelapse video with the keogram wrapped as a ring around the sky image | [README](allsky_keolapse/README.md) |
| **Generate Thermal Image**<br>(allsky_mlx90640) | Generate a thermal image from the MLX90640 IR Sensor. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/mlx90640.html) |
| **Get GPS Data**<br>(allsky_pigps) | Set date/time and position from an attached GPS | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/gps.html) |
| **Get MQTT Messages**<br>(allsky_mqttsubscribe) | Obtain data from an MQTT topic for use in overlays. | [README](allsky_mqttsubscribe/README.md) |
| **Get Solar System Data**<br>(allsky_solarsystem) | Obtain data for Solar System objects | [README](allsky_solarsystem/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/solar_system.html) |
| **Image Tuning**<br>(allsky_imagetuning) | Advanced control: Saturation, Contrast, Gamma, Sharpening, and Denoise | [README](allsky_imagetuning/README.md) |
| **Import JSON Data**<br>(allsky_jsonimport) | Read data from a JSON web source for use in overlays | [README](allsky_jsonimport/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/json_import.html) |
| **Lens Check**<br>(allsky_lenscheck) | Measures how sharp the stars are and warns of dew, frost or a lens out of focus | [README](allsky_lenscheck/README.md) |
| **Light Graph**<br>(allsky_lightgraph) | Draw a 24-hour light graph on the overlay | [README](allsky_lightgraph/README.md) |
| **Light Meter**<br>(allsky_light) | Estimate sky brightness from a light sensor (tls2591/tsl2561/ltr390) | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/light.html) |
| **Local Cloud Detection**<br>(allsky_localai) | Detect clouds using local AI modules |  |
| **LTR390 (UV Level)**<br>(allsky_ltr390)<br><br>:warning: **Deprecated**, replaced by allsky_light | Estimate UV Levels from an LTR390 sensor |  |
| **Meteor Detection (temporal)**<br>(allsky_meteordetect) | Detects meteors via frame differencing and separates them from satellites/aircraft | [README](allsky_meteordetect/README.md) |
| **Monitor Air Quality**<br>(allsky_pmsx003) | Monitor air quality using a pms5003, pms7003, or pmsa003 sensor. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/air_quality.html) |
| **Monitor Pi Current and Voltage**<br>(allsky_ina3221)<br><br>:warning: **Deprecated**, replaced by allsky_power | Monitor Pi current and voltage using an ina3221 | [README](allsky_ina3221/README.md) |
| **Monitor Pi Power**<br>(allsky_power) | Monitor Pi current and voltage using an ina219/ina260/ina3221 sensor. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/power.html) |
| **name[:100],**<br>(allsky_sharedsky) | Send images and meteors to SharedSky, measured with other cameras | [README](allsky_sharedsky/README.md) |
| **Night Recap**<br>(allsky_nightrecap) | Every morning one picture and one short video of the night: clear hours, meteors, satellites, aurora | [README](allsky_nightrecap/README.md) |
| **Open Weather Map**<br>(allsky_openweathermap) | Obtain weather data from the Open Weather Map service | [README](allsky_openweathermap/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/owm.html) |
| **Output Disk Drive Temperature**<br>(allsky_hddtemp) | Output Disk Drive Temperature for use in overlays. | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/hddtemp.html) |
| **Pi Fan Control**<br>(allsky_fans) | Control a Pi fan based on CPU or external sensor temperature | [README](allsky_fans/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/fans.html) |
| **Post to Discord**<br>(allsky_discordsend) | Post an image to a Discord server. | [README](allsky_discordsend/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/discord.html) |
| **Publish Data to Redis/MQTT/REST/influxDB**<br>(allsky_publishdata) | Publish Allsky data to Redis, MQTT, REST, or influxDB | [README](allsky_publishdata/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/publish_data.html) |
| **Run a Script**<br>(? allsky_script) | Run a custom script | [README](allsky_script/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/run_script.html) |
| **Save Data to influxdb**<br>(? allsky_influxdb)<br><br>:warning: **Deprecated**, replaced by allsky_publishdata | Save data from Allsky to influxdb | [README](allsky_influxdb/README.md) |
| **Set a GPIO Pin**<br>(allsky_gpio) | Set a GPIO Pin during day/night and night/day transition | [README](allsky_gpio/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/gpio.html) |
| **Sky Map**<br>(allsky_skymap) | Limiting magnitude and sky brightness direction by direction: light domes, dark directions and transparency | [README](allsky_skymap/README.md) |
| **Sky Quality**<br>(allsky_sqm) | Estimate sky quality from captured images | [Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/sky_quality.html) |
| **Sky Quality Meter**<br>(allsky_skyquality) | Sky brightness in mag/arcsec2 day and night, with SQM, limiting magnitude, stars and cloud cover at night, and charts | [README](allsky_skyquality/README.md) |
| **Sky Traffic**<br>(allsky_skytraffic) | Names the satellites and aircraft crossing the image and lists the next bright passes | [README](allsky_skytraffic/README.md) |
| **Space Weather**<br>(allsky_spaceweather) | Retrieve space weather data from NOAA SWPC | [README](allsky_spaceweather/README.md)<br>[Documentation](https://allskyteam.github.io/allsky/allsky_modules/extra/space_weather.html) |
| **Startrails Cleanup**<br>(allsky_startrails_mask) | Cleanup Startrails images by applying a mask. | [README](allsky_startrails_mask/README.md) |
| **Target Watch**<br>(allsky_targetwatch) | Tells whether the sky around your targets (planets, Messier objects, your own) is clear, and whether clouds or a gap are coming | [README](allsky_targetwatch/README.md) |
| **Telescope Postion Marker**<br>(allsky_telescopemarker) | Display the current telescope postion from an ASCOM Remote Server | [README](allsky_telescopemarker/README.md) |
| **tphbme680 (Temperature, Humidity, Pressure)**<br>(allsky_tphbme680)<br><br>:warning: **Deprecated**, replaced by allsky_temp | Provides T,H,P levels |  |
| **WeatherUnderground**<br>(allsky_weatherunderground) | Obtain weather data from WeatherUnderground | [README](allsky_weatherunderground/README.md) |
| **WebUI Message Notification**<br>(allsky_uimsgnotify) | Sends notifications when new WebUI messages are posted.  (Push messages, emails, via variables for Allsky Publish Data module or Overlays.) | [README](allsky_uimsgnotify/README.md) |
