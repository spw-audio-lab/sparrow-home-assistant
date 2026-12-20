# SPDX-License-Identifier: GPL-3.0-only
"""A single entity follows the actual owner. Never start another input for speech."""
import asyncio
from datetime import timedelta

from homeassistant.components.media_player import (
    MediaPlayerEntity, MediaPlayerEntityFeature as Feature, MediaPlayerState,
)
from homeassistant.exceptions import HomeAssistantError

from . import DOMAIN, request
from .audio import bell, convert

SCAN_INTERVAL = timedelta(seconds=4)


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([Sparrow(entry)], True)


class Sparrow(MediaPlayerEntity):
    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, entry):
        self.entry = entry
        self._attr_unique_id = entry.unique_id
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.unique_id)},
            "name": entry.title, "manufacturer": "Sparrow", "model": "HomeMusic",
        }
        self._attr_supported_features = Feature(0)
        self._attr_available = False
        self.snapshot = {}

    async def read(self):
        return await request(self.hass, self.entry.data["host"], self.unique_id)

    async def async_update(self):
        try:
            data = await self.read()
        except HomeAssistantError:
            self._attr_available = False
            return
        self.snapshot = data
        self._attr_available = True
        self._attr_state = MediaPlayerState(data["state"])
        self._attr_source = data["source"] if data["source"] != "none" else None
        self._attr_volume_level = data["volume"]/100 if data["volume"] >= 0 else None
        features = Feature.VOLUME_SET if data["volume"] >= 0 else Feature(0)
        if data["source"] == "dlna":
            features |= Feature.STOP
            features |= Feature.PLAY if data["state"] == "paused" else Feature.PAUSE
        # Keep the TTS target discoverable when idle. Reject before synthesis.
        self._attr_supported_features = features | Feature.PLAY_MEDIA | Feature.MEDIA_ANNOUNCE
        self._attr_extra_state_attributes = {
            k: data.get(k) for k in ("sources", "can_mix", "queued", "mixed")
        }

    async def command(self, **args):
        data = await self.read()
        if data["source"] != self.snapshot.get("source"):
            raise HomeAssistantError("播放来源已切换，请稍后再试")
        await request(self.hass, self.entry.data["host"], self.unique_id,
                      json={"source": data["source"], **args})
        self.async_schedule_update_ha_state(True)

    async def async_set_volume_level(self, volume):
        await self.command(volume=round(volume * 100))

    async def async_media_pause(self):
        await self.command(action="pause")

    async def async_media_play(self):
        await self.command(action="play")

    async def async_media_stop(self):
        await self.command(action="stop")

    async def async_play_media(self, media_type, media_id, **kwargs):
        data = await self.read()
        if not data["can_mix"]:
            raise HomeAssistantError("请先使用 DLNA 通过 AUX 播放音乐")
        if media_id == "sparrow://bell":
            pcm = await self.hass.async_add_executor_job(bell)
        elif media_id.startswith("media-source://tts/"):
            from homeassistant.components import tts
            try:
                async with asyncio.timeout(12):
                    _, audio = await tts.async_get_media_source_audio(self.hass, media_id)
                    pcm = await convert(audio)
            except (OSError, ValueError, TimeoutError) as exc:
                raise HomeAssistantError("语音生成失败，请检查 ffmpeg 并缩短播报") from exc
        else:
            raise HomeAssistantError("仅支持 HA 语音播报和 sparrow://bell")
        latest = await self.read()
        if not latest["can_mix"] or latest["epoch"] != data["epoch"]:
            raise HomeAssistantError("播放已变化，取消本次播报")
        await request(self.hass, self.entry.data["host"],
                      path=f"/api/announcement?rate=16000&epoch={data['epoch']}",
                      data=pcm, headers={"Content-Type": "application/octet-stream"})
