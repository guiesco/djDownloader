"""Setup configuration for DJ Playlist Automator."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding="utf-8")

setup(
    name="djdownloader",
    version="1.0.0",
    author="DJ Downloader Team",
    author_email="",
    description="Automated Spotify playlist downloader with BPM/Key analysis for DJs",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/djdownloader",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    py_modules=["cli"],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Multimedia :: Sound/Audio",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
    ],
    python_requires=">=3.10",
    install_requires=[
        "spotipy>=2.23.0",
        "yt-dlp>=2024.3.0",
        "spotdl==3.9.6; python_version >= '3.14'",
        "spotdl>=4.2.0; python_version < '3.14'",
        "librosa>=0.10.1",
        "numpy>=1.24.0",
        "scipy>=1.11.0",
        "soundfile>=0.12.1",
        "ffmpeg-python>=0.2.0",
        "mutagen>=1.47.0",
        "Pillow>=10.2.0",
        "click>=8.1.7",
        "rich>=13.7.0",
        "python-dotenv>=1.0.0",
        "pydantic>=2.5.0",
        "structlog>=24.1.0",
        "aiohttp>=3.9.0",
        "tenacity>=8.2.3",
    ],
    extras_require={
        "dev": [
            "pytest>=7.4.3",
            "pytest-cov>=4.1.0",
            "pytest-asyncio>=0.21.1",
            "pytest-mock>=3.12.0",
            "black>=23.12.1",
            "ruff>=0.1.9",
            "mypy>=1.8.0",
            "isort>=5.13.2",
        ],
        "advanced": [
            "essentia-tensorflow>=2.1b6.dev1034",
        ],
    },
    entry_points={
        "console_scripts": [
            "djdownloader=cli:main",
        ],
    },
    keywords="spotify playlist downloader dj bpm key camelot rekordbox serato",
)
