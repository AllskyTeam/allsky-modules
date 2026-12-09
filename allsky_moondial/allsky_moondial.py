"""
allsky_moondial.py

Part of AllSky flow-runner.py modules.
https://github.com/AllskyTeam/allsky

Generates a PNG showing the moon visibility around a 24-hour circle.

Possible Future Features:
[ ] soft orange glow at sunrise / sunset on top of sky ring?

"""

from __future__ import annotations

import allsky_shared as allsky_shared
from allsky_base import ALLSKYMODULEBASE

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union
import math
from datetime import datetime

import os
import subprocess
import pwd
import cv2
import numpy as np
import ephem

ALLSKYHOME = allsky_shared.get_environment_variable("ALLSKY_HOME", "/home/allsky")
moondial_file = "moondial.png"
moondial_filepath = ALLSKYHOME + "/config/overlay/images/" + moondial_file

ALLSKY_TMP = allsky_shared.ALLSKY_TMP


MinuteValue = Union[int, float, str, datetime]
BGRA = Tuple[int, int, int, int]

MINUTES_PER_DAY = 24 * 60


def rgb_to_bgra(color: str, alpha: int = 255) -> BGRA:
	"""Convert a colour picker's comma-separated RGB value to OpenCV BGRA."""
	r, g, b = (int(value.strip()) for value in color.split(","))
	return (b, g, r, alpha)


# ============================================================================
# TIME HELPERS
# ============================================================================

def parse_datetime(value: MinuteValue, default_date: Optional[datetime] = None) -> datetime:
	"""Convert a full timestamp or legacy time value to local time."""
	if isinstance(value, datetime):
		return value.astimezone().replace(tzinfo=None) if value.tzinfo else value

	if isinstance(value, int):
		if value >= 1_000_000_000:
			timestamp = value / 1000.0 if value >= 1_000_000_000_000 else value
			return datetime.fromtimestamp(timestamp)
		raise ValueError(f"Integer time value is not a timestamp: {value!r}")

	if isinstance(value, float):
		if value < 1e9:
			raise ValueError(f"Numeric time value is not a timestamp: {value!r}")
		timestamp = value / 1000.0 if value >= 1e12 else value
		return datetime.fromtimestamp(timestamp)

	if not isinstance(value, str):
		raise TypeError(f"Unsupported time value: {value!r}")

	text = value.strip()

	# Allow numeric strings from upstream variables, e.g. "1786303009.481945".
	try:
		numeric = float(text)
		if numeric < 1e9:
			raise ValueError
		timestamp = numeric / 1000.0 if numeric >= 1e12 else numeric
		return datetime.fromtimestamp(timestamp)
	except ValueError:
		pass

	normalized = text.replace("/", "-")
	try:
		parsed = datetime.fromisoformat(normalized.replace("Z", "+00:00"))
		return parsed.astimezone().replace(tzinfo=None) if parsed.tzinfo else parsed
	except ValueError:
		pass

	if default_date is None:
		default_date = datetime.now()

	try:
		parsed_time = datetime.strptime(text, "%H:%M")
	except ValueError as error:
		raise ValueError(f"Expected full date-time or HH:MM value, got: {value!r}") from error

	return default_date.replace(
		hour=parsed_time.hour,
		minute=parsed_time.minute,
		second=0,
		microsecond=0,
	)

def parse_time(value: MinuteValue) -> int:
	"""Convert a full timestamp or legacy time value into minutes since midnight."""
	if isinstance(value, int) and value < 1_000_000_000:
		return value % MINUTES_PER_DAY

	dt = parse_datetime(value)
	return dt.hour * 60 + dt.minute

def split_time_range(start_minute: int, end_minute: int) -> List[Tuple[int, int]]:
	"""Split a HH:MM range into one or two display-safe intervals."""
	start = start_minute % MINUTES_PER_DAY
	end = end_minute % MINUTES_PER_DAY

	if start == end:
		return []

	if end > start:
		return [(start, end)]

	return [(start, MINUTES_PER_DAY), (0, end)]

def calculate_twilight_times(latitude: float, longitude: float, date: MinuteValue) -> Dict[str, int]:
	"""Calculate twilight times using PyEphem for a given location and date."""
	calculation_date = parse_datetime(date)
	observer = ephem.Observer()
	observer.lat = str(latitude)
	observer.lon = str(longitude)
	observer.date = calculation_date.replace(hour=0, minute=0, second=0, microsecond=0)
	
	sun = ephem.Sun(observer)
	
	# Calculate twilight times
	observer.horizon = '0'  # Sunrise/sunset
	sunrise = observer.next_rising(sun)
	sunset = observer.next_setting(sun)
	
	observer.horizon = '-6'  # Civil twilight
	civil_dawn = observer.next_rising(sun)
	civil_dusk = observer.next_setting(sun)
	
	observer.horizon = '-12'  # Nautical twilight
	nautical_dawn = observer.next_rising(sun)
	nautical_dusk = observer.next_setting(sun)
	
	observer.horizon = '-18'  # Astronomical twilight
	astronomical_dawn = observer.next_rising(sun)
	astronomical_dusk = observer.next_setting(sun)
	
	# Convert ephem UTC dates to local clock minutes.
	def ephem_to_minutes(ephem_date: ephem.Date) -> int:
		dt = ephem.localtime(ephem_date)
		return int((dt.hour * 60 + dt.minute) % MINUTES_PER_DAY)
	
	return {
		'sunrise': ephem_to_minutes(sunrise),
		'sunset': ephem_to_minutes(sunset),
		'civil_dawn': ephem_to_minutes(civil_dawn),
		'civil_dusk': ephem_to_minutes(civil_dusk),
		'nautical_dawn': ephem_to_minutes(nautical_dawn),
		'nautical_dusk': ephem_to_minutes(nautical_dusk),
		'astronomical_dawn': ephem_to_minutes(astronomical_dawn),
		'astronomical_dusk': ephem_to_minutes(astronomical_dusk),
	}

# ============================================================================
# DISPLAY MODEL CLASSES
# ============================================================================

@dataclass(frozen=True)
class Segment:
	"""A time segment on a ring."""
	start_minute: int
	end_minute: int
	colour: BGRA
	name: str = "segment"


@dataclass
class Ring:
	"""A drawable circular timeline ring."""
	name: str
	radius: int
	thickness: int
	segments: List[Segment] = field(default_factory=list)
	enabled: bool = True

	@property
	def inner_radius(self) -> int:
		return self.radius - self.thickness // 2

	@property
	def outer_radius(self) -> int:
		return self.radius + self.thickness // 2


@dataclass
class HourTicks:
	"""Hour tick marks around the chart."""
	name: str = "hour_ticks"
	radius: int = 475
	major_length: int = 16
	minor_length: int = 8
	major_thickness: int = 8
	minor_thickness: int = 6
	major_colour: BGRA = (255, 255, 255, 255)
	minor_colour: BGRA = (255, 255, 255, 220) #(190, 190, 190, 210)
	enabled: bool = True


@dataclass
class HourLabels:
	"""Labels for 0, 6, 12, and 18 hours."""
	name: str = "hour_labels"
	radius: int = 510
	padding: int = 5
	font_scale: float = 2
	thickness: int = 3
	colour: BGRA = (255, 255, 255, 255)
	texts: Tuple[str, str, str, str] = ("Midnight", "6A", "Noon", "6P")
	enabled: bool = True


@dataclass
class TimeIndicator:
	"""A radial bar drawn across rings."""
	name: str
	minute: int
	target_rings: List[str]
	colour: BGRA = (255, 255, 255, 255)
	thickness: int = 12
	end_padding: int = 4  #0
	enabled: bool = True


@dataclass
class MoonPhase:
	"""Lit/shadowed moon disk."""
	name: str = "moon_phase"
	illumination_pct: float = 0.0
	waxing: bool = True
	padding: int = 10
	lit_colour: BGRA = (255, 255, 255, 230)
	shadow_colour: BGRA = (71, 71, 56, 210)
	enabled: bool = True


@dataclass
class IlluminationLabel:
	"""Illumination percentage text."""
	name: str = "illumination_label"
	illumination_pct: float = 0.0
	font_scale: float = 1.2
	thickness: int = 3
	colour: BGRA = (0, 0, 220, 255)  # dark red
	y_position: int = 260
	enabled: bool = True

Drawable = Union[Ring, HourTicks, HourLabels, TimeIndicator, MoonPhase, IlluminationLabel]

@dataclass
class RenderConfig:
	"""Renderer configuration."""
	canvas_size: int = 1000
	midnight_position: str = "bottom"
	supersample: int = 3
	layer_order: List[str] = field(default_factory=lambda: [
		"sky", "moon_phase", "moon", "hour_ticks", "hour_labels", "current_time", "illumination_label"
	])

	def validate(self) -> None:
		if self.canvas_size <= 0:
			raise ValueError("canvas_size must be positive")
		if self.supersample < 1:
			raise ValueError("supersample must be at least 1")
		if self.midnight_position not in {"top", "bottom"}:
			raise ValueError("midnight_position must be 'top' or 'bottom'")


@dataclass
class DisplayModel:
	"""Generic display model consumed by the renderer."""
	layers: Dict[str, Drawable]
	config: RenderConfig


@dataclass(frozen=True)
class Theme:
	"""Default BGRA colours."""
	night: 					BGRA = (84, 18, 19, 255) #(92, 49, 50, 255) #(35, 30, 22, 210)
	astronomical_twilight:  BGRA = (105, 85, 70, 240)
	nautical_twilight:      BGRA = (155, 125, 95, 250)
	civil_twilight:         BGRA = (190, 150, 125, 250)
	sky_day: 				BGRA = (255, 175, 70, 255)
	sun_day: 				BGRA = (45, 220, 255, 255)
	moon_above: 			BGRA = (235, 235, 235, 250)
	marker: 				BGRA = (255, 255, 255, 255)


@dataclass(frozen=True)
class AstronomyTimes:
	"""Astronomy event times supplied by the AllSky data source."""
	sunrise: MinuteValue
	sunset: MinuteValue    
	moonrise: MinuteValue
	moonset: MinuteValue
	current_time: MinuteValue


# ============================================================================
# RENDERER
# ============================================================================

class CircularTimelineRenderer:
	"""Render a circular timeline model to a transparent BGRA image."""

	def __init__(self, config: RenderConfig):
		config.validate()
		self.config = config
		self.scale = config.supersample
		self.size = config.canvas_size * self.scale
		self.cx = self.size // 2
		self.cy = self.size // 2

	def render(self, model: DisplayModel) -> np.ndarray:
		"""Render the supplied display model as a BGRA image."""
		self.cx = self.size // 2
		padding = 0
		for layer_name in model.config.layer_order:
			layer = model.layers.get(layer_name)
			if not isinstance(layer, HourLabels) or not layer.enabled:
				continue
			thickness = max(1, int(layer.thickness * self.scale))
			# Allow for the text stroke, anti-aliasing and offset shadow.
			margin = math.ceil(thickness / 2) + 2 * self.scale + 2
			for text, center in self._hour_label_positions(layer):
				size, _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_DUPLEX, layer.font_scale * self.scale, thickness)
				left = int(center[0] - size[0] / 2)
				padding = max(padding, margin - left, left + size[0] + margin + 1 - self.size)

		padding = math.ceil(padding / self.scale)
		width = self.config.canvas_size + 2 * padding
		self.cx += padding * self.scale
		canvas = np.zeros((self.size, width * self.scale, 4), dtype=np.uint8)

		for layer_name in model.config.layer_order:
			layer = model.layers.get(layer_name)
			if layer is None:
				continue

			if not getattr(layer, "enabled", True):
				continue

			if isinstance(layer, Ring):
				self._draw_ring(canvas, layer)
			elif isinstance(layer, HourTicks):
				self._draw_hour_ticks(canvas, layer)
			elif isinstance(layer, HourLabels):
				self._draw_hour_labels(canvas, layer)
			elif isinstance(layer, TimeIndicator):
				self._draw_time_indicator(canvas, layer, model.layers)
			elif isinstance(layer, MoonPhase):
				self._draw_moon_phase(canvas, layer, model.layers)
			elif isinstance(layer, IlluminationLabel):
				self._draw_illumination_label(canvas, layer)

		if self.scale > 1:
			canvas = cv2.resize(
				canvas,
				(width, self.config.canvas_size),
				interpolation=cv2.INTER_AREA,
			)

		return canvas

	def save_png(self, model: DisplayModel, output_path: Union[str, Path]) -> None:
		"""Render and save as PNG."""
		image = self.render(model)
		output_path = Path(output_path)
		output_path.parent.mkdir(parents=True, exist_ok=True)
		ok = cv2.imwrite(str(output_path), image)
		if not ok:
			raise OSError(f"Failed to write PNG: {output_path}")

	def minute_to_angle_degrees(self, minute: int) -> float:
		"""Map minute of day to image-space angle in degrees."""
		offset = -90 if self.config.midnight_position == "top" else 90
		return (minute / MINUTES_PER_DAY) * 360.0 + offset

	def polar_point(self, radius: int, minute: int) -> Tuple[int, int]:
		"""Convert polar (radius, minute) to cartesian (x, y)."""
		scaled_radius = radius * self.scale
		angle = math.radians(self.minute_to_angle_degrees(minute))
		x = self.cx + scaled_radius * math.cos(angle)
		y = self.cy + scaled_radius * math.sin(angle)
		return int(round(x)), int(round(y))

	def _draw_ring(self, canvas: np.ndarray, ring: Ring) -> None:
		"""Draw a ring with all its segments."""
		for segment in ring.segments:
			for start, end in split_time_range(segment.start_minute, segment.end_minute):
				self._draw_annular_sector(canvas, ring.inner_radius, ring.outer_radius, start, end, segment.colour)

	def _draw_annular_sector(
		self, canvas: np.ndarray, inner_radius: int, outer_radius: int,
		start_minute: int, end_minute: int, colour: BGRA,
	) -> None:
		"""Draw a filled arc sector between two radii."""
		if end_minute <= start_minute:
			return

		duration = end_minute - start_minute
		steps = max(8, int(duration / MINUTES_PER_DAY * 720))
		minutes = np.linspace(start_minute, end_minute, steps)

		outer_points = [self.polar_point(outer_radius, int(round(m)) % MINUTES_PER_DAY) for m in minutes]
		inner_points = [self.polar_point(inner_radius, int(round(m)) % MINUTES_PER_DAY) for m in minutes[::-1]]
		polygon = np.array(outer_points + inner_points, dtype=np.int32)

		cv2.fillPoly(canvas, [polygon], colour, lineType=cv2.LINE_AA)

	def _draw_hour_ticks(self, canvas: np.ndarray, ticks: HourTicks) -> None:
		"""Draw hour tick marks."""
		for hour in range(24):
			minute = hour * 60
			is_major = hour % 6 == 0
			length = ticks.major_length if is_major else ticks.minor_length
			thickness = ticks.major_thickness if is_major else ticks.minor_thickness
			colour = ticks.major_colour if is_major else ticks.minor_colour

			outer = self.polar_point(ticks.radius, minute)
			inner = self.polar_point(ticks.radius - length, minute)
			cv2.line(canvas, inner, outer, colour, thickness * self.scale, lineType=cv2.LINE_AA)

	def _draw_hour_labels(self, canvas: np.ndarray, labels: HourLabels) -> None:
		"""Draw hour labels at key positions.  Just outside of radius"""
		for text, pos in self._hour_label_positions(labels):
			self._draw_centered_text(canvas, text, pos, labels)

	def _hour_label_positions(self, labels: HourLabels) -> List[Tuple[str, Tuple[int, int]]]:
		font = cv2.FONT_HERSHEY_DUPLEX
		font_scale = labels.font_scale * self.scale
		thickness = max(1, int(labels.thickness * self.scale))
		positions = []

		for hour, text in zip((0, 6, 12, 18), labels.texts):
			minute = hour * 60
			size, _ = cv2.getTextSize(text, font, font_scale, thickness)
			angle = math.radians(self.minute_to_angle_degrees(minute))
			radial_extent = (
				abs(math.cos(angle)) * size[0] / 2
				+ abs(math.sin(angle)) * size[1] / 2
			)
			label_radius = labels.radius + (radial_extent / self.scale) + labels.padding
			pos = self.polar_point(label_radius, minute)
			positions.append((text, pos))
		return positions

	def _draw_centered_text(self, canvas: np.ndarray, text: str, center: Tuple[int, int], labels: HourLabels) -> None:
		"""Draw text centered at the given position."""
		font = cv2.FONT_HERSHEY_DUPLEX
		font_scale = labels.font_scale * self.scale
		thickness = max(1, int(labels.thickness * self.scale))
		size, baseline = cv2.getTextSize(text, font, font_scale, thickness)
		x = int(center[0] - size[0] / 2)
		y = int(center[1] + size[1] / 2)
		
		# Draw text with shadow for better readability
		shadow_offset = 2 * self.scale
		shadow_color = (0, 0, 0, 200)
		cv2.putText(canvas, text, (int(x + shadow_offset), int(y + shadow_offset)), font, font_scale, shadow_color, thickness, cv2.LINE_AA)
		
		# Draw main text
		cv2.putText(canvas, text, (x, y), font, font_scale, labels.colour, thickness, cv2.LINE_AA)

	def _draw_time_indicator(self, canvas: np.ndarray, indicator: TimeIndicator, layers: Dict[str, Drawable]) -> None:
		"""Draw time indicator with optional glow."""
		for ring_name in indicator.target_rings:
			ring = layers.get(ring_name)
			if not isinstance(ring, Ring) or not ring.enabled:
				continue

			start_radius = ring.inner_radius + indicator.end_padding
			end_radius = ring.outer_radius - indicator.end_padding
			p1 = self.polar_point(start_radius, indicator.minute)
			p2 = self.polar_point(end_radius, indicator.minute)
			
			# Draw main line on top
			cv2.line(canvas, p1, p2, indicator.colour, indicator.thickness * self.scale, lineType=cv2.LINE_AA)

	def _draw_moon_phase(self, canvas: np.ndarray, moon_phase: MoonPhase, layers: Dict[str, Drawable]) -> None:
		"""Draw the moon image and phase inside the sky ring's inner radius."""
		sky_ring = layers.get("sky")
		if not isinstance(sky_ring, Ring):
			return

		radius = int((sky_ring.inner_radius - moon_phase.padding) * self.scale)
		if radius <= 0:
			return

		center = (self.cx, self.cy)
		illumination = max(0.0, min(1.0, moon_phase.illumination_pct / 100.0))
		# Terminator ellipse half-width: 0 at quarter phase, full radius at new/full moon.
		terminator_width = int(round(radius * abs(2 * illumination - 1)))
		lit_start, lit_end = (-90, 90) if moon_phase.waxing else (90, 270)

		lit_mask = np.zeros(canvas.shape[:2], dtype=np.uint8)
		disk_mask = np.zeros_like(lit_mask)
		cv2.circle(disk_mask, center, radius, 255, -1)
		cv2.ellipse(lit_mask, center, (radius, radius), 0, lit_start, lit_end, 255, -1)
		cv2.ellipse(lit_mask, center, (terminator_width, radius), 0, 0, 360, 255 if illumination >= 0.5 else 0, -1)

		shadow_mask = cv2.bitwise_and(disk_mask, cv2.bitwise_not(lit_mask))

		module_dir = Path(__file__).resolve().parent
		image_path = module_dir / "moduledata" / "data" / "allsky_moondial" / "images" / "moon.png"
		if not image_path.is_file():
			image_path = module_dir / "allsky_moondial" / "images" / "moon.png"
		if not image_path.is_file():
			image_path = module_dir / "images" / "moon.png"
		image = cv2.imread(str(image_path), cv2.IMREAD_UNCHANGED)
		if image is None:
			raise FileNotFoundError(f"Unable to read moon image: {image_path}")
		if image.ndim != 3 or image.shape[2] != 4:
			raise ValueError(f"Moon image must have an alpha channel: {image_path}")

		diameter = 2 * radius + 1
		image = cv2.resize(image, (diameter, diameter), interpolation=cv2.INTER_AREA)
		image[:, :, :3] = (image[:, :, :3].astype(np.uint16) * np.array(moon_phase.lit_colour[:3], dtype=np.uint16) // 255).astype(np.uint8)
		image[:, :, 3] = (image[:, :, 3].astype(np.uint16) * moon_phase.lit_colour[3] // 255).astype(np.uint8)
		left, top = self.cx - radius, self.cy - radius
		x0, y0 = max(0, left), max(0, top)
		x1, y1 = min(canvas.shape[1], left + diameter), min(canvas.shape[0], top + diameter)
		if x0 >= x1 or y0 >= y1:
			return
		image = image[y0 - top:y1 - top, x0 - left:x1 - left]
		shadow = shadow_mask[y0:y1, x0:x1] != 0
		shadow_alpha = moon_phase.shadow_colour[3]
		shadow_colour = np.array(moon_phase.shadow_colour[:3], dtype=np.uint16)
		image[:, :, :3][shadow] = (
			(image[:, :, :3][shadow].astype(np.uint16) * (255 - shadow_alpha) + shadow_colour * shadow_alpha + 127) // 255
		).astype(np.uint8)
		visible = (disk_mask[y0:y1, x0:x1] != 0) & (image[:, :, 3] != 0)
		canvas[y0:y1, x0:x1][visible] = image[visible]

	def _draw_illumination_label(self, canvas: np.ndarray, label: IlluminationLabel) -> None:
		"""Draw the illumination percentage, horizontally centered at a fixed y position."""
		text = f"{label.illumination_pct:.0f}%" # Format the illumination percentage with .0f = integer, .1f = one decimal place
		font = cv2.FONT_HERSHEY_DUPLEX
		font_scale = label.font_scale * self.scale
		thickness = max(1, int(label.thickness * self.scale))
		size, _ = cv2.getTextSize(text, font, font_scale, thickness)
		x = int(self.cx - size[0] / 2)
		y = int(label.y_position * self.scale + size[1] / 2)
		cv2.putText(canvas, text, (x, y), font, font_scale, label.colour, thickness, cv2.LINE_AA)


# ============================================================================
# MODEL BUILDER
# ============================================================================

def build_display_model(
	times: AstronomyTimes,
	*,
	midnight_position: str = "bottom",
	theme: Optional[Theme] = None,
	canvas_size: int = 300,
	illumination_pct: float = 0.0,
	waxing: bool = True,
	latitude: float,
	longitude: float,
	date: MinuteValue,
) -> DisplayModel:
	"""Build a display model, calculating twilight times for the observer."""
	theme = theme or Theme()

	twilight = calculate_twilight_times(latitude, longitude, date)
	
	# Parse required base event times from provided data source.
	sunrise = parse_time(times.sunrise)
	sunset = parse_time(times.sunset)
	civil_dawn = twilight["civil_dawn"]
	civil_dusk = twilight["civil_dusk"]
	nautical_dawn = twilight["nautical_dawn"]
	nautical_dusk = twilight["nautical_dusk"]
	astro_dawn = twilight["astronomical_dawn"]
	astro_dusk = twilight["astronomical_dusk"]
	current_time = parse_time(times.current_time)

	# Sky ring: broad background showing all twilight phases
	sky_ring = Ring(
		name="sky",
		radius=115,
		thickness=44,
		segments=[
			Segment(astro_dusk, astro_dawn, theme.night, "night"),
			Segment(astro_dawn, nautical_dawn, theme.astronomical_twilight, "astronomical_dawn"),
			Segment(nautical_dawn, civil_dawn, theme.nautical_twilight, "nautical_dawn"),
			Segment(civil_dawn, sunrise, theme.civil_twilight, "civil_dawn"),
			Segment(sunrise, sunset, theme.sky_day, "sky_day"),
			Segment(sunset, civil_dusk, theme.civil_twilight, "civil_dusk"),
			Segment(civil_dusk, nautical_dusk, theme.nautical_twilight, "nautical_dusk"),
			Segment(nautical_dusk, astro_dusk, theme.astronomical_twilight, "astronomical_dusk"),
		],
	)

	# Moon ring: grey only when above horizon
	moon_segments = []
	moon_segments.append(
		Segment(parse_time(times.moonrise), parse_time(times.moonset), theme.moon_above, "moon_above")
	)
	moon_ring = Ring(name="moon", radius=115, thickness=20, segments=moon_segments)
	hour_ticks = HourTicks(radius=134, major_length=8, minor_length=4, major_thickness=7, minor_thickness=5)
	hour_labels = HourLabels(radius=145, padding=3, font_scale=1.5, thickness=2)
	indicator = TimeIndicator(name="current_time", minute=current_time, target_rings=["sky"], colour=theme.marker, thickness=7)
	moon_phase = MoonPhase(illumination_pct=illumination_pct, waxing=waxing)
	illumination_label = IlluminationLabel(illumination_pct=illumination_pct)

	config = RenderConfig(canvas_size=canvas_size, midnight_position=midnight_position, layer_order=[
		"sky", "moon_phase", "moon", "hour_ticks", "hour_labels", "current_time", "illumination_label"
	])

	return DisplayModel(
		layers={"sky": sky_ring, "moon_phase": moon_phase, "moon": moon_ring, "hour_ticks": hour_ticks, "hour_labels": hour_labels, "current_time": indicator, "illumination_label": illumination_label},
		config=config,
	)


# ============================================================================
# ALLSKY MODULE
# ============================================================================

class ALLSKYMOONDIAL(ALLSKYMODULEBASE):
	"""AllSky Moon Dial Module."""

	meta_data = {
		"name": "Moon Dial",
		"description": "Generates an image of a moondial for use in overlays.  This is a 24-hour circular dial showing night/day and when the moon is visible in the sky with a visual representation of the current moon phase in the center.",
		"module": "allsky_moondial",
		"version": "v1.0.0",
		"group": "Overlay",
		"events": ["periodic"],
		"enabled": "false",
		"experimental": "false",
		"testable": "true",
		"centersettings": "false",
		"extradatafilename": "allsky_moondial.json",
		"extradata": {
			"values": {
				"MOONDIAL_SUNRISE": {
					"name": "${MOONDIAL_SUNRISE}",
					"format": "",
					"sample": "YYYY/MM/DD 06:12:34",
					"group": "Moon Dial",
					"description": "Time of displayed sunrise.",
					"type": "string"
				},
				"MOONDIAL_SUNSET": {
					"name": "${MOONDIAL_SUNSET}",
					"format": "",
					"sample": "YYYY/MM/DD 18:45:12",
					"group": "Moon Dial",
					"description": "Time of displayed sunset.",
					"type": "string"
				},
				"MOONDIAL_MOONRISE": {
					"name": "${MOONDIAL_MOONRISE}",
					"format": "",
					"sample": "YYYY/MM/DD 20:15:45",
					"group": "Moon Dial",
					"description": "Time of displayed moonrise.",
					"type": "string"
				},
				"MOONDIAL_MOONSET": {
					"name": "${MOONDIAL_MOONSET}",
					"format": "",
					"sample": "YYYY/MM/DD 07:05:30",
					"group": "Moon Dial",
					"description": "Time of displayed moonset.",
					"type": "string"
				}
			}
		},

		"arguments": {
			"midnight_position": "top",
			"dial_labels": "Midnight 6A Noon 6P",
			"custom_labels": "00,06,12,18",
			"dial_labels_color": "255,255,255",
			"show_moon_illumination": "true",
			"sweep_color": "255,255,255",
			"observer_elevation": "0",
			"img_update_interval": "15",
			"update_thumb": "false",

			"day_color": "84,169,247",
			"night_color": "1,0,78",
			"civil_color": "127,143,169",
			"nautical_color": "71,101,132",
			"astronomical_color": "53,71,96",
			"moon_segment_color": "235,235,235",
			"illumination_pct_color": "108,199,68",
			"moon_tint": "255,252,204"

		},

		"argumentdetails": {
			"midnight_position": {
				"required": "false",
				"description": "Midnight Position",
				"help": "Position of midnight on the circle. top at night will have noon at the top after sunrise and midnight at the top after sunset.",
				"layout" : {
					"row": "Hour_Labels",
					"title": "Time Indicators",
					"width": 4
				},
				"type": {"fieldtype": "select", "values": "top,bottom,top at night"}
			},
			"dial_labels": {
				"required": "false",
				"description": "Dial Label Style",
				"help": "Style for the labels on the moondial",
			"layout" : {
					"row": "Hour_Labels",
					"title": "",
					"width": 4
				},	
				"type": {
					"fieldtype": "select",
					"values": "Midnight 6A Noon 6P, 00 06 12 18,Custom"
				}
			},
			"custom_labels": {
				"required": "false",
				"description": "00,06,12,18 Labels",
				"help": "Comma separated custom labels for the 00,06,12,18 hour positions",
				"layout" : {
					"row": "Hour_Labels",
					"title": " ",
					"width": 4
				},	
				"filters": {
					"filter": "dial_labels",
					"filtertype": "show",
					"values": [
						"Custom"
					]
				}
			},

			"dial_labels_color": {
				"required": "false",
				"description": "Dial Labels",
				"help": "Color for the dial labels (Default: #FFFFFF)",
				"layout" : {
					"row": "Colors_1",
					"title": " ",
					"width": 4
				},
				"type": {"fieldtype": "colour"}
			},	
			"sweep_color": {
				"required": "false",
				"description": "Time Indicator",
				"help": "Color for the time sweeper hand (Default: #FFFFFF)",
				"layout" : {
					"row": "Colors_1",
					"title": "Colors",
					"width": 4
				},				
				"type": {"fieldtype": "colour"}
			},

			"html_break_1": {
				"source": "local",
					"html": "<HR>",
				"type": {
					"fieldtype": "html"
				}
			},
			"moon_tint": {
				"required": "false",
				"description": "Moon Tint",
				"help": "Tint color for illuminated portion of moon image (Default: #FFFCCC)",
				"layout" : {
					"row": "moon_img",
					"title": "Center Moon Image",
					"width": 4
				},		
				"type": {"fieldtype": "colour"}
			},
			"show_moon_illumination": {
				"required": "false",
				"description": "Illumination %",
				"help": "Display moon illumination % text on image",
				"layout" : {
					"row": "moon_img",
					"title": " ",
					"width": 4
				},	
				"type": {"fieldtype": "checkbox"}
			},
			"illumination_pct_color": {
				"required": "false",
				"description": "Illumination %",
				"help": "Color for moon illumination % text (Default: #6CC744)",
				"layout" : {
					"row": "moon_img",
					"title": " ",
					"width": 4
				},	
				"type": {"fieldtype": "colour"},
				"filters": {
					"filter": "show_moon_illumination",
					"filtertype": "show",
					"values": [
						"true"
					]
				}
			},


			"html_break_2": {
				"source": "local",
					"html": "<HR>",
				"type": {
					"fieldtype": "html"
				}
			},
			"day_color": {
				"required": "false",
				"description": "Day",
				"help": "Color for the day segment (Default: #54A9F7)",
				"layout" : {
					"row": "dial_colors",
					"title": "Dial Colors",
					"width": 2
				},	
				"type": {"fieldtype": "colour"}
			},
			"civil_color": {
				"required": "false",
				"description": "Civil",
				"help": "Color for civil twilight segment (Default: #7F8FA9)",
				"layout" : {
					"row": "dial_colors",
					"title": "",
					"width": 2
				},	
				"type": {"fieldtype": "colour"}
			},
			"nautical_color": {
				"required": "false",
				"description": "Nautical",
				"help": "Color for nautical twilight segment (Default: #476584)",
				"layout" : {
					"row": "dial_colors",
					"title": "",
					"width": 2
				},	
				"type": {"fieldtype": "colour"}
			},
			"astronomical_color": {
				"required": "false",
				"description": "Astro.",
				"help": "Color for astronomical twilight segment (Default: #354760)",
				"layout" : {
					"row": "dial_colors",
					"title": "",
					"width": 2
				},	
				"type": {"fieldtype": "colour"}
			},
			"night_color": {
				"required": "false",
				"description": "Night",
				"help": "Color for night segment (Default: #01004E)",
				"layout" : {
					"row": "dial_colors",
					"title": "",
					"width": 2
				},	
				"type": {"fieldtype": "colour"}
			},
			"moon_segment_color": {
				"required": "false",
				"description": "Moon Up",
				"help": "The segment showing when the moon is visible (Default: #EBEBEB)",
				"layout" : {
					"row": "dial_colors",
					"title": "",
					"width": 2
				},	

				"type": {"fieldtype": "colour"}
			},

			"html_img_preview": {
				"source": "local",
				"html": "<HR><h5 style=\"text-align: center; font-weight: bold;\">After updating settings, run [Test Module], then refresh the preview image.</h5><div style=\"position: relative; display: block; width: 75%; max-width: 300px; margin: 0 auto;\"> <img src=\"overlay/images/moondial.png\" alt=\"Preview unavailable. Test the module to create it.\" style=\"display: block; width: 80%; height: auto;\"> <button type=\"button\" title=\"Refresh preview\" aria-label=\"Refresh moon dial preview\" style=\"position: absolute; right: 6px; bottom: 6px;\" onclick=\"this.previousElementSibling.src = 'overlay/images/moondial.png?refresh=' + Date.now()\"> Refresh</button></div>",
				"type": {
					"fieldtype": "html"
				}
			},


			"observer_elevation": {
				"required": "false",
				"description": "Observer Elevation",
				"help": "Elevation for observer location (in meters)",
				"tab":"Adv Settings",

				"type": {"fieldtype": "spinner", "min": -100, "max": 10000, "step": 1}
			},
			"img_update_interval": {
				"required": "false",
				"description": "Image Update Interval",
				"help": "Interval in minutes to update the moondial image",
				"tab":"Adv Settings",
				"type": {"fieldtype": "spinner", "min": 1, "max": 60, "step": 1}
			},

			"update_thumb": {
				"required": "false",
				"description": "Update thumbnail with [Test Module] action",
				"help": "Enable or disable updating the moondial thumbnail",
				"tab":"Adv Settings",
				"type": {"fieldtype": "checkbox"}
			}
		},
		"changelog": {"v1.0.0": [{"author": "Kentner Cottingham", "changes": "Initial Release"}]}
	}


	def _save_extra_data(
		self,
		sunrise_value: MinuteValue,
		sunset_value: MinuteValue,
		moonrise_value: MinuteValue,
		moonset_value: MinuteValue,
	) -> bool:
		'''Publish Moondial variables to .json file.'''
		try:
			extradata = {
				"MOONDIAL_SUNRISE": str(sunrise_value) if sunrise_value else "",
				"MOONDIAL_SUNSET": str(sunset_value) if sunset_value else "",
				"MOONDIAL_MOONRISE": str(moonrise_value) if moonrise_value else "",
				"MOONDIAL_MOONSET": str(moonset_value) if moonset_value else "",
			}

			allsky_shared.save_extra_data(
				self.meta_data['extradatafilename'],
				extradata,
				self.meta_data['module'],
				self.meta_data['extradata'],
				event=self.event
			)
			return True
		except Exception as e:
			allsky_shared.log(0, f"ERROR: Moondial Module - Failed to save extra data: {e}")
			if self.debugmode: print(f"DEBUG: Moondial Module - Failed to save extra data: {e}")
			return False
	
	def _check_img_update_interval(self, update_interval: int) -> bool:
		"""Check if the image should be updated based on the last update time and the configured interval."""
		try:
			if not os.path.exists(moondial_filepath):
				return True  # No previous update, so we should update now

			last_update_time = os.path.getmtime(moondial_filepath)
			elapsed_minutes = (datetime.now() - datetime.fromtimestamp(last_update_time)).total_seconds() / 60
			return elapsed_minutes >= update_interval
		
		except Exception as e:
			allsky_shared.log(0, f"ERROR: Moondial Module - Failed to check image save interval: {e}")
			if self.debugmode: print(f"DEBUG: Moondial Module - Failed to check image save interval: {e}")
			return True  # Default to updating if there's an error

	def _set_permissions_to_allskyowner(self, path: Path, flag) -> None:
		"""Set file permissions, with debug logging.

		Args:
			path (Path): Path to the file
			flag (str): "file" or "dir" to determine permissions.
				When "dir" is used, ownership is applied recursively, directories are set to 775,
				and files are set to 664.
		"""
		mode = 0o664 if flag == "file" else 0o775
		
		user = allsky_shared.get_environment_variable("ALLSKY_OWNER")
		uid = pwd.getpwnam(user).pw_uid
		gid = pwd.getpwnam(user).pw_gid

		try:
			if flag == "dir":
				subprocess.run(["sudo", "-n", "chown", "-R", f"{uid}:{gid}", str(path)], check=True)
				subprocess.run(["sudo", "-n", "find", str(path), "-type", "d", "-exec", "chmod", "775", "{}", "+"], check=True)
				subprocess.run(["sudo", "-n", "find", str(path), "-type", "f", "-exec", "chmod", "664", "{}", "+"], check=True)
			else:
				subprocess.run(["sudo", "-n", "chown", f"{uid}:{gid}", str(path)], check=True)
				subprocess.run(["sudo", "-n", "chmod", f"{mode:o}", str(path)], check=True)
			
			allsky_shared.log(4, f"DEBUG: Set permissions for {path} to {oct(mode)} and ownership to {user}")
		except Exception as e:
			allsky_shared.log(0, f"ERROR: Failed to set permissions for {path}: {e}")


	def run(self):
		"""Main module execution."""
		try:
			midnight_pos = self.get_param("midnight_position", "bottom", str, False)
			dial_labels = self.get_param("dial_labels", "Midnight 6A Noon 6P", str, True)

			custom_labels = self.get_param("custom_labels", "00,06,12,18", str, False)

			show_moon_illumination = self.get_param("show_moon_illumination", "true", str, False).lower() == "true"
			
			update_interval = self.get_param("img_update_interval", 60, int, False)

			update_thumb = self.get_param("update_thumb", "true", str, False).lower() == "true"

			elevation = self.get_param("observer_elevation", 0, int, False)

			latitude = allsky_shared.convert_lat_lon(allsky_shared.getSetting('latitude'))
			longitude = allsky_shared.convert_lat_lon(allsky_shared.getSetting('longitude'))
			print(f"Using observer location: Latitude {latitude}, Longitude {longitude}")
			now = datetime.now()

			sweep_color = self.get_param("sweep_color", "255,255,255", str, False)
			dial_labels_color = self.get_param("dial_labels_color", "255,255,255", str, False)
			day_color = self.get_param("day_color", "70,175,255", str, False)
			night_color = self.get_param("night_color", "19,18,84", str, False)
			civil_color = self.get_param("civil_color", "125,150,190", str, False)
			nautical_color = self.get_param("nautical_color", "95,125,155", str, False)
			astronomical_color = self.get_param("astronomical_color", "70,85,105", str, False)
			moon_segment_color = self.get_param("moon_segment_color", "235,235,235", str, False)
			moon_tint = self.get_param("moon_tint", "255,252,204", str, False)
			illumination_pct_color = self.get_param("illumination_pct_color", "220,0,0", str, False)
			
			print(f"Starting Moondial module run...")

			current_time_value = datetime.now()

			if not self._check_img_update_interval(update_interval) and not self.debugmode:
					# only runs if the image update interval has not been reached and debug mode is off (eg not using test button)
				print(f"Moondial image was updated less than {update_interval} minutes ago. Skipping update.")
				return  # Skip the rest of the run if the image doesn't need updating

			print(f"Moondial image last updated more than {update_interval} minutes ago. Proceeding with update.")

			solar_noon_value = None
			lunar_noon_value = None

			# set ephem observer to current time and location
			observer = ephem.Observer()
			observer.lat = str(latitude)
			observer.lon = str(longitude)
			observer.elevation = elevation
			observation_date = ephem.now()
			observer.date = observation_date
			print("Observer date set to: ", observer.date)
			sun = ephem.Sun()
			moon = ephem.Moon()
			sun.compute(observer)
			moon.compute(observer)
			sun_altitude = float(sun.alt)
			moon_altitude = float(moon.alt)
			moon_phase = float(moon.phase)

			# Waxing if illumination is still increasing a few hours from now.
			future_observer = ephem.Observer()
			future_observer.lat = str(latitude)
			future_observer.lon = str(longitude)
			future_observer.date = observation_date + ephem.hour * 4
			future_moon = ephem.Moon()
			future_moon.compute(future_observer)
			waxing = float(future_moon.phase) > moon_phase

			print("Calculating Sun and Moon rise/set times...")

			prior_sunrise = ephem.localtime(observer.previous_rising(sun))
			prior_sunset = ephem.localtime(observer.previous_setting(sun))
			next_sunrise = ephem.localtime(observer.next_rising(sun))
			next_sunset = ephem.localtime(observer.next_setting(sun))

			prior_moonrise = ephem.localtime(observer.previous_rising(moon))
			prior_moonset = ephem.localtime(observer.previous_setting(moon))
			next_moonrise = ephem.localtime(observer.next_rising(moon))
			next_moonset = ephem.localtime(observer.next_setting(moon))

			illumination_pct = moon_phase
			print(f"Moon Illumination: {illumination_pct:.2f}%")

			print("Sun altitude: ", sun_altitude, " radians, ", math.degrees(sun_altitude), " degrees")

			if sun_altitude < 0:
				# it's night so set sun times relative to night
				
				sunset_value = prior_sunset
				sunrise_value = next_sunrise
				illumination_pct = moon_phase

				if midnight_pos == "top at night": midnight_pos = "top"
			else:
				# it's day so set sun times relative to day
				illumination_pct = moon_phase
				sunrise_value = prior_sunrise
				sunset_value = next_sunset

				if midnight_pos == "top at night": midnight_pos = "bottom"

			# goal is to show the moon relative to the current night (when night) so the moon ring doesnt change position during the night
			if moon_altitude > 0:
				# moon is up
				moonrise_value = prior_moonrise
				moonset_value = next_moonset
			elif moon_altitude <= 0 and sun_altitude < 0 and next_moonrise < sunrise_value:
				# moon is down and sun is down, but before moonrise that night, so use next moonrise and moonset
				moonrise_value = next_moonrise
				moonset_value = next_moonset
			elif moon_altitude <= 0 and sun_altitude < 0:
				# moon is down and sun is down, so keep the night's moon times
				moonrise_value = prior_moonrise
				moonset_value = prior_moonset
			else:
				# the moon is down and sun is up so set as next rise and set times
				# NOTE: this changes as soon as moon has set
				moonrise_value = next_moonrise
				moonset_value = next_moonset


			# print out the sunrise and sunset values for debugging
			print(f"Sunrise: {sunrise_value}, Sunset: {sunset_value}, Moonrise: {moonrise_value}, Moonset: {moonset_value}, Current Time: {current_time_value}")

			
			self._save_extra_data(sunrise_value, sunset_value, moonrise_value, moonset_value)
				

			config = RenderConfig(canvas_size=450, midnight_position=midnight_pos, supersample=3)

			event_times = AstronomyTimes(
				sunrise=sunrise_value,
				sunset=sunset_value,
				moonrise=moonrise_value,
				moonset=moonset_value,
				current_time=current_time_value,
			)

			display_model = build_display_model(
				event_times, 
				midnight_position=midnight_pos,
				theme=Theme(
					sky_day=rgb_to_bgra(day_color, Theme.sky_day[3]),
					night=rgb_to_bgra(night_color, Theme.night[3]),
					civil_twilight=rgb_to_bgra(civil_color, Theme.civil_twilight[3]),
					nautical_twilight=rgb_to_bgra(nautical_color, Theme.nautical_twilight[3]),
					astronomical_twilight=rgb_to_bgra(astronomical_color, Theme.astronomical_twilight[3]),
					moon_above=rgb_to_bgra(moon_segment_color, Theme.moon_above[3]),
				),
				canvas_size=450,
				illumination_pct=illumination_pct,
				waxing=waxing,
				latitude=latitude,
				longitude=longitude,
				date=now
			)
			display_model.config = config

			# Apply parameter overrides
			display_model.layers["moon"].enabled = True # show_moon
			display_model.layers["illumination_label"].enabled = show_moon_illumination
			
			label_style = " ".join(dial_labels.replace(",", " ").split())
			if label_style == "Midnight 6A Noon 6P":
				display_model.layers["hour_labels"].texts = ("Midnight", "6A", "Noon", "6P")
			elif label_style == "00 06 12 18":
				display_model.layers["hour_labels"].texts = ("00", "06", "12", "18")
			elif label_style == "Custom":
				custom_labels_list = [label.strip() for label in custom_labels.split(",")]
				display_model.layers["hour_labels"].texts = tuple(custom_labels_list)	
			else:
				raise ValueError(f"Unknown hour label style: {dial_labels!r}")
			
			display_model.layers["current_time"].colour = rgb_to_bgra(sweep_color)
			display_model.layers["hour_labels"].colour = rgb_to_bgra(dial_labels_color)
			moon_phase_layer = display_model.layers["moon_phase"]
			if not isinstance(moon_phase_layer, MoonPhase):
				raise TypeError("Expected a MoonPhase layer")
			moon_phase_layer.lit_colour = rgb_to_bgra(moon_tint, moon_phase_layer.lit_colour[3])
			illumination_layer = display_model.layers["illumination_label"]
			if not isinstance(illumination_layer, IlluminationLabel):
				raise TypeError("Expected an IlluminationLabel layer")
			illumination_layer.colour = rgb_to_bgra(illumination_pct_color)

			#tmp_path = f"{ALLSKY_TMP}/moondial.png"
			tmp_path = ALLSKYHOME + "/config/overlay/images/moondial_tmp.png"
			output_path = moondial_filepath

			renderer = CircularTimelineRenderer(config)
			renderer.save_png(display_model, tmp_path)
			# perform atomic save by using tmp_path and then renaming to output_path
			os.rename(tmp_path, output_path)

			#check for thumbnail and create if it doesn't exist
			thumbnail_path = ALLSKYHOME + "/config/overlay/imagethumbnails/moondial.png"

			if not os.path.exists(thumbnail_path) or (self.debugmode and update_thumb):
				from PIL import Image
				with Image.open(output_path) as img:
					img.thumbnail((128, 128))
					img.save(thumbnail_path)

			if self.debugmode: 
				# need to set the image permissions as debug mode creates as root
				self._set_permissions_to_allskyowner(output_path, "file")
				self._set_permissions_to_allskyowner(thumbnail_path, "file")
				#print(f"DEBUG: Moondial image saved to {output_path}")

			return f"Image saved to {output_path}"

		except Exception as e:
			return f"ERROR: {str(e)}"


def moondial(params, event):
	"""AllSky module entry point."""
	allsky_moondial = ALLSKYMOONDIAL(params, event)
	return allsky_moondial.run()


def moondial_cleanup():
	"""AllSky cleanup entry point."""
	moduleData = {
		"metaData": ALLSKYMOONDIAL.meta_data,
		"cleanup": {"files": {ALLSKYMOONDIAL.meta_data["extradatafilename"]}, "env": {}}
	}
	allsky_shared.cleanupModule(moduleData)
