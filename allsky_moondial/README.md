# Allsky Moon Dial Module

| | |
| --- | --- |
| **Version** | v1.0.0 |
| **Level** | Beginner |
| **Runs In** | Periodic |
| **Testable** | Yes |

### Overview
This module generates a transparent PNG of a 24-hour dial for use in an Allsky overlay. 

The Moondial shows day, night, and twilights, the time span the moon is above the horizon at your location, the current time, and the moon's current phase.
The module uses Allsky's latitude and longitude and the system time zone for accurate timings and rendering.

### Example:

![Example of the Moon Dial overlay](/allsky_moondial/allsky_moondial/images/moondial-sample.png)

_In this example you can see that for that current night: The current time is ~4:00am.  Sunset was ~8:45pm and Moonrise ~2am. Sunrise will come ~6am and moonset will be the next afternoon ~3pm._
<br><br>

| Item || Description |
| --- | --- | --- |
|Center Image|Moon|Moon image shaded to show tonight's phase|
||Illumination %|Optional text on top of moon image <br>_e.g. 75%_|
|Outer Ring|Light Blue portion| Daytime|
||Dark Blue portion| Nighttime|
||Shaded portions|Civil, Nautical, Astronomical twilight phases|
||White band|Represents period from moon rise to set|
||Time Indicator|Small stripe indicating current time like a clock hand|
||||

The moon indicator band updates after the moon has set and it is after sunrise.  This is so that the graphic doen't 'jump' at midnight or during nighttime captures.  This is nice for understanding the current or upcoming night and also makes it more useful in startails and timelapses or still images as it doesn't change during the night.

### Setup

1. From the Module Manager, add and enable **Moon Dial** in a Periodic flow, configure settings if you want.  
2. Run the module or use the test button to create an image.
3. You can preview the moondial via the "Refresh" button
3. Save the flow
4. In the Overlay Editor, add `moondial.png` as an image and position and size to suit. Be sure to enable the overlay for the relevant capture flows.

Use **Refresh** to reload the image after a module run or after using the [Test Module] button; "Refresh" does not run the module, it just fetches the last generated image.

### Settings

| Setting | Description | Default |
| --- | --- | --- |
| Midnight Position | Place midnight at the `top` or `bottom`. `top at night` puts midnight at the top after sunset and noon at the top after sunrise. | `top` |
| Dial Label Style | Choose `Midnight 6A Noon 6P`, `00 06 12 18`, or `Custom`. | `Midnight 6A Noon 6P` |
| 00,06,12,18 Labels | Comma-separated labels for midnight, 6 AM, noon, and 6 PM.  Visible when *Custom* is selected. | `00,06,12,18` |
| Dial Labels | Color of the dial labels. | `#FFFFFF` |
| Time Indicator | Color of the current-time indicator. | `#FFFFFF` |
| Moon Tint | Tint of the illuminated portion of the moon image. | `#FFFCCC` |
| Illumination % | Show the moon's illumination percentage. | Yes |
| Illumination % | Color of the illumination percentage text. Visible when *Illumination %* is selected. | `#6CC744` |
| Day | Color of the daytime portion of the dial. | `#54A9F7` |
| Civil | Color of the civil twilight portions. | `#7F8FA9` |
| Nautical | Color of the nautical twilight portions. | `#476584` |
| Astro. | Color of the astronomical twilight portions. | `#354760` |
| Night | Color of the nighttime portion of the dial. | `#01004E` |
| Moon Up | Color of the moon-above-horizon band. | `#EBEBEB` |

### Advanced Settings

Less commonly updated options.

| Setting | Description | Default |
| --- | --- | --- |
| Observer Elevation | Observer elevation in metres. | 0 |
| Image Update Interval | Minimum time between image updates, in minutes. The module checks this when its flow runs. | 15 |
| Update thumbnail with [Test Module] action | Update the overlay thumbnail when testing the module. A missing thumbnail is created regardless of this setting. | No |


### Notes

- The image is saved as `config/overlay/images/moondial.png` under the Allsky installation directory. A thumbnail is also created.
- The update interval is a minimum, not a schedule: the image changes on the first eligible flow run after the interval has elapsed. (Variable publishing is also skipped when the image update is skipped). There is no real reason to have this lower than 10 or 15 for good dial progression.
- The module publishes these variables on eligible runs:
  `${MOONDIAL_SUNRISE}`, `${MOONDIAL_SUNSET}`, `${MOONDIAL_MOONRISE}` and
  `${MOONDIAL_MOONSET}`.
  These variables are different than regular allsky variables because they do not update at midnight.  They update only after the moon has set and it is after sunrise.
