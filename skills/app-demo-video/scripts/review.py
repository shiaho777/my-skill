import argparse
import json
from pathlib import Path
import subprocess
import re
from render import ffmpeg_path

def review(args):
    tool = ffmpeg_path(args.ffmpeg)
    command = [tool, "-nostdin", "-hide_banner", "-nostats", "-xerror", "-progress", "pipe:1", "-i", args.video, "-map", "0:v:0", "-map", "0:a:0" if args.audio else "0:a:0?"]
    if args.audio:
        command.extend(["-af", "ebur128=peak=true:framelog=verbose"])
    result = subprocess.run(command + ["-f", "null", "-"], capture_output=True, text=True)
    if result.returncode:
        raise SystemExit(result.stderr[-1600:])
    progress = dict(line.split("=", 1) for line in result.stdout.splitlines() if "=" in line)
    report = {"frames":int(progress["frame"]), "seconds":int(progress["out_time_us"]) / 1000000}
    if args.audio:
        for key,pattern in [("lufs",r"I:\s+(-?[\d.]+) LUFS"),("peak_dbfs",r"Peak:\s+(-?[\d.]+) dBFS")]:
            matches = re.findall(pattern, result.stderr)
            if not matches:
                raise SystemExit("No measurable audio level")
            report[key] = float(matches[-1])
    print(json.dumps(report))
    if args.grid:
        data = json.loads(Path(args.grid).read_text())
        total = data["total"]
        if report["frames"] != total["frame"] or abs(report["seconds"] - total["seconds"]) > args.tolerance:
            raise SystemExit("Encoded duration or frame count differs from the cue sheet")
    if args.limit and report["seconds"] >= args.limit:
        raise SystemExit("Reached the exclusive duration limit")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    parser.add_argument("--audio", action="store_true")
    parser.add_argument("--ffmpeg")
    parser.add_argument("--limit", type=float)
    parser.add_argument("--grid")
    parser.add_argument("--tolerance", type=float, default=.08)
    review(parser.parse_args())
