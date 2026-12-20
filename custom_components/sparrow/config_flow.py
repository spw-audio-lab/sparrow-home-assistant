# SPDX-License-Identifier: GPL-3.0-only
from ipaddress import IPv4Address

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow
from homeassistant.exceptions import HomeAssistantError

from . import DOMAIN, request


class SparrowFlow(ConfigFlow, domain=DOMAIN):
    async def probe(self, addr):
        ip = IPv4Address(addr)
        if ip.is_multicast or ip.is_loopback or ip.is_unspecified or not ip.is_private:
            raise ValueError
        self.host = str(ip)
        info = await request(self.hass, self.host)
        return info

    async def identify(self, info):
        await self.async_set_unique_id(info["id"])
        self._abort_if_unique_id_configured(updates={"host": self.host})
        self.title = info.get("name") or "Sparrow"

    def finish(self):
        return self.async_create_entry(title=self.title, data={"host": self.host})

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input:
            try:
                info = await self.probe(user_input["host"].strip())
            except (ValueError, HomeAssistantError):
                errors["base"] = "cannot_connect"
            else:
                await self.identify(info)
                return self.finish()
        return self.async_show_form(step_id="user", errors=errors,
                                    data_schema=vol.Schema({vol.Required("host"): str}))

    async def async_step_zeroconf(self, discovery_info):
        try:
            info = await self.probe(discovery_info.host)
        except (ValueError, HomeAssistantError):
            return self.async_abort(reason="cannot_connect")
        await self.identify(info)
        self.context["title_placeholders"] = {"name": self.title}
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None):
        if user_input is not None:
            return self.finish()
        return self.async_show_form(step_id="confirm", data_schema=vol.Schema({}),
                                    description_placeholders={"name": self.title, "host": self.host})
