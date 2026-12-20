# Sparrow HomeMusic

在 Home Assistant 中查看 Sparrow 当前的播放来源、播放状态和音量。在支持的播放场景下，可以让背景音乐短暂降低音量，播报门铃或语音，再恢复音乐。

**试用条件** · Home Assistant 2026.5.1 或更新版本，Sparrow 需使用已开放家庭控制接口的开发固件。Explore 1.0.5 暂不支持。只在可信的家庭局域网内使用，请勿将设备接口暴露到公网。无需安装 Music Assistant。

## 安装

[打开 Home Assistant 安装 Sparrow](https://my.home-assistant.io/redirect/hacs_repository/?owner=spw-audio-lab&repository=sparrow-home-assistant&category=integration)

1. 在浏览器中打开上方链接，选择自己的 Home Assistant，按提示添加仓库并下载。2026.11 起使用内置市场，较早版本需先安装 [HACS](https://www.hacs.xyz/docs/use/download/download/)。添加自定义仓库时可能需要登录 GitHub。
2. 按页面提示重启 Home Assistant（如需要），打开「设置 → 设备与服务」，在发现的 Sparrow 上点击「添加」。
3. 若未发现，点 [添加 Sparrow HomeMusic](https://my.home-assistant.io/redirect/config_flow_start/?domain=sparrow)，输入音箱的局域网 IPv4 地址，不带 http 或端口。已通过其他方式添加的播放器可继续使用。

链接打不开时，在「设置 → 市场 → 从链接添加」或「HACS → ⋮ → 自定义仓库」中填写下方地址，类型选择「集成」。

    https://github.com/spw-audio-lab/sparrow-home-assistant

离线安装可将发布附件 Sparrow-HA.zip 解压到 HA 配置目录，确认 configuration.yaml 旁有 custom_components/sparrow/manifest.json，再重启 HA。升级前请备份旧目录。

## 功能与限制

- 每台设备对应一个播放器。按当前音源显示可用的音量控制，DLNA 支持暂停、继续与停止。
- 短语音和门铃暂限 **DLNA 正在通过 AUX 播放** 且播放器属性 can_mix 为真。空闲或切换音源时不会强行开启播放。暂不支持任意音乐链接。
- 语音使用 HA 的 TTS 媒体源，需 HA 运行环境内提供 ffmpeg，最长 8 秒，最多 2 MiB。语音服务是否联网取决于所选的 TTS 提供方。

## 试听门铃

先调低音量并播放背景音乐。在「开发者工具 → 操作」中把实体 ID 替换成自己的播放器后运行。

```yaml
action: media_player.play_media
target:
  entity_id: media_player.sparrow
data:
  media_content_id: sparrow://bell
  media_content_type: music
```

## 无法连接

确认音箱与 HA 局域网互通，并检查固件是否支持家庭控制。自动发现依赖 mDNS，跨网段时请尝试手动添加。反馈问题时请提供 HA、集成和固件版本，并隐去设备标识、地址和凭据。

## English

Local media player integration for Sparrow HomeMusic. Requires compatible development firmware and Home Assistant 2026.5.1 or later. Use the install link above with Marketplace or HACS, then confirm discovery under Settings → Devices & services or enter the local IPv4 address. Announcements require active DLNA playback over AUX. Use on a trusted LAN only.

## 许可

本仓库的集成代码采用 [GPL-3.0-only](LICENSE)。Sparrow 固件、品牌名称和图标不在本代码许可范围内。
