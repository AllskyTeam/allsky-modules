#!/usr/bin/env bash

DEBUG="false"
USE_EXPERIMENTAL="false"		# Output a flag for experimental modules?  It makes the table wider...

# Create a markdown table with info on all modules.
# To use, redirect stdout to a file, than get into README.md and remove the old table and
# read in the new one.
# The table is the last thing in README.md so it's easy to remove.

# This script should be run by the AllskyTeam for every release.


if [[ $# -ne 0 ]]; then
	MODULES=$*
else
	MODULES="$( find . -maxdepth 1 -mindepth 1 -type d -name 'allsky_*' | sed 's;^\./;;' )"
	if [[ -z ${MODULES} ]]; then
		echo "No modules found in ${PWD}." >&2
		exit 1
	fi
fi

function getValue()
{
	local VAR="${1}"
	local FILE="${2}"
	local STRING   X

	STRING="\"${VAR}\""
	if X="$( grep -E -m 1 "${STRING}.*:.*\"|${STRING}.*:.*{" "${FILE}" )" ; then
		# Handle spaces and tabs.
		echo "${X}" | sed -e "s/${STRING}//" -e 's/://' -e 's/^[ \t]*//' -e 's/[ \t]*$//' -e 's/",$//' -e 's/"//g'
	fi
}

MODULE_DOCS="https://allskyteam.github.io/allsky/"

# Output the markdown table header.
if [[ ${USE_EXPERIMENTAL} == "true" ]]; then
	E=" Experimental |"
	E_DASH=" ------------ |"
else
	E=""
	E_DASH=""
fi
echo "Name<br>(Directory) | Description | Documentation |${E}"
echo "---- | ----------- | ------------- |${E_DASH}"


for M_DIR in ${MODULES}
do
	PY="${M_DIR}/${M_DIR}.py"

	# Get the fields.
	NAME="$( getValue "name" "${PY}" )"
	[[ ${DEBUG} == "true" ]] && echo "NAME=[${NAME}]"

	MODULE="$( getValue "module" "${PY}" )"
	[[ ${DEBUG} == "true" ]] && echo "MODULE=[${MODULE}]"
	if [[ -z ${MODULE} ]]; then
		echo "WARNING: The module in directory [${M_DIR}] has no 'module' field." >&2
		MODULE="${M_DIR}"
	elif [[ ${MODULE} != "${M_DIR}" ]]; then
#		echo "WARNING: The 'module' setting for directory [${M_DIR}] is [${MODULE}]." >&2
		MODULE="${M_DIR}"	# For the TOC we want the directory name.
	fi

	DESCRIPTION="$( getValue "description" "${PY}" )"
	[[ ${DEBUG} == "true" ]] && echo "DESCRIPTION=[${DESCRIPTION}]"

	DOCS="$( getValue "docs" "${PY}" )"
	if [[ -n ${DOCS} ]]; then
		DOCS="[Documentation](${DOCS/docs\//${MODULE_DOCS}})"
	fi
	[[ ${DEBUG} == "true" ]] && echo "DOCS=[${DOCS}]"

	# Special case.  This module is an example of a deprecated one.
	if [[ ${M_DIR} == "allsky_boilerplate" ]]; then
		DEPRECATED=""
	else
		DEPRECATED="$( getValue "deprecation" "${PY}" )"		# If it exists the value is usually "{"
    	if [[ -n ${DEPRECATED} ]]; then
			DEPRECATED="**Deprecated**"
			REPLACEDBY="$( getValue "replacedby" "${PY}" )"
			[[ -n ${REPLACEDBY} && ${REPLACEDBY,,} != "none" ]] && DEPRECATED+=", replaced by ${REPLACEDBY}"
		fi
	fi
	[[ ${DEBUG} == "true" ]] && echo "DEPRECATED=[${DEPRECATED}]"

	if [[ ${USE_EXPERIMENTAL} == "true" ]]; then
		EXPERIMENTAL="$( getValue "experimental" "${PY}" )"
		[[ -n ${EXPERIMENTAL} && ${EXPERIMENTAL,,} == "true" ]] && EXPERIMENTAL="Yes"
		[[ ${DEBUG} == "true" ]] && echo "EXPERIMENTAL=[${EXPERIMENTAL}]"
	fi

	for README in "${M_DIR}/README.md" "${M_DIR}/readme.txt"
	do
		if [[ -f ${README} ]]; then
			[[ -n ${DOCS} ]] && DOCS="<br>${DOCS}"
			DOCS="[README](${README})${DOCS}"		# README first
		else
			README=""
		fi
		[[ ${DEBUG} == "true" ]] && echo "README=[${README}]"
	done

	if [[ ${USE_EXPERIMENTAL} == "true" ]]; then
		E=" ${EXPERIMENTAL} |"
	else
		E=""
	fi
	echo -n "| **${NAME}**<br>(_${MODULE}_)"
	if [[ -n ${DEPRECATED} ]]; then
		echo -n "<br><br>:warning: ${DEPRECATED}"
	fi
	echo " | ${DESCRIPTION} | ${DOCS} |${E}"
done | sort
