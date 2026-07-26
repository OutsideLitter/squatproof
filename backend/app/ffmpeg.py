from functools import lru_cache


@lru_cache(maxsize=1)
def ffmpeg_executable() -> str:
    """Return the FFmpeg binary bundled by imageio-ffmpeg."""
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as error:
        raise RuntimeError("找不到内置 FFmpeg，请重新安装 SquatProof。") from error

