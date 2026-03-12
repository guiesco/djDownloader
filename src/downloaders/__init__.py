"""Sistema de download multi-source com fallback."""

from downloaders.base import BaseDownloader, DownloadResult
from downloaders.manager import DownloadManager
from downloaders.ytdlp_downloader import YTDLPDownloader
from downloaders.spotdl_downloader import SpotDLDownloader

__all__ = [
    "BaseDownloader",
    "DownloadResult",
    "DownloadManager",
    "YTDLPDownloader",
    "SpotDLDownloader",
]
