"""
Fill continuity clips with scene metadata from a TSV of my own fancy makin'
"""

import sys, csv
from resolvecommon.session import resolve

KEYWORD_TEMPLATE:str = "Continuity"

if not len(sys.argv) > 1:
	
	import pathlib
	print(f"Usage: {pathlib.Path(__file__).name} scene_info.tsv", file=sys.stderr)
	sys.exit(1)

pm = resolve.GetProjectManager()
project = pm.GetCurrentProject()
pool = project.GetMediaPool()

clips = pool.GetSelectedClips()

with open(sys.argv[1], encoding="utf-8") as tsv_scene:
	
	for scene_info, clip in zip(csv.DictReader(tsv_scene, delimiter="\t"), (c for c in clips if KEYWORD_TEMPLATE not in c.GetMetadata("Keywords").split(","))):
		
		#print(scene_info.get("Scene"))

		clip.SetName("Sc " + scene_info.get("Scene","?") + " Continuity")

		metadata = {
			"Scene": scene_info.get("Scene","?"),
			"Location": scene_info.get("Location",""),
			"Description": scene_info.get("Short Description",""),
			"Comments": scene_info.get("Long Description",""),
			"Day / Night": scene_info.get("Time Of Day",""),
			"Shoot Day": scene_info.get("Year",""),
			"Shot Type": scene_info.get("Flashback",""),
			"Keywords": KEYWORD_TEMPLATE
		}

		clip.SetMetadata(metadata)
		
