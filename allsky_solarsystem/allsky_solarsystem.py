#TODO: Events
import allsky_shared as allsky_shared
from allsky_base import ALLSKYMODULEBASE
import os
import time
import sys
import ephem
import requests
import math
import datetime as dt
import re

from math import radians
from math import degrees
from datetime import datetime, timedelta, date, timezone as dt_timezone
from pathlib import Path
from typing import Any, Dict, List
from dataclasses import dataclass
from urllib.parse import quote

from skyfield.api import EarthSatellite, load, wgs84, Loader, Topos
from skyfield.api import N, S, E, W
from skyfield import almanac
from pytz import timezone

from astral.sun import azimuth, elevation, night
import astral.sun as astral_sun
from astral.moon import moonrise as astral_moonrise, moonset as astral_moonset
from astral import LocationInfo, Observer

try:
    from zoneinfo import ZoneInfo
except Exception:
    ZoneInfo = None
    
class ALLSKYSOLARSYSTEM(ALLSKYMODULEBASE):
    
	meta_data = {
		"name": "Get Solar System Data",
		"description": "Obtain data for Solar System objects",
		"docs": "docs/allsky_modules/extra/solar_system.html",  
		"module": "allsky_solarsystem",
		"version": "v1.2.3",
		"testable": "true",
		"centersettings": "false",
		"group": "Data Capture",   
		"events": [
			"periodic"
		],
		"extradatafilename": "allsky_solarsystem.json",
		"experimental": "false",	
  		"extradata": {
			"schema_version": 2,
			"migrations": [
				{
					"from_schema_version": 1,
					"to_schema_version": 2,
					"breaking": "true",
					"title": "Satellite and planet variable names changed",
					"message": "The overlay module of Allsky v2024 named the satellite and planet variables e.g. AS_25544VISIBLE, AS_25544ALT and AS_MARSAZ. They are now AS_25544_VISIBLE, AS_25544_ELE (ALT is now the satellite's height in km) and AS_MARS_AZIMUTH. RA and DEC of the planets are no longer available.",
					"changes": {
						"renamed": {
							"AS_MERCURYALT": "AS_MERCURY_ELEVATION",
							"MERCURYALT": "AS_MERCURY_ELEVATION",
							"AS_MERCURYAZ": "AS_MERCURY_AZIMUTH",
							"MERCURYAZ": "AS_MERCURY_AZIMUTH",
							"AS_MERCURYVISIBLE": "AS_MERCURY_VISIBLE",
							"MERCURYVISIBLE": "AS_MERCURY_VISIBLE",
							"AS_VENUSALT": "AS_VENUS_ELEVATION",
							"VENUSALT": "AS_VENUS_ELEVATION",
							"AS_VENUSAZ": "AS_VENUS_AZIMUTH",
							"VENUSAZ": "AS_VENUS_AZIMUTH",
							"AS_VENUSVISIBLE": "AS_VENUS_VISIBLE",
							"VENUSVISIBLE": "AS_VENUS_VISIBLE",
							"AS_MARSALT": "AS_MARS_ELEVATION",
							"MARSALT": "AS_MARS_ELEVATION",
							"AS_MARSAZ": "AS_MARS_AZIMUTH",
							"MARSAZ": "AS_MARS_AZIMUTH",
							"AS_MARSVISIBLE": "AS_MARS_VISIBLE",
							"MARSVISIBLE": "AS_MARS_VISIBLE",
							"AS_JUPITERALT": "AS_JUPITER_ELEVATION",
							"JUPITERALT": "AS_JUPITER_ELEVATION",
							"AS_JUPITERAZ": "AS_JUPITER_AZIMUTH",
							"JUPITERAZ": "AS_JUPITER_AZIMUTH",
							"AS_JUPITERVISIBLE": "AS_JUPITER_VISIBLE",
							"JUPITERVISIBLE": "AS_JUPITER_VISIBLE",
							"AS_SATURNALT": "AS_SATURN_ELEVATION",
							"SATURNALT": "AS_SATURN_ELEVATION",
							"AS_SATURNAZ": "AS_SATURN_AZIMUTH",
							"SATURNAZ": "AS_SATURN_AZIMUTH",
							"AS_SATURNVISIBLE": "AS_SATURN_VISIBLE",
							"SATURNVISIBLE": "AS_SATURN_VISIBLE",
							"AS_URANUSALT": "AS_URANUS_ELEVATION",
							"URANUSALT": "AS_URANUS_ELEVATION",
							"AS_URANUSAZ": "AS_URANUS_AZIMUTH",
							"URANUSAZ": "AS_URANUS_AZIMUTH",
							"AS_URANUSVISIBLE": "AS_URANUS_VISIBLE",
							"URANUSVISIBLE": "AS_URANUS_VISIBLE",
							"AS_NEPTUNEALT": "AS_NEPTUNE_ELEVATION",
							"NEPTUNEALT": "AS_NEPTUNE_ELEVATION",
							"AS_NEPTUNEAZ": "AS_NEPTUNE_AZIMUTH",
							"NEPTUNEAZ": "AS_NEPTUNE_AZIMUTH",
							"AS_NEPTUNEVISIBLE": "AS_NEPTUNE_VISIBLE",
							"NEPTUNEVISIBLE": "AS_NEPTUNE_VISIBLE",
							"AS_PLUTOALT": "AS_PLUTO_ELEVATION",
							"PLUTOALT": "AS_PLUTO_ELEVATION",
							"AS_PLUTOAZ": "AS_PLUTO_AZIMUTH",
							"PLUTOAZ": "AS_PLUTO_AZIMUTH",
							"AS_PLUTOVISIBLE": "AS_PLUTO_VISIBLE",
							"PLUTOVISIBLE": "AS_PLUTO_VISIBLE",
							"AS_${COUNT}ALT": "AS_${COUNT}_ELE",
							"${COUNT}ALT": "AS_${COUNT}_ELE",
							"AS_${COUNT}AZ": "AS_${COUNT}_AZ",
							"${COUNT}AZ": "AS_${COUNT}_AZ",
							"AS_${COUNT}VISIBLE": "AS_${COUNT}_VISIBLE",
							"${COUNT}VISIBLE": "AS_${COUNT}_VISIBLE"
						}
					}
				}
			],
			"database": {
				"enabled": "True",
				"table": "allsky_solarsystem",
    			"pk": "id",
    			"pk_source": "image_timestamp",
    			"pk_type": "int",
    			"include_all": "false",       
       			"time_of_day_save": {
							"day": "enabled",
							"night": "enabled",
							"nightday": "never",
							"daynight": "never",
							"periodic": "enabled"
						}         
			},          
			"values": {
				"AS_MOON_AZIMUTH": {
					"group": "Solar System",
					"format": "{dp=2|deg}",
					"type": "azimuth",
					"description": "The Moons azimuth",
          "dbtype": "float",     
					"database": {
						"include" : "true"
					}     
				},
				"AS_MOON_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=2|deg}",     
					"type": "elevation",
					"description": "The Moons elevation",
          "dbtype": "float",     
					"database": {
						"include" : "true"
					}     
				},
				"AS_MOON_VISIBLE": {
					"group": "Solar System",
					"format": "{yesno}",     
					"type": "bool",
					"description": "Is the Moon visible"
				},
				"AS_MOON_ILLUMINATION": {
					"group": "Solar System",
					"format": "{dp=1|per}",     
					"type": "number",
					"description": "The Moons illumination %",
          			"dbtype": "float",     
					"database": {
						"include" : "true"
					}     
				},
				"AS_MOON_SYMBOL": {
					"group": "Solar System",
					"type": "string",
     				"font": "moon_phases",
					"description": "The moon phase symbol (use moon ttf)"
				},
				"AS_MOON_RISE_TIME": {
					"group": "Solar System",
					"format": "{timeformat}",     
					"type": "date",
					"description": "The moon rise timestamp"
				},
				"AS_MOON_SET_TIME": {
					"group": "Solar System",
					"format": "{timeformat}",     
					"type": "date",
					"description": "The moon set timestamp"
				},
				"AS_MOON_NEW_TIME": {
					"group": "Solar System",
					"format": "{timeformat}",     
					"type": "date",
					"description": "The next new moon timestamp"
				},
				"AS_MOON_FULL_TIME": {
					"group": "Solar System",
					"format": "{timeformat}",     
					"type": "date",
					"description": "The next full moon timestamp"
				},
				"AS_SOLARSYSTEM_LASTRUN": {
					"group": "Solar System",
					"format": "{timeformat}",
					"type": "date",
					"description": "When the Solar System values were last calculated"
				},
				"AS_SUN_DAWN": {
					"group": "Solar System",
					"format": "{timeformat}",
     				"type": "date",
					"description": "The timestamp for Dawn"
				},
				"AS_SUN_SUNRISE": {
					"group": "Solar System",
					"format": "{timeformat}",
					"type": "date",
					"description": "The timestamp for Sun Rise"
				},
				"AS_SUN_NOON": {
					"group": "Solar System",
					"format": "{timeformat}",     
					"type": "date",
					"description": "The timestamp for Noon"
				},
				"AS_SUN_SUNSET": {
					"group": "Solar System",
					"format": "{timeformat}",     
					"type": "date",
					"description": "The timestamp for Sun Set"
				},
				"AS_SUN_DUSK": {
					"group": "Solar System",
					"format": "{timeformat}",     
					"type": "date",
					"description": "The timestamp for Dusk"
				},
				"AS_SUN_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",    
					"type": "azimuth",
					"description": "The azimuth of the Sun",
          			"dbtype": "float",     
					"database": {
						"include" : "true"
					}     
				},
				"AS_SUN_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",     
					"type": "elevation",
					"description": "The elevation of the Sun",
          			"dbtype": "float",
					"database": {
						"include" : "true"
					}     
				},
				"AS_MERCURY_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",          
					"type": "elevation",
					"description": "The elevation of Mercury"
				},            
				"AS_MERCURY_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",     
					"type": "azimuth",
					"description": "The AZIMUTH of Mercury"
				},
				"AS_MERCURY_VISIBLE": {
					"group": "Solar System",
					"type": "bool",
					"description": "Is Mercury visible"
				},
				"AS_VENUS_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",     
					"type": "elevation",
					"description": "The elevation of Venus"
				},
				"AS_VENUS_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",     
					"type": "azimuth",
					"description": "The AZIMUTH of Venus"
				},
				"AS_VENUS_VISIBLE": {
					"group": "Solar System",
					"type": "bool",
					"description": "Is Venus visible"
				},
				"AS_MARS_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",     
					"type": "elevation",
					"description": "The elevation of Mars"
				},
				"AS_MARS_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",     
					"type": "azimuth",
					"description": "The AZIMUTH of Mars"
				},
				"AS_MARS_VISIBLE": {
					"group": "Solar System",
					"type": "bool",
					"description": "Is Mars visible"
				},
				"AS_JUPITER_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",     
					"type": "elevation",
					"description": "The elevation of Jupiter"
				},
				"AS_JUPITER_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",     
					"type": "azimuth",
					"description": "The AZIMUTH of Jupiter"
				},
				"AS_JUPITER_VISIBLE": {
					"group": "Solar System",
					"type": "bool",
					"description": "Is Jupiter visible"
				},
				"AS_SATURN_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",     
					"type": "elevation",
					"description": "The elevation of Saturn"
				},
				"AS_SATURN_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",     
					"type": "azimuth",
					"description": "The AZIMUTH of Saturn"
				},
				"AS_SATURN_VISIBLE": {
					"group": "Solar System",
					"type": "bool",
					"description": "Is Saturn visible"
				},
				"AS_URANUS_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",
					"type": "elevation",
					"description": "The elevation of Uranus"
				},
				"AS_URANUS_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",     
					"type": "azimuth",
					"description": "The AZIMUTH of Uranus"
				},
				"AS_URANUS_VISIBLE": {
					"group": "Solar System",
					"type": "bool",
					"description": "Is Uranus visible"
				},
				"AS_NEPTUNE_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",
					"type": "elevation",
					"description": "The elevation of Neptune"
				},
				"AS_NEPTUNE_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",     
					"type": "azimuth",
					"description": "The AZIMUTH of Neptune"
				},
				"AS_NEPTUNE_VISIBLE": {
					"group": "Solar System",
					"type": "bool",
					"description": "Is Neptune visible"
				},
				"AS_PLUTO_ELEVATION": {
					"group": "Solar System",
					"format": "{dp=1|deg}",
					"type": "elevation",
					"description": "The elevation of Pluto"
				},
				"AS_PLUTO_AZIMUTH": {
					"group": "Solar System",
					"format": "{int|deg}",      
					"type": "azimuth",
					"description": "The AZIMUTH of Pluto"
				},
				"AS_PLUTO_VISIBLE": {
					"group": "Solar System",
					"type": "bool",
					"description": "Is Pluto visible"
				}
			}
		},    
		"arguments": {
			"elevation": "0",
    	"moonEnabled": "false",
			"moonElevation": "5",
			"sunEnabled": "false",
			"planetMercuryEnabled": "false",
			"planetVenusEnabled": "false",
			"planetMarsEnabled": "false",
			"planetJupiterEnabled": "false",
			"planetSaturnEnabled": "false",
			"planetUranusEnabled": "false",
				"planetNeptuneEnabled": "false",
				"planetPlutoEnabled": "false",
				"planetElevation": "10",
				"issTleSource": "retlector",
				"satTleSource": "retlector",
				"tles": "",
				"sat_min_elevation": "10",
				"issEnabled": "false",
			"issPassDays": "5",
			"issNumPass": "5",
			"issVisibleOnly": "true",
			"issPassDaysMinMaxElevation": "15",
			"issdebugPasses": "false",
			"issAOSLOSelevation": "10"
		},
		"argumentdetails": {
			"elevation": {
				"required": "false",
				"description": "Observer Elevation",
				"help": "Your elevation in metres above sea level.",
				"tab": "General",
				"type": {
					"fieldtype": "spinner",
					"min": -100,
					"max": 5000,
					"step": 1
				}           
			},    
			"moonEnabled": {
				"required": "false",
				"description": "Enable the Moon",
				"help": "Enable calculation of Moon data.",
				"tab": "Moon",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"moonElevation": {
				"required": "false",
				"description": "Minimum elevation",
				"help": "Above this value the Moon will be considered visible.",
				"tab": "Moon",
				"type": {
					"fieldtype": "spinner",
					"min": -10,
					"max": 90,
					"step": 1
				},
				"filters": {
					"filter": "moonEnabled",
					"filtertype": "show",
					"values": [
						"moonEnabled"
					]
				}            
			},        
			"sunEnabled": {
				"required": "false",
				"description": "Enable the Sun",
				"help": "Enable calculation of Sun data.",
				"tab": "Sun",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetMercuryEnabled": {
				"required": "false",
				"description": "Enable Mercury",
				"tab": "Planets",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetVenusEnabled": {
				"required": "false",
				"description": "Enable Venus",
				"tab": "Planets",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetMarsEnabled": {
				"required": "false",
				"description": "Enable Mars",
				"tab": "Planets",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetJupiterEnabled": {
				"required": "false",
				"description": "Enable Jupiter",
				"tab": "Planets",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetSaturnEnabled": {
				"required": "false",
				"description": "Enable Saturn",
				"tab": "Planets",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetUranusEnabled": {
				"required": "false",
				"description": "Enable Uranus",
				"tab": "Planets",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetNeptuneEnabled": {
				"required": "false",
				"description": "Enable Neptune",
				"tab": "Planets",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetPlutoEnabled": {
				"required": "false",
				"description": "Enable Pluto",
				"tab": "Planets",
				"type": {
					"fieldtype": "checkbox"
				}
			},
			"planetElevation": {
				"required": "false",
				"description": "Minimum elevation",
				"help": "Above this elevation the planets are considered visible.",
				"tab": "Planets",
				"type": {
					"fieldtype": "spinner",
					"min": -10,
					"max": 90,
					"step": 1
				}           
			},    
				"issEnabled": {
					"required": "false",
					"description": "Enable ISS",
				"tab": "ISS",
				"type": {
						"fieldtype": "checkbox"
					}
				},
				"issTleSource": {
					"required": "false",
					"description": "TLE Source",
					"help": "Selected source is tried first. The other source is tried if the selected source fails.",
					"tab": "ISS",
					"type": {
						"fieldtype": "select",
						"values": "retlector|Retlector,celestrak|CelesTrak",
						"default": "retlector"
					},
					"filters": {
						"filter": "issEnabled",
						"filtertype": "show",
						"values": [
							"issEnabled"
						]
					}       
				},
			"issVisibleOnly": {
				"required": "false",
				"description": "Visible Only",
				"help": "Only show visible ISS passes",
				"tab": "ISS",
				"type": {
					"fieldtype": "checkbox"
				},
				"filters": {
					"filter": "issEnabled",
					"filtertype": "show",
					"values": [
						"issEnabled"
					]
				}    
			},
			"issdebugPasses": {
				"required": "false",
				"description": "Debug Passes",
				"help": "Displays pass data when testing the module",
				"tab": "ISS",
				"type": {
					"fieldtype": "checkbox"
				},
				"filters": {
					"filter": "issEnabled",
					"filtertype": "show",
					"values": [
						"issEnabled"
					]
				}    
			},
				"issPassDays": {
					"required": "false",
					"description": "Pass days",
					"help": "The number of days ahead to look for ISS passes over your location. 0 will disable the ISS pass calculations.",
					"tab": "ISS",
					"type": {
						"fieldtype": "spinner",
						"min": 0,
						"max": 20,
						"step": 1
					},
					"layout": {
						"title": "Passes",       
						"row": "iss_pass_options",
						"width": 6
					},
					"filters": {
						"filter": "issEnabled",
						"filtertype": "show",
						"values": [
							"issEnabled"
						]
					}               
				},
				"issNumPass": {
					"required": "false",
					"description": "Number Of Passes",
					"help": "The number of passes to return when looking ahead. NOTE: the result may be less than this number",
					"tab": "ISS",
					"type": {
						"fieldtype": "spinner",
						"min": 0,
						"max": 20,
						"step": 1
					},
					"layout": {
						"row": "iss_pass_options",
						"width": 6
					},
					"filters": {
						"filter": "issEnabled",
						"filtertype": "show",
					"values": [
						"issEnabled"
					]
				}               
			},  
			"issAOSLOSelevation": {
				"required": "false",
				"description": "AOS/LOS Elevation",
				"help": "The elevation at witch AOS/LOS is calculated.",
				"tab": "ISS",
				"type": {
					"fieldtype": "spinner",
					"min": 0,
					"max": 90,
					"step": 1
				},
				"layout": {
					"title": "Elevation",       
					"row": "iss_ele_options",
					"width": 6
				},    
				"filters": {
					"filter": "issEnabled",
					"filtertype": "show",
					"values": [
						"issEnabled"
					]
				}               
			}, 
			"issPassDaysMinMaxElevation": {
				"required": "false",
				"description": "Min Elevation",
				"help": "Only show passes where the culmination is above this elevation.",
				"tab": "ISS",
				"type": {
					"fieldtype": "spinner",
					"min": 0,
					"max": 90,
					"step": 1
				},
				"layout": {
					"row": "iss_ele_options",
					"width": 6
				},    
				"filters": {
					"filter": "issEnabled",
					"filtertype": "show",
					"values": [
						"issEnabled"
					]
				}               
				},     
				"satTleSource": {
					"required": "false",
					"description": "TLE Source",
					"help": "Selected source is tried first. The other source is tried if the selected source fails.",
					"tab": "Satellites",
					"type": {
						"fieldtype": "select",
						"values": "retlector|Retlector,celestrak|CelesTrak",
						"default": "retlector"
					}
				},
				"tles": {
					"required": "false",
					"type": {
					"fieldtype": "satpicker"
				},
				"description": "Norad IDs",
				"help": "List of NORAD IDs to calculate satellite positions for. Satellite IDs can be found on the <a href=\"https://celestrak.org/satcat/search.php\" target=\"_blank\">Celestrak</a> website. See the documentaiton for more details.",
				"tab": "Satellites"
			},
			"sat_min_elevation" : {
				"required": "true",
				"description": "Minimum Elevation",
				"help": "Satellites will only be classed as visible if above this elevation, in degrees and sunlit.",
				"tab": "Satellites",                        
				"type": {
					"fieldtype": "spinner",
					"min": 0,
					"max": 90,
					"step": 1
				}
			},
			"sat_notice" : {
				"tab": "Satellites",      
				"message": "DO NOT include ISS in this tab, use the ISS tab instead. Including it here will just slow down the processing time for the satellites.",
				"type": {
					"fieldtype": "text",
					"style": {
						"width": "full",
						"alert": {
							"class": "warning"
						}
					}
				} 			
			}           
		},
		"enabled": "false",
		"businfo": [
		],
		"changelog": {
			"v1.0.0" : [
				{
					"author": "Alex Greenland",
					"authorurl": "https://github.com/allskyteam",
					"changes": "Initial Release"
				}
			],
			"v1.0.1" : [
				{
					"author": "Alex Greenland",
					"authorurl": "https://github.com/allskyteam",
					"changes": "Updates for new variables system"
				}
			],
				"v1.1.0" : [
					{
						"author": "Alex Greenland",
					"authorurl": "https://github.com/allskyteam",
					"changes": [
       			"Refactored satellite code",
						"Split ISS into its own settings",
						"Added passes overlay data to ISS"
	          ]
					}
				],
				"v1.1.1" : [
					{
						"author": "Alex Greenland",
						"authorurl": "https://github.com/allskyteam",
						"changes": [
							"Added CelesTrak CSV GP data support",
							"Added setting to use old TLE downloads"
						]
					}
				],
				"v1.1.2" : [
					{
						"author": "Alex Greenland",
						"authorurl": "https://github.com/allskyteam",
						"changes": "Switch Moon to use Astral"
					}
				],
				"v1.1.3" : [
					{
						"author": "Alex Greenland",
						"authorurl": "https://github.com/allskyteam",
						"changes": [
							"Added Retlector as the default TLE source",
							"Added CelesTrak TLE fallback",
							"Removed legacy TLE format settings"
						]
					}
				],
				"v1.1.4" : [
					{
						"author": "Benjamin Hartwich (Agent assisted)",
						"authorurl": "https://github.com/benhartwich/",
						"changes": "Overlays from Allsky v2024 that use the old satellite and planet variable names (e.g. AS_25544VISIBLE, AS_MARSAZ) are updated to the new names"
					}
				],
				"v1.2.0" : [
					{
						"author": "Benjamin Hartwich (Agent assisted)",
						"authorurl": "https://github.com/benhartwich/",
						"changes": "Runs only in the Periodic flow. Running it for every image as well did the same work several times; set the Periodic flow's interval for how often the values are updated"
					}
				],
				"v1.2.1" : [
					{
						"author": "Benjamin Hartwich (Agent assisted)",
						"authorurl": "https://github.com/benhartwich/",
						"changes": "New variable ${SOLARSYSTEM_LASTRUN}: when the values were last calculated"
					}
				],
				"v1.2.2" : [
					{
						"author": "Alex Greenland",
						"authorurl": "https://github.com/allskyteam",
						"changes": "Add new duration variables for ISS passes"
					}
				],
				"v1.2.3" : [
					{
						"author": "Benjamin Hartwich (Agent assisted)",
						"authorurl": "https://github.com/benhartwich/",
						"changes": "The Sun's position and times work in the polar night and in summer far north. A time that doesn't happen that day, e.g. sunrise in the polar night, is left empty instead of all Sun values failing"
					}
				]
			}
		}
    
	_overlay_folder = None
	_overlay_tle_folder = None
	_tmp_folder = None
	_enable_skyfield = False
	_params = {}
	_observer_lat = 0
	_observer_lon = 0
	_extra_data = {}
	_custom_fields = {}

	def __init__(self, params, event):
		try:
			super().__init__(params, event)
			allsky_shared.setupForCommandLine()
			self._overlay_folder = allsky_shared.getEnvironmentVariable('ALLSKY_OVERLAY')
			self._tmp_folder = os.path.join(self._overlay_folder, 'tmp')
			self._overlay_tle_folder = os.path.join(self._tmp_folder , 'tle')
			self._enable_skyfield = True
			try:
				ephemeris_path = os.path.join(self._tmp_folder, 'de421.bsp')
				skyfield_loader = Loader(self._tmp_folder, verbose=False)
				if (skyfield_loader.exists(ephemeris_path)):
					self.log(4, 'INFO: Using cached ephemeris data')
				else:
					self.log(4, 'INFO: Downloading ephemeris data')
				self._eph = skyfield_loader('de421.bsp')
			except Exception as err:
				self.log(0, f'ERROR in {__file__}: Unable to download de421.bsp: {err}')
				self._enable_skyfield = False
		
			self._earth = self._eph["earth"]
			self._sun = self._eph["sun"]
						
			self._observer_lat = allsky_shared.getSetting('latitude')
			self._observer_lon = allsky_shared.getSetting('longitude')
			self._observer_elevation = self.get_param('elevation', 0, int)
		
			lat = allsky_shared.convertLatLon(self._observer_lat)
			lon = allsky_shared.convertLatLon(self._observer_lon)
			self._observer = wgs84.latlon(lat, lon, elevation_m=self._observer_elevation)

			self._obs_bary = self._earth + self._observer 
						
			self._visible = {}

			self._ts = load.timescale()
			self._tz_name, self._tz = self._getTimeZone()
		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			L = eTraceback.tb_lineno
			self.log(0, f"ERROR in {__file__}: __init__ failed on line {L} - {e}")	
		  
	def _initialiseExtraData(self):
		self._extra_data = {}

	def _saveExtraData(self):
		self.log(4, f'INFO: Saving {self.meta_data["extradatafilename"]}')
		allsky_shared.saveExtraData(self.meta_data['extradatafilename'], self._extra_data, self.meta_data["module"], self.meta_data["extradata"], self._custom_fields, event=self.event)

	def _convert_ephem_date(self, ephem_date):
		date_tuple = ephem_date.tuple()

		date_timestamp = datetime(date_tuple[0], date_tuple[1], date_tuple[2], date_tuple[3], date_tuple[4], int(date_tuple[5]), tzinfo=dt_timezone.utc)
		return date_timestamp.astimezone(getattr(self, '_tz', dt_timezone.utc))

	def _getAstralMoonTime(self, moon_time_func, location, now, direction):
		search_range = range(0, -16, -1) if direction == 'previous' else range(0, 16)

		for offset in search_range:
			event_date = (now + timedelta(days=offset)).date()
			try:
				event_time = moon_time_func(location, date=event_date, tzinfo=self._tz)
			except ValueError:
				continue

			if event_time is None:
				continue

			if direction == 'previous' and event_time <= now:
				return event_time

			if direction == 'next' and event_time >= now:
				return event_time

		raise ValueError(f'Unable to find {direction} {moon_time_func.__name__} within 15 days')

	def _calculateMoon(self):
		try:
			if self._enable_skyfield:
				lat = allsky_shared.convertLatLon(self._observer_lat)
				lon = allsky_shared.convertLatLon(self._observer_lon)
				location = Observer(lat, lon, self._observer_elevation)
				now = datetime.now(self._tz)

				observer = ephem.Observer()
				observer.lat = radians(lat)
				observer.long = radians(lon)
				observer.elevation = self._observer_elevation
				moon = ephem.Moon()
				obs_date = datetime.now(dt_timezone.utc).replace(tzinfo=None)
				observer.date = obs_date
				moon.compute(observer)

				nnm = ephem.next_new_moon(observer.date)
				pnm = ephem.previous_new_moon(observer.date)

				lunation = (observer.date-pnm)/(nnm-pnm)
				symbol = lunation*26
				if symbol < 0.2 or symbol > 25.8:
					symbol = '1'  # new moon
				else:
					symbol = chr(ord('A')+int(symbol+0.5)-1)
     
				az_temp = str(moon.az).split(":")
				#moon_azimuth = az_temp[0]
				#moon_elevation = round(degrees(moon.alt),2)

				moon_azimuth = moon.az
				moon_elevation = moon.alt
				moon_illumination = round(moon.phase, 2)
				moon_phase_symbol = symbol

				if moon.alt > 0:
					moon_rise_timestamp = self._getAstralMoonTime(astral_moonrise, location, now, 'previous')
				else:
					moon_rise_timestamp = self._getAstralMoonTime(astral_moonrise, location, now, 'next')

				moon_set_timestamp = self._getAstralMoonTime(astral_moonset, location, now, 'next')

				next_full_moon = ephem.next_full_moon(observer.date)
				next_new_moon = ephem.next_new_moon(observer.date)

				moon_next_full_timestamp = self._convert_ephem_date(next_full_moon)
				moon_next_new_timestamp = self._convert_ephem_date(next_new_moon)

				self._extra_data['AS_MOON_AZIMUTH'] = math.degrees(moon_azimuth)
				self._extra_data['AS_MOON_ELEVATION'] = math.degrees(moon_elevation)
				self._extra_data['AS_MOON_ILLUMINATION'] = moon_illumination
				self._extra_data['AS_MOON_SYMBOL'] = moon_phase_symbol

				self._extra_data['AS_MOON_RISE_TIME'] = moon_rise_timestamp.timestamp()
				self._extra_data['AS_MOON_SET_TIME'] = moon_set_timestamp.timestamp()
				self._extra_data['AS_MOON_NEW_TIME'] = moon_next_new_timestamp.timestamp()
				self._extra_data['AS_MOON_FULL_TIME'] = moon_next_full_timestamp.timestamp()

				try:
					moon_min_elevation = int(self._params['moonElevation'])
				except Exception:
					moon_min_elevation = 0

				if moon_elevation > moon_min_elevation:
					self._extra_data['AS_MOON_VISIBLE'] = 'Yes'
				else:
					self._extra_data['AS_MOON_VISIBLE'] = 'No'

				self.log(4, 'INFO: Moon data calculated')
			else:
				self.log(0, 'ERROR in {__file__}: Moon enabled but cannot use due to prior error initialising skyfield.')

		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			self.log(0, f'ERROR in {__file__}: _calculateMoon failed on line {eTraceback.tb_lineno} - {e}')
		return True 

	def _getSunTimes(self, location, date):
		# Each time on its own: there is no sunrise or sunset in the polar night, and no dawn
		# or dusk in summer north of about 60°. astral's sun() then fails for the whole day,
		# so a time that doesn't happen is None and the others are still set.
		sunData = None
		try:
			sunData = {}
			for name, getTime in (('dawn', astral_sun.dawn), ('sunrise', astral_sun.sunrise),
					('noon', astral_sun.noon), ('sunset', astral_sun.sunset), ('dusk', astral_sun.dusk)):
				try:
					sunData[name] = getTime(location, date=date)
				except ValueError as e:
					sunData[name] = None
					self.log(4, f'INFO: No {name} on {date:%Y-%m-%d}: {e}')
			sunData['azimuth'] = azimuth(location, date)
			sunData['elevation'] = elevation(location, date)
		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			self.log(0, f'ERROR in {__file__}: _getSunTimes failed on line {eTraceback.tb_lineno} - {e}')
		return sunData

	def _getTimeZone(self):
		tz = "UTC"
		try:
				raw = Path("/etc/timezone").read_text(encoding="utf-8").strip()
				if raw:
						tz = raw
		except Exception:
				pass

		if ZoneInfo is not None:
				try:
						ZoneInfo(tz)
				except Exception:
						tz = "UTC"
						
		return tz, timezone(tz)
  
	def _calculateSun(self):
		try:

			lat = allsky_shared.convertLatLon(self._observer_lat)
			lon = allsky_shared.convertLatLon(self._observer_lon)

			tzName, tz = self._getTimeZone()
			location = Observer(lat, lon, self._observer_elevation)

			today = datetime.now(tz)
			tomorrow = today + timedelta(days = 1)
			yesterday = today + timedelta(days = -1)

			yesterdaySunData = self._getSunTimes(location, yesterday)
			todaySunData = self._getSunTimes(location, today)
			tomorrowSunData = self._getSunTimes(location, tomorrow)

			if allsky_shared.TOD == 'day':
				dawn = todaySunData["dawn"]
				sunrise = todaySunData["sunrise"]
				noon = todaySunData["noon"]
				sunset = todaySunData["sunset"]
				dusk = todaySunData["dusk"]
			else:
				now = datetime.now(tz)
				morning = todaySunData["dawn"] or todaySunData["noon"]
				if now.hour > 0 and now < morning:
					dawn = todaySunData["dawn"]
					sunrise = todaySunData["sunrise"]
					noon = todaySunData["noon"]
					sunset = yesterdaySunData["sunset"]
					dusk = yesterdaySunData["dusk"]
				else:
					dawn = tomorrowSunData["dawn"]
					sunrise = tomorrowSunData["sunrise"]
					noon = tomorrowSunData["noon"]
					sunset = todaySunData["sunset"]
					dusk = todaySunData["dusk"]

			# A time that doesn't happen is left out, so the overlay shows the field's "empty" text.
			for variable, value in (('AS_SUN_DAWN', dawn), ('AS_SUN_SUNRISE', sunrise), ('AS_SUN_NOON', noon),
					('AS_SUN_SUNSET', sunset), ('AS_SUN_DUSK', dusk)):
				if value is not None:
					self._extra_data[variable] = value.timestamp()

			self._extra_data['AS_SUN_AZIMUTH'] = str(float(todaySunData["azimuth"]))
			self._extra_data['AS_SUN_ELEVATION'] = str(float(todaySunData["elevation"]))
			
			self.log(4, 'INFO: Sun data calculated')
		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			self.log(0, f'ERROR in {__file__}: _calculateSun failed on line {eTraceback.tb_lineno} - {e}')

		return True

	def _set_planet_data(self, planet, observer_location, planet_name):
		try:
			self.log(4, f'INFO: Calculating position of {planet_name}')
			timescale = load.timescale()
			time_now = timescale.now()

			astrometric = observer_location.at(time_now).observe(planet).apparent()
			alt, az, distance = astrometric.altaz()

			alt_degrees = alt.degrees
			az_degrees = az.degrees
			planet_key = planet_name.upper()
			self._extra_data[f'AS_{planet_key}_ELEVATION'] = alt_degrees
			self._extra_data[f'AS_{planet_key}_AZIMUTH'] = az_degrees

			try:
				planet_min_elevation = int(self._params['planetElevation'])
			except Exception:
				planet_min_elevation = 0
						
			if alt.degrees > planet_min_elevation:
				self._extra_data[f'AS_{planet_key}_VISIBLE'] = 'Yes'
			else:
				self._extra_data[f'AS_{planet_key}_VISIBLE'] = 'No'
		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			self.log(0, f"ERROR in {__file__}: _set_planet_data failed on line {eTraceback.tb_lineno} - {e}")
   
	def _calculate_planets(self):
		try:
			earth = self._eph['earth']
			latitude = allsky_shared.convertLatLon(self._observer_lat)
			longitude = allsky_shared.convertLatLon(self._observer_lon)
			observer_location = earth + Topos(latitude_degrees=latitude, longitude_degrees=longitude, elevation_m=0)
			
			if self.get_param('planetMercuryEnabled', False, bool):       
				self._set_planet_data(self._eph['MERCURY BARYCENTER'], observer_location, 'Mercury')

			if self.get_param('planetVenusEnabled', False, bool):       
				self._set_planet_data(self._eph['VENUS BARYCENTER'], observer_location, 'Venus')

			if self.get_param('planetMarsEnabled', False, bool):       
				self._set_planet_data(self._eph['MARS BARYCENTER'], observer_location, 'Mars')

			if self.get_param('planetJupiterEnabled', False, bool):       
				self._set_planet_data(self._eph['JUPITER BARYCENTER'], observer_location, 'Jupiter')

			if self.get_param('planetSaturnEnabled', False, bool):       
				self._set_planet_data(self._eph['SATURN BARYCENTER'], observer_location, 'Saturn')

			if self.get_param('planetUranusEnabled', False, bool):       
				self._set_planet_data(self._eph['URANUS BARYCENTER'], observer_location, 'Uranus')                    

			if self.get_param('planetNeptuneEnabled', False, bool):       
				self._set_planet_data(self._eph['NEPTUNE BARYCENTER'], observer_location, 'Neptune')                    

			if self.get_param('planetPlutoEnabled', False, bool):       
				self._set_planet_data(self._eph['PLUTO BARYCENTER'], observer_location, 'Pluto')  

			self.log(4, 'INFO: Planet data calculated')
		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			self.log(0, f"ERROR in {__file__}: _calculate_planets failed on line {eTraceback.tb_lineno} - {e}")
   
	def _get_tle_source(self, data_key):
		data_key = str(data_key).strip()
		param = 'issTleSource' if data_key == '25544' else 'satTleSource'
		source = self.get_param(param, 'retlector', str, True).strip().lower()

		if source in ['retlector', 'celestrak']:
			return source

		self.log(0, f"WARNING: Unknown TLE source '{source}' for {data_key}; using Retlector")
		return 'retlector'

	def _get_tle_source_order(self, source):
		if source == 'celestrak':
			return ['celestrak', 'retlector']

		return ['retlector', 'celestrak']

	def _is_tle_catalog_id(self, data_key):
		return data_key.isdigit() or re.match(r'^[A-Za-z]\d+$', data_key) is not None

	def _get_tle_request(self, source, data_key):
		data_key = str(data_key).strip()
		if not data_key:
			raise ValueError('TLE data key cannot be blank')

		if source == 'retlector':
			return f'https://retlector.eu/{quote(data_key, safe="")}/tle', {}

		if source == 'celestrak':
			params = {}
			if self._is_tle_catalog_id(data_key):
				params['CATNR'] = data_key
			else:
				params['GROUP'] = data_key

			params['FORMAT'] = 'TLE'

			return 'https://celestrak.org/NORAD/elements/gp.php', params

		raise ValueError(f'Unknown TLE source: {source}')

	def _format_file_age(self, file_age):
		total_minutes = max(0, int(file_age * 24 * 60))
		days = total_minutes // (24 * 60)
		hours = (total_minutes % (24 * 60)) // 60
		minutes = total_minutes % 60

		def plural(value, unit):
			return f'{value} {unit}' if value == 1 else f'{value} {unit}s'

		if days > 0:
			age_parts = [plural(days, 'day')]
			if hours > 0:
				age_parts.append(plural(hours, 'hour'))
			return ' '.join(age_parts)

		if hours > 0:
			age_parts = [plural(hours, 'hour')]
			if minutes > 0:
				age_parts.append(plural(minutes, 'minute'))
			return ' '.join(age_parts)

		if minutes > 0:
			return plural(minutes, 'minute')

		return 'less than 1 minute'

	def _get_tle_cache_filename(self, source, data_key):
		data_key = str(data_key).strip()
		if not data_key:
			raise ValueError('TLE data key cannot be blank')

		safe_data_key = ''.join(char if char.isalnum() or char in ['-', '_'] else '_' for char in data_key)
		return os.path.join(self._overlay_tle_folder, f'{source}_{safe_data_key}.tle')

	def _write_tle_cache(self, data_filename, response_text):
		umask = os.umask(0)
		try:
			with open(os.open(data_filename, os.O_CREAT | os.O_WRONLY | os.O_TRUNC, 0o777), 'w', encoding='utf-8') as outfile:
				for line in response_text.splitlines():
					if line.strip():
						outfile.write(line.strip() + os.linesep)
		finally:
			os.umask(umask)

	def _parse_tle_lines(self, lines, source_name):
		tle_data = {}
		clean_lines = [line.rstrip('\r\n') for line in lines if line.strip()]

		if not clean_lines:
			raise ValueError(f'No TLE data found in {source_name}')

		if len(clean_lines) % 3 != 0:
			raise ValueError(f'Incomplete TLE data in {source_name}')

		counter = 0
		for index in range(0, len(clean_lines), 3):
			line1 = clean_lines[index].strip()
			line2 = clean_lines[index + 1].strip()
			line3 = clean_lines[index + 2].strip()

			if not line2.startswith('1 ') or not line3.startswith('2 '):
				raise ValueError(f'Invalid TLE data in {source_name}')

			tle_data[counter] = {
				'line1': line1,
				'line2': line2,
				'line3': line3
			}
			counter = counter + 1

		return tle_data

	def _read_tle_file(self, data_filename):
		with open(data_filename, encoding="utf-8") as file:
			return self._parse_tle_lines(file, data_filename)

	def _load_tle_from_source(self, source, data_key):
		data_filename = self._get_tle_cache_filename(source, data_key)

		if os.path.exists(data_filename):
			file_modified_time = int(os.path.getmtime(data_filename))
			file_age = int(time.time()) - file_modified_time
			file_age = file_age / 60 / 60 / 24
		else:
			file_age = 9999

		if file_age > 2:
			url, params = self._get_tle_request(source, data_key)
			timeout = 5 if self._is_tle_catalog_id(data_key) else 10
			response = requests.get(url, params=params, timeout=timeout)
			response.raise_for_status()

			if response.text.strip() == 'No GP data found':
				raise LookupError(f'No TLE data found for {data_key} from {source}')

			tle_data = self._parse_tle_lines(response.text.splitlines(), f'{source} response for {data_key}')
			self._write_tle_cache(data_filename, response.text)
			self.log(4, f'INFO: {data_key} downloaded from {source}')
			return tle_data

		self.log(4, f'INFO: {data_key} loaded from {source} cache, elements are {self._format_file_age(file_age)} old')
		return self._read_tle_file(data_filename)

	def _fetch_tle_data(self, data_key):
		tle_data = {}
		last_error = None

		try:
			data_key = str(data_key).strip()
			if not data_key:
				raise ValueError('TLE data key cannot be blank')

			self.log(4, f'INFO: Loading Satellite {data_key}', True)
			allsky_shared.createTempDir(self._overlay_tle_folder)

			sources = self._get_tle_source_order(self._get_tle_source(data_key))
			for index, source in enumerate(sources):
				try:
					tle_data = self._load_tle_from_source(source, data_key)
					if tle_data:
						return tle_data
				except Exception as e:
					last_error = e
					if index < len(sources) - 1:
						self.log(0, f'WARNING: Unable to load TLE data for {data_key} from {source}; trying {sources[index + 1]} - {e}')
					else:
						self.log(0, f'ERROR: Unable to load TLE data for {data_key} from {source} - {e}')
		except Exception as e:
			last_error = e

		if last_error is not None:
			self.log(0, f"ERROR in {__file__}: _fetch_tle_data failed for {data_key} - {last_error}")

		return tle_data

	def _tz_dt(self, d: dt.datetime, tzname: str) -> dt.datetime:
			if d.tzinfo is None:
					d = d.replace(tzinfo=dt.timezone.utc)
			if tzname.upper() == "UTC" or ZoneInfo is None:
					return d.astimezone(dt.timezone.utc)
			return d.astimezone(ZoneInfo(tzname))
    
	def _calcSatellites(self):

		results = {}
  
		try:
			iss_enabled = self.get_param('issEnabled', False, bool)
			iss_visible_only = self.get_param('issVisibleOnly', False, bool)
			norad_ids_list = self.get_param('tles', '', str)
			iss_pass_days = self.get_param('issPassDays', 0, int)
			iss_min_max_alt_deg = self.get_param('issPassDaysMinMaxElevation', '', str)
			min_event_alt_deg = self.get_param('sat_min_elevation', '', str)
			twilight_sun_alt_deg = allsky_shared.get_setting('angle')
			iss_max_passes = self.get_param('issNumPass', 3, int)
			iss_debug_passes = self.get_param('issdebugPasses', False, bool)   
			iss_aos_los_elevation = self.get_param('issAOSLOSelevation', 10, int)
   
			if not norad_ids_list.strip():
					norad_ids = []
			else:
					norad_ids = [v.strip() for v in norad_ids_list.split(',') if v.strip()]

			if iss_enabled and '25544' not in norad_ids:
				norad_ids.append('25544')
			
			for norad_id in norad_ids:
				tle_data = self._fetch_tle_data(norad_id.strip())
				if not tle_data:
					self.log(0, f'ERROR: No TLE data available for {norad_id}')
					continue

				sat = EarthSatellite(
					tle_data[0]['line2'],
					tle_data[0]['line3'],
					tle_data[0]['line1']
				)

				satnum = getattr(sat.model, "satnum", None)
				sat_key = str(satnum) if satnum is not None else sat.name

				if norad_id == '25544' and iss_enabled and iss_pass_days > 0:
					passes = self._find_passes(
								sat=sat,
								days=iss_pass_days,
								visible_only=iss_visible_only,
								min_max_alt_deg=iss_min_max_alt_deg,
								min_event_alt_deg=iss_aos_los_elevation,
								twilight_sun_alt_deg=twilight_sun_alt_deg,
								max_passes=iss_max_passes,
						)
				else:
					passes = []
     
				results[sat_key] = {
						"name": sat.name,
						"norad_id": satnum,
						"tle_epoch_local": self._tz_dt(
								sat.epoch.utc_datetime().replace(tzinfo=dt.timezone.utc),
								self._tz_name,
						).isoformat(),
						"tle_age_days": float(self._ts.now() - sat.epoch),
						"position_now": self._satellite_position_now(sat),
						"passes": passes
				}

				if iss_debug_passes:
					for i, p in enumerate(passes, start=1):
							rise = p["rise"]
							culm = p["culmination"]
							set_ = p["set"]

							print(f"Pass {i}")
							print(f"  Rise: {rise['time_local']}  alt={rise['alt_deg']:.1f}° az={rise['az_deg']:.1f}°")
							print(f"  Max : {culm['time_local']} alt={culm['max_alt_deg']:.1f}° az={culm['az_deg']:.1f}°")
							print(f"  Set : {set_['time_local']}  alt={set_['alt_deg']:.1f}° az={set_['az_deg']:.1f}°")
							print(f"  Duration: {p['duration_s']} s")
							print(f"  Visible any: {p['pass_visible_any']}")
							print()
    
				self._add_satellite_to_extra_data(results[sat_key])
     
		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			L = eTraceback.tb_lineno
			self.log(0, f"ERROR in {__file__}: _calcSatellites failed on line {L} - {e}")	
		  
		return True

	def _satellite_position_now(self, sat: EarthSatellite, twilight_sun_alt_deg: float = -6.0) -> Dict[str, Any]:
		try:
			t = self._ts.now()

			topo = (sat - self._observer).at(t)
			alt, az, dist = topo.altaz()

			sub = sat.at(t).subpoint()

			sat_sunlit = bool(sat.at(t).is_sunlit(self._eph))
			sun_alt = self._sun_altitude_deg(t)
			observer_dark = sun_alt < float(twilight_sun_alt_deg)
			above_horizon = alt.degrees > 0.0

			is_visible = bool(sat_sunlit and observer_dark and above_horizon)
			
			return {
					"time_local": self._tz_dt(
							t.utc_datetime().replace(tzinfo=dt.timezone.utc),
							self._tz_name,
					).isoformat(),
					"alt_deg": float(alt.degrees),
					"az_deg": float(az.degrees),
					"range_km": float(dist.km),
					"sat_alt_km": float(sub.elevation.km),
					"subpoint": {
							"lat_deg": float(sub.latitude.degrees),
							"lon_deg": float(sub.longitude.degrees),
							"elevation": float(sub.elevation.km),
							"elevation_m": float(sub.elevation.m)
					},
					"sunlit": sat_sunlit,
					"sun_alt_deg": sun_alt,
					"observer_dark": observer_dark,
					"above_horizon": above_horizon,
					"is_visible": is_visible
			}
   
		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			L = eTraceback.tb_lineno
			self.log(0, f"ERROR in {__file__}: _satellite_position_now failed on line {L} - {e}")	
   
		return {}

	def _find_passes(
			self,
			sat: EarthSatellite,
			days: float,
			visible_only: bool = False,
			min_max_alt_deg: float = 0.0,
			min_event_alt_deg: float = 0.0,
			twilight_sun_alt_deg: float = -6.0,
			max_passes: int = 3,
	) -> List[Dict[str, Any]]:
			t0 = self._ts.now()
			t1 = t0 + float(days)

			times, events = sat.find_events(self._observer, t0, t1, altitude_degrees=float(min_event_alt_deg))

			passes: List[Dict[str, Any]] = []
			i = 0
			while i < len(events) - 2 and len(passes) < int(max_passes):
					if events[i] == 0 and events[i + 1] == 1 and events[i + 2] == 2:
							tr, tc, ts_ = times[i], times[i + 1], times[i + 2]

							r_alt, r_az, _ = (sat - self._observer).at(tr).altaz()
							c_alt, c_az, _ = (sat - self._observer).at(tc).altaz()
							s_alt, s_az, _ = (sat - self._observer).at(ts_).altaz()

							max_alt = float(c_alt.degrees)
							if max_alt < float(min_max_alt_deg):
									i += 3
									continue

							r_flags = self._event_flags(sat, tr, twilight_sun_alt_deg)
							c_flags = self._event_flags(sat, tc, twilight_sun_alt_deg)
							s_flags = self._event_flags(sat, ts_, twilight_sun_alt_deg)

							pass_visible_any = bool(r_flags["visible"] or c_flags["visible"] or s_flags["visible"])
							if visible_only and not pass_visible_any:
									i += 3
									continue

							rise_dt_utc = tr.utc_datetime().replace(tzinfo=dt.timezone.utc)
							culm_dt_utc = tc.utc_datetime().replace(tzinfo=dt.timezone.utc)
							set_dt_utc = ts_.utc_datetime().replace(tzinfo=dt.timezone.utc)

							rise_local = self._tz_dt(rise_dt_utc, self._tz_name)
							culm_local = self._tz_dt(culm_dt_utc, self._tz_name)
							set_local = self._tz_dt(set_dt_utc, self._tz_name)

							duration_s = int((set_dt_utc - rise_dt_utc).total_seconds())

							passes.append(
									{
											"rise": {
													"time_local": rise_local.isoformat(),
													"alt_deg": float(r_alt.degrees),
													"az_deg": float(r_az.degrees),
													**r_flags,
											},
											"culmination": {
													"time_local": culm_local.isoformat(),
													"alt_deg": float(c_alt.degrees),
													"az_deg": float(c_az.degrees),
													"max_alt_deg": max_alt,
													**c_flags,
											},
											"set": {
													"time_local": set_local.isoformat(),
													"alt_deg": float(s_alt.degrees),
													"az_deg": float(s_az.degrees),
													**s_flags,
											},
											"duration_s": duration_s,
											"pass_visible_any": pass_visible_any,
									}
							)

							i += 3
					else:
							i += 1

			self.log(4, f'INFO: Found {len(passes)} passes for {sat.name}, min culmination altitude {min_max_alt_deg} deg')

			return passes
      
	def _sun_altitude_deg(self, t) -> float:
			alt, _, _ = (self._sun - self._obs_bary).at(t).altaz()
			return float(alt.degrees)
      
	def _event_flags(self, sat: EarthSatellite, t, twilight_sun_alt_deg: float) -> Dict[str, Any]:
			sat_sunlit = bool(sat.at(t).is_sunlit(self._eph))
			sun_alt = self._sun_altitude_deg(t)
			observer_dark = sun_alt < float(twilight_sun_alt_deg)
			visible = sat_sunlit and observer_dark
			return {
					"sat_sunlit": sat_sunlit,
					"sun_alt_deg": sun_alt,
					"observer_dark": observer_dark,
					"visible": visible,
			}

	def _iso_to_unix(self, ts: str) -> int:
			dt = datetime.fromisoformat(ts)
			return int(dt.timestamp())

	def _add_satellite_to_extra_data(self, data, prefix=''):
           
		try:
				if data['position_now']:
					altitude = data['position_now']['subpoint']['elevation']
					az = data['position_now']['az_deg']
					ele = data['position_now']['alt_deg']
					distance = data['position_now']['range_km']
					visible = data['position_now']['is_visible']
					norad_id = data['norad_id']
					name = data['name']
			
					if norad_id == 25544:
						self._custom_fields[f'AS_{prefix}{norad_id}_VISIBLE_PASSES'] = {
							'value': 0,
							'group': 'Solar System',
							'type': 'string',
							'description': f'Text flag for no passes available'
						}
			
						if data['passes']:
				
							visible_count = sum(
									1 for p in data['passes'] if p.get('pass_visible_any', False)
							)

							self._custom_fields[f'AS_{prefix}{norad_id}_VISIBLE_PASSES']['value'] = 0 if visible_count == 0 else ''

							for index, sat_pass in enumerate(data['passes'], start=1):
									rise = sat_pass['rise']
									culm = sat_pass['culmination']
									set_ = sat_pass['set']
         
									self._custom_fields[f'AS_{prefix}{norad_id}_PASS{index}_RISE_TIME'] = {
										'value': self._iso_to_unix(rise['time_local']),
										'group': 'Solar System',
										'format': '{timeformat}',
										'type': 'date',
										'description': f'ISS Pass {index} Rise Time'
									}
         
									self._custom_fields[f'AS_{prefix}{norad_id}_PASS{index}_CUL_TIME'] = {
										'value': self._iso_to_unix(culm['time_local']),
										'group': 'Solar System',
										'format': '{timeformat}',
										'type': 'date',
										'description': f'ISS Pass {index} Culmination Time'
									}

									self._custom_fields[f'AS_{prefix}{norad_id}_PASS{index}_SET_TIME'] = {
										'value': self._iso_to_unix(set_['time_local']),
										'group': 'Solar System',
										'format': '{timeformat}',
										'type': 'date',
										'description': f'ISS Pass {index} Set Time'
									}
                       
									self._custom_fields[f'AS_{prefix}{norad_id}_PASS{index}_DURATION'] = {
										'value': sat_pass['duration_s'],
										'group': 'Solar System',
										'format': '{dp=0}',
										'type': 'date',
										'description': f'ISS Pass {index} Duration in seconds'
									}

									duration_s = int(round(sat_pass['duration_s']))
									minutes, seconds = divmod(duration_s, 60)
									duration_str = f'{minutes}m {seconds:02d}s' if minutes else f'{seconds}s'
									self._custom_fields[f'AS_{prefix}{norad_id}_PASS{index}_DURATION_MS'] = {
										'value': duration_str,
										'group': 'Solar System',
										'format': '',
										'type': 'string',
										'description': f'ISS Pass {index} Duration in minutes and seconds'
									}
         
									self._custom_fields[f'AS_{prefix}{norad_id}_PASS{index}_MAX_ELE'] = {
										'value': culm['max_alt_deg'],
										'group': 'Solar System',
										'format': '{dp=2}',
										'type': 'elevation',
										'description': f'ISS Pass {index} Max Elevation in degrees'
									}
                               
									self._custom_fields[f'AS_{prefix}{norad_id}_PASS{index}_VISIBLE'] = {
										'value': sat_pass['pass_visible_any'],
										'group': 'Solar System',
										'type': 'bool',
										'description': f'ISS Pass {index} Visible'
									}
     
					self._custom_fields[f'AS_{prefix}{norad_id}_ID'] = {
						'value': norad_id,
						'group': 'Solar System',
						'type': 'string',
						'description': 'Satellite id'
					}
					self._custom_fields[f'AS_{prefix}{norad_id}_NAME'] = {
						'value': name,
						'group': 'Solar System',
						'type': 'string',
						'description': 'Satellite name'
					}   
					self._custom_fields[f'AS_{prefix}{norad_id}_ELE'] = {
						'value': float(ele),      
						'group': 'Solar System',
						'type': 'elevation',
						'format': '{dp=2|deg}',    
						'description': 'Satellite altitude'
					}
					self._custom_fields[f'AS_{prefix}{norad_id}_AZ'] = {
						'value': float(az),
						'group': 'Solar System',
						'type': 'azimuth',
						'format': '{int|deg}', 
						'description': 'Satellite azimuth'
					}
					self._custom_fields[f'AS_{prefix}{norad_id}_ALT'] = {
						'value': float(altitude),      
						'group': 'Solar System',
						'type': 'number',
						'format': '{dp=2}',
						'description': 'Satellite altitude'
					}   
					self._custom_fields[f'AS_{prefix}{norad_id}_DISTANCE'] = {
						'value': float(distance),
						'group': 'Solar System',
						'type': 'number',
						'description': 'Satellite distance in KM'
					}
					self._custom_fields[f'AS_{prefix}{norad_id}_VISIBLE'] = {
						'value': visible,
						'group': 'Solar System',
						'type': 'bool',
						'format': '{yesno}',
						'description': 'Satellite visible'
					}
		except Exception as e:
			eType, eObject, eTraceback = sys.exc_info()
			self.log(0, f"ERROR in {__file__}: _add_satellite_to_extra_data failed on line {eTraceback.tb_lineno} - {e}")    
          
	def run(self):
		# check Skyfield initilaised ok
		self._initialiseExtraData()

		if self.get_param('moonEnabled', False, bool):
			self._calculateMoon()

		if self.get_param('sunEnabled', False, bool):
			self._calculateSun()

		self._calculate_planets()
		
		self._calcSatellites()

		# When these values were calculated: the module runs in the Periodic flow,
		# so they can be older than the image.
		self._extra_data['AS_SOLARSYSTEM_LASTRUN'] = time.time()

		self._saveExtraData()

		return 'OK'

def solarsystem(params, event):
	allskySolarSystem = ALLSKYSOLARSYSTEM(params, event)
	result = allskySolarSystem.run()

	return result

def solarsystem_cleanup():
	moduleData = {
	    "metaData": ALLSKYSOLARSYSTEM.meta_data,
	    "cleanup": {
	        "files": {
	            ALLSKYSOLARSYSTEM.meta_data['extradatafilename']
	        },
	        "env": {}
	    }
	}
	allsky_shared.cleanupModule(moduleData)
