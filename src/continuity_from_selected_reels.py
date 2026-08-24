"""
From selected continuity Timelines, output a continuity report
"""

from __future__ import annotations
import sys, dataclasses
from resolvecommon.session import resolve
from resolvecommon.itemtypes import ItemTypes
from resolvecommon.tracktypes import TrackTypes
from resolvecommon.versioning import PAT_REEL_NAME

import timecode

CONTINUTIY_TRACK_NAME = "Continuity"

@dataclasses.dataclass(frozen=True)
class TimelineContinuityInfo:
	"""Continuity info for a collection of scenes in a timeline"""
	
	reel_name: str
	scene_continuity_infos: list[SceneContinuityInfo]

	@property
	def timeline_duration(self) -> timecode.Timecode:
		
		return sum(s.scene_duration for s in self.scene_continuity_infos)
	
	@property
	def reel_number(self) -> int:
		
		return int(PAT_REEL_NAME.match(self.reel_name).group("reel_number"))
	
	@property
	def formatted_duration(self) -> str:
		
		return str(self.timeline_duration).lstrip("00:;")
	

@dataclasses.dataclass(frozen=True)
class SceneContinuityInfo:
	"""Continuity info for a particular scene"""
	
	scene: str
	description: str
	location: str
	time_of_day: str
	scene_duration: timecode.Timecode

	@property
	def formatted_duration(self) -> str:
		
		return str(self.scene_duration).lstrip("00:;")

pm = resolve.GetProjectManager()
project = pm.GetCurrentProject()
mp = project.GetMediaPool()

def continuity_for_timeline(timeline:object) -> TimelineContinuityInfo:
	"""For a given Timeline object, return its timeline continuity"""
	
#	print(timeline.GetName())

	video_track_count = timeline.GetTrackCount(TrackTypes.VIDEO)

	track_names = [timeline.GetTrackName(TrackTypes.VIDEO, t+1).lower() for t in range(video_track_count)]

	if not CONTINUTIY_TRACK_NAME.lower() in track_names:
		
		print("No continuity track found", file=sys.stderr)
		return
	
	continuity_track = track_names.index(CONTINUTIY_TRACK_NAME.lower()) + 1

	continuity_items = timeline.GetItemListInTrack(TrackTypes.VIDEO, continuity_track)

	continuity_infos = []

	for continuity_item in continuity_items:
		
		continuity_media_pool_item = continuity_item.GetMediaPoolItem()
		
		metadata = continuity_media_pool_item.GetMetadata()

		continuity_infos.append(
			SceneContinuityInfo(
				scene = metadata.get("Scene"),
				location = metadata.get("Location"),
				description = metadata.get("Description"),
				time_of_day = metadata.get("Day / Night"),
				scene_duration = timecode.Timecode(continuity_item.GetDuration()),
			)
		)
	
	return TimelineContinuityInfo(
		reel_name=timeline.GetName(),
		scene_continuity_infos = continuity_infos,
	)

selected_clips = mp.GetSelectedClips()

if not selected_clips:
	
	print("No timelines were selected.", file=sys.stderr)
	sys.exit(1)

selected_timelines = [c.GetTimeline() for c in selected_clips if ItemTypes.from_media_pool_item(c) is ItemTypes.TIMELINE]

if not selected_timelines:
	
	print("No timelines were selected.", file=sys.stderr)
	sys.exit(1)

timeline_continuities = []

for timeline in selected_timelines:
	
	timeline_continuities.append(continuity_for_timeline(timeline))

for timeline_continuity in sorted(timeline_continuities, key=lambda t: t.reel_number):

	print(timeline_continuity.reel_name, timeline_continuity.formatted_duration, sep="\t")

	for scene_continuity in timeline_continuity.scene_continuity_infos:
		
		print(
			f"Sc {scene_continuity.scene}",
			scene_continuity.formatted_duration,
			scene_continuity.description,
			scene_continuity.location,
			scene_continuity.time_of_day,
		sep="\t")

	print("")

print(f"Total runtime: {sum(t.timeline_duration for t in timeline_continuities)}")