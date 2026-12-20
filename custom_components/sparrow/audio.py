# SPDX-License-Identifier: GPL-3.0-only
"""Bounded conversion of HA-generated speech, no remote URL inputs."""
import asyncio
import math
import struct


def bell():
    samples = bytearray()
    for i in range(16000):
        hz, t = (880, i/16000) if i < 6080 else (660, (i-6080)/16000)
        value = math.sin(2*math.pi*hz*t)*math.exp(-7*t)*min(1, t*150)
        samples.extend(struct.pack("<h", round(12000*value)))
    return bytes(samples)


async def convert(data):
    if not 0 < len(data) <= 2097152:
        raise ValueError("请使用 2 MB 以内的语音")
    proc = await asyncio.create_subprocess_exec(
        "ffmpeg", "-loglevel", "error", "-protocol_whitelist", "pipe",
        "-i", "pipe:0", "-t", "8.1", "-ac", "1", "-ar", "16000", "-f", "s16le", "pipe:1",
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.DEVNULL,
    )
    try:
        async with asyncio.timeout(6):
            pcm, _ = await proc.communicate(data)
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
    if proc.returncode or not 0 < len(pcm) <= 256000:
        raise ValueError("请使用可解码且不超过 8 秒的语音")
    return pcm
