# SPDX-License-Identifier: GPL-3.0-only
"""Local Sparrow dev API."""
import asyncio
import re

from aiohttp import ClientError
from homeassistant.const import Platform
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession

DOMAIN = "sparrow"
PLATFORMS = [Platform.MEDIA_PLAYER]


async def request(hass, host, expected=None, path="/api/home", **kwargs):
    try:
        async with asyncio.timeout(8):
            async with async_get_clientsession(hass).request(
                "POST" if kwargs else "GET", f"http://{host}{path}",
                allow_redirects=False, **kwargs
            ) as response:
                response.raise_for_status()
                data = await response.json()
        if not isinstance(data, dict):
            raise ValueError
        if path == "/api/home":
            if not re.fullmatch("[0-9a-f]{12}", str(data.get("id", ""))):
                raise ValueError
            if expected and data["id"] != expected:
                raise ValueError
            if not {"source", "state", "volume", "epoch", "can_mix"} <= data.keys():
                raise ValueError
        elif data.get("accepted") is not True:
            raise ValueError
        return data
    except (ClientError, TimeoutError, ValueError) as exc:
        raise HomeAssistantError("Sparrow 未响应或播放状态已改变") from exc


async def async_setup_entry(hass, entry):
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
