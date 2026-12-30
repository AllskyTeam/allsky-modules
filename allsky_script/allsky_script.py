""" allsky_script.py

This module runs a custom script.
"""

import allsky_shared as allsky_shared
from allsky_base import ALLSKYMODULEBASE
import os
import subprocess

class ALLSKYSCRIPT(ALLSKYMODULEBASE):

	meta_data = {
		"name": "Run a Script",
		"description": "Run a custom script",
		"docs": "docs/allsky_modules/extra/run_script.html",
		"module": "allsky_script",
		"version": "v2.0.1",
		"testable": "true",
		"events": [
			"day",
			"night",
			"daynight",
			"nightday",
			"periodic"
		],
		"experimental": "false",
		"group": "Allsky Control",
		"arguments":{
			"scriptlocation": "",
			"useshell": "false"
		},
		"argumentdetails": {
			"scriptlocation" : {
				"required": "true",
				"description": "File Location",
				"help": "The location of the script to run.",
				"type": {
					"fieldtype": "commandfile"
				}

			},
			"shellnotice": {
				"message": "<strong>NOTE</strong> Use this with extereme caution. If you are unsure of the implications do not select this option",
				"type": {
					"fieldtype": "text",
					"style": {
						"width": "full",
						"alert": {
							"class": "danger"
						}
					}
				}
			},
			"useshell" : {
				"required": "false",
				"description": "Use Shell",
				"help": "Runs the command in a shell.",
				"type": {
					"fieldtype": "checkbox"
				}
			}
		},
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
					"changes": "Updated to new module format"
				}
			],
			"v2.0.0" : [
				{
					"author": "Alex Greenland",
					"authorurl": "https://github.com/allskyteam",
					"changes": "Added file selector for script location and option to run with shell."
				}
			],
			"v2.0.1" : [
				{
					"author": "Eric Claeys",
					"authorurl": "https://github.com/allskyteam",
					"changes": "Added 'module' field."
				}
			]
		}
	}


	def run(self):
		script = self.get_param('scriptlocation', '', str, True)

		if script:
			if os.path.isfile(script):
				if os.access(script, os.X_OK):
					script_result = subprocess.run(script, text=True, capture_output=True)
					result = f"Script {script} Executed."
					self.log(4, f"INFO: Script result Exit Code - {script_result.returncode} Output - {script_result.stdout}")
				else:
					result = f"Script {script} Is NOT Executeable."
					self.log(0, f"ERROR in {__file__}: {result}")
			else:
				result = f"Script {script} Not Found."
				self.log(0, f"ERROR in {__file__}: {result}")
		else:
			result = f"Script cannot be empty."
			self.log(0, f"ERROR in {__file__}: {result}")
		
		return result


def script(params, event):
	allsky_script = ALLSKYSCRIPT(params, event)
	result = allsky_script.run()

	return result
