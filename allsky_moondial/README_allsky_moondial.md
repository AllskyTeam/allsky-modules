# Allsky Moon Dial Module

| | |
| --- | --- |
| **Version** | v1.0.0 |
| **Level** | Beginner |
| **Runs In** | Periodic, Day, Night |
| **Testable** | Yes |

### Overview
This module generates a transparent PNG of a 24-hour dial for use in an
Allsky overlay. 

The moondial shows day, night and twilight, the times the moon is above the horizon, the current time, and the moon's current phase.
The module uses Allsky's latitude and longitude and the system time zone for accurate timings and rendering.

### Example:

![Example of the Moon Dial overlay](moondial_sample.png)

_In this example you can see that for that current night: The current time is ~4:00am.  Sunset was ~8:45pm and Moonrise ~2am. Sunrise will come ~6am and moonset will be the next afternoon ~3pm._
<br><br>

| Item || Description |
| --- | --- | --- |
|Center Image|Moon|Representation of tonight's moon phase|
||Illumination %|Optional text on top of moon image <br>_e.g. 45%_ (not shown)|
|Outer Ring|Light Blue portion| Daytime|
||Dark Blue portion| Nighttime|
||Shaded portions|Civil, Nautical, Astronomical twilight phases|
||White band|Represents period from moon rise to set|
||Time Indicator|Small stripe indicating current time like a clock hand <br>_(user configurable color)_|
||||

The moon indicator band updates after the moon has set and it is after sunrise.  This is so that the graphic doen't 'jump' at midnight or during nighttime captures.  This is nice for understanding the current or upcoming night and also makes it more useful in startails and timelapses or still images as it doesn't change during the night.

### Setup

1. From the Module Manager, add and enable **Moon Dial** in a Periodic, Day or Night flow, configure its settings, and save the flow. Choose flows according to when the dial needs to be updated.  
_(Periodic is recommended and easiest to manage unless you want diffrent colors during day and night, etc)_
2. Run the module or use the test button to create an image.
3. In the Overlay Editor, add `moondial.png` as an image and position and size
   it in the overlay. Enable the overlay for the relevant capture flows.

### Settings

| Setting | Description | Default |
| --- | --- | --- |
| Midnight Position | Where midnight falls on the dial. Top or bottom. `Top at night` puts midnight at the top after sunset and noon at the top after sunrise. | bottom |
| Hour Labels | `Midnight 6A Noon 6P` or `00 06 12 18` | Midnight 6A Noon 6P |
| Hour Labels Color | Color of the hour labels. | White |
| Show Moon Illumination | Show the moon's illumination percentage. | Yes |
| Time Indicator Sweep Color | Color of the current-time indicator. | White |
| Elevation | Observer elevation in metres. | 0 |
| Image Update Interval | Minimum time between image updates, in minutes. The module checks this when its flow runs. | 15 |
| Publish Variables | Publish the displayed sunrise, sunset, moonrise and moonset times as overlay variables. | No |

### Notes

- The image is saved as `config/overlay/images/moondial.png` under the Allsky
  installation directory. A thumbnail is also created.
- The update interval is a minimum, not a schedule: the image changes on the first eligible flow run after the interval has elapsed. (Variable publishing
  is also skipped when the image update is skipped). There is no real reason to have this lower than 10 or 15 for good dial progression.
- When **Publish Variables** is enabled, the module provides
  `${MOONDIAL_SUNRISE}`, `${MOONDIAL_SUNSET}`, `${MOONDIAL_MOONRISE}` and
  `${MOONDIAL_MOONSET}`.
  These variables are different than regular allsky variables because they do not update at midnight.  They update only after the moon has set and it is after sunrise.
