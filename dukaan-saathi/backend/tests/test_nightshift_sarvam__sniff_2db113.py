import pytest

from app.services.sarvam import _sniff


def test_sniff_wav():
    """Test that WAV files are detected correctly."""
    # WAV header: RIFF followed by file size and WAVE format
    audio_data = b"RIFF\x00\x00\x00\x00WAVE"
    assert _sniff(audio_data) == ("audio.wav", "audio/wav")


def test_sniff_webm():
    """Test that WebM files are detected correctly."""
    # WebM header: \x1aE\xdf\xa3 followed by other bytes
    audio_data = b"\x1aE\xdf\xa3\x00\x00\x00\x00"
    assert _sniff(audio_data) == ("audio.webm", "audio/webm")


def test_sniff_m4a():
    """Test that M4A files are detected correctly."""
    # M4A header: starts with 'ftyp' at byte 4
    audio_data = b"xxxxftyp"
    assert _sniff(audio_data) == ("audio.m4a", "audio/mp4")


def test_sniff_ogg():
    """Test that OGG files are detected correctly."""
    # OGG header: 'OggS' at the start
    audio_data = b"OggS\x00\x00\x00\x00\x00\x00\x00\x00"
    assert _sniff(audio_data) == ("audio.ogg", "audio/ogg")


def test_sniff_mp3():
    """Test that MP3 files are detected correctly."""
    # MP3 header: ID3 tag at the start
    audio_data = b"ID3\x03\x00\x00\x00\x00\x00"
    assert _sniff(audio_data) == ("audio.mp3", "audio/mpeg")


def test_sniff_mp3_lame():
    """Test that MP3 files with LAME header are detected correctly."""
    # MP3 header: starts with \xff\xfb or \xff\xf3
    audio_data = b"\xff\xfb\x00\x00\x00\x00"
    assert _sniff(audio_data) == ("audio.mp3", "audio/mpeg")


def test_sniff_default():
    """Test that unknown file types default to WAV."""
    # Unknown format should default to WAV
    audio_data = b"unknown\x00\x00\x00\x00"
    assert _sniff(audio_data) == ("audio.wav", "audio/wav")