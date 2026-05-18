from models.schema import FileType, MediaAnalysisResult


async def analyze_audio(file_path: str) -> MediaAnalysisResult:
    summary: dict = {}
    try:
        import librosa

        y, sr = librosa.load(file_path, sr=None, duration=30)
        duration = librosa.get_duration(y=y, sr=sr)
        summary["sample_rate"] = int(sr)
        summary["duration_seconds"] = float(duration)
        summary["channels"] = 1 if y.ndim == 1 else y.shape[0]
        summary["rms_energy"] = float(librosa.feature.rms(y=y).mean())
        summary["zero_crossing_rate"] = float(librosa.feature.zero_crossing_rate(y).mean())
    except Exception as e:
        summary["error"] = str(e)

    return MediaAnalysisResult(media_type=FileType.AUDIO, summary=summary)
