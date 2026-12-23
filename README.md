<div align="center">

<a href="https://github.com/Emirfs/hermes-face">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/header-light.svg" />
  <img src="assets/header-dark.svg" alt="Emir Furkan Sarı: AI agents, embedded AI, firmware and PCB design, wired to an OLED display with an animated face" width="100%" />
</picture>
</a>

[Website](https://www.emirfurkansari.com) &nbsp;·&nbsp; [LinkedIn](https://www.linkedin.com/in/emirfurkansar%C4%B1/) &nbsp;·&nbsp; [contact@emirfurkansari.com](mailto:contact@emirfurkansari.com)

</div>

I build tools for AI agents, and the hardware they end up talking to: STM32 firmware, RF bootloaders, ESP32 gadgets and the boards underneath.

The face up there is [hermes-face](https://github.com/Emirfs/hermes-face), my ESP32-S3 desk companion. It reacts to my agent, my music and whether I'm at my desk.

<img src="assets/divider.svg" alt="" width="100%" />

### Projects

<table>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/Emirfs/esp32-party-games"><img src="assets/projects/esp32-party-games.svg" alt="Animation: an ESP32 opens its own Wi-Fi, four phones join and flip to secret role cards" width="100%" /></a>

#### [ESP32 Party Games](https://github.com/Emirfs/esp32-party-games)
<sub>`C++` · `ESP32-S3` · <a href="https://emirfs.github.io/esp32-party-games/">Flash it from your browser</a></sub>

Party games with no app and no internet, on a $5 ESP32. Everyone joins the board's own Wi-Fi and plays in the phone browser.

</td>
<td width="50%" valign="top">

<a href="https://github.com/Emirfs/tern-plugins"><img src="assets/projects/tern-plugins.svg" alt="Animation: a git graph scrolling by next to a diff" width="100%" /></a>

#### [tern-plugins](https://github.com/Emirfs/tern-plugins)
<sub>`Luau` · `Tern` · `omp`</sub>

Plugins for the Tern terminal and the omp coding agent: usage limits across accounts, a git graph, Jira on the TODO board, UI mods.

</td>
</tr>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/Emirfs/ai-news-hub"><img src="assets/projects/neural-pulse.svg" alt="Animation: a heartbeat line above a ticker of AI news sources" width="100%" /></a>

#### [Neural Pulse](https://github.com/Emirfs/ai-news-hub)
<sub>`Astro` · `Python` · `MCP` · <a href="https://emirfs.github.io/ai-news-hub/">Live site</a></sub>

An AI newsroom that runs itself on GitHub Actions for $0 a month. Follows 26 official feeds and serves a JSON API and an MCP server.

</td>
<td width="50%" valign="top">

<a href="https://github.com/Emirfs/editbay"><img src="assets/projects/editbay.svg" alt="Animation: a comment on the timeline asks for a trim and the clip gets shorter" width="100%" /></a>

#### [editbay](https://github.com/Emirfs/editbay)
<sub>`TypeScript` · `Bun` · `Canvas`</sub>

A local video editor where your AI writes the edit as `episode.json` and you review it in the browser with time-stamped comments.

</td>
</tr>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/Emirfs/yes-i-am-working"><img src="assets/projects/yes-i-am-working.svg" alt="Animation: an IDE window wipes away to reveal a desert staircase and a d20 roll" width="100%" /></a>

#### [yes-i-am-working](https://github.com/Emirfs/yes-i-am-working)
<sub>`TypeScript` · `React` · `Electron`</sub>

Looks like an AI research workbench. It is a text adventure, with your local Codex, Claude Code or Antigravity CLI as game master.

</td>
<td width="50%" valign="top">

<a href="https://github.com/Emirfs/mobile-stm32-programmer"><img src="assets/projects/mobile-stm32-programmer.svg" alt="Animation: a phone flashes an STM32 page by page through an ST-LINK" width="100%" /></a>

#### [mobile-stm32-programmer](https://github.com/Emirfs/mobile-stm32-programmer)
<sub>`Kotlin` · `Android` · `SWD`</sub>

Flash an STM32 from an Android phone. Plug an ST-LINK into the phone over USB OTG; no PC, no BOOT0 jumper.

</td>
</tr>
<tr>
<td width="50%" valign="top">

<a href="https://github.com/Emirfs/mnemo"><img src="assets/projects/mnemo.svg" alt="Animation: a pixel clownfish swallows memory notes drifting towards it" width="100%" /></a>

#### [mnemo](https://github.com/Emirfs/mnemo)
<sub>`Python` · `MCP` · <a href="https://pypi.org/project/mnemofish/">PyPI</a></sub>

Memory for coding agents over a plain Markdown vault. New sessions start with the relevant notes already recalled.

</td>
<td width="50%" valign="top">

<a href="https://github.com/Emirfs/conclave"><img src="assets/projects/conclave.svg" alt="Animation: three AI agents on a canvas pass messages to each other" width="100%" /></a>

#### [conclave](https://github.com/Emirfs/conclave)
<sub>`Go` · `Wails` · `React Flow`</sub>

Claude Code, Codex and Antigravity as cards on one infinite canvas. Link two cards and they answer or review each other.

</td>
</tr>
</table>

**Also built:** [WID](https://github.com/Emirfs/WID) *(STM32 debug agents)* · [FirmwareUpdate_RF](https://github.com/Emirfs/FirmwareUpdate_RF) *(firmware updates over RF)* · [esp32-c6-n4-devkit](https://github.com/Emirfs/esp32-c6-n4-devkit) *(KiCad open hardware)* · [opus-5-5-playbook](https://github.com/Emirfs/opus-5-5-playbook) *(agent rules)*

<img src="assets/divider.svg" alt="" width="100%" />

### Tokens Burned

Which agent sent what to which model. Refreshes itself every 3 hours from [Tokscale](https://tokscale.ai/u/Emirfs).

<div align="center">
  <img src="assets/ai-usage.svg" alt="Total AI tokens, flowing from coding agents to model vendors, with weekly usage" width="100%" />
</div>

<details>
<summary>Sources &amp; counting</summary>

- Automated [Tokscale](https://tokscale.ai/u/Emirfs) submissions every 3 hours from local agent session logs.
- Tokens include cache reads; cost reflects estimated list-price equivalent rather than actual subscription spend.
- The card is re-rendered on schedule via `.github/workflows/ai-usage.yml`.

</details>

<img src="assets/divider.svg" alt="" width="100%" />

### Stack

| Area | Tools |
| :--- | :--- |
| **Agents** | Claude Code · Codex · Gemini · Ollama · MCP servers · agent harnesses · on-device AI |
| **Hardware** | STM32 · ESP32-S3 / C6 · ESP-IDF · SWD / ST-LINK · RF OTA · MQTT · KiCad · VHDL |
| **Languages** | C / C++ · TypeScript · Python · Kotlin · Go · Luau |
