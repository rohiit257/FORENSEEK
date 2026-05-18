import json
import subprocess

from models.schema import FileType, MediaAnalysisResult


async def analyze_video(file_path: str) -> MediaAnalysisResult:
    summary: dict = {}
    try:
        result = subprocess.run(
            [
                "ffprobe",
                "-v",
                "quiet",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                file_path,
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode == 0:
            data = json.loads(result.stdout)
            fmt = data.get("format", {})
            summary["duration"] = fmt.get("duration")
            summary["bitrate"] = fmt.get("bit_rate")
            summary["format_name"] = fmt.get("format_name")
            video_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "video"]
            audio_streams = [s for s in data.get("streams", []) if s.get("codec_type") == "audio"]
            if video_streams:
                v = video_streams[0]
                summary["video_codec"] = v.get("codec_name")
                summary["resolution"] = f"{v.get('width')}x{v.get('height')}"
                summary["fps"] = v.get("r_frame_rate")
            summary["audio_tracks"] = len(audio_streams)
            if audio_streams:
                summary["audio_codec"] = audio_streams[0].get("codec_name")
        else:
            summary["error"] = result.stderr or "ffprobe failed"
    except FileNotFoundError:
        summary["error"] = "ffprobe not installed"
    except Exception as e:
        summary["error"] = str(e)

    return MediaAnalysisResult(media_type=FileType.VIDEO, summary=summary)
