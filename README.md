<h1 id="patio-art">
  <picture>
    <source media="(max-width: 650px) and (prefers-color-scheme: dark)" srcset="docs/readme/cover-mobile-dark.jpg">
    <source media="(max-width: 650px)" srcset="docs/readme/cover-mobile-light.jpg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/readme/cover-dark.jpg">
    <img src="docs/readme/cover-light.jpg" alt="Patio Art: the gallery on a phone, with a TV picker and picture tiles, one marked as showing on the patio TV">
  </picture>
</h1>

**Patio Art puts a picture on your TV from a Home Assistant dashboard, and turns the TV back off when the party's over.** It's for anyone with a Samsung or LG TV on the wall who'd rather it showed art than a black rectangle.

Pick a TV, tap a picture, and Home Assistant wakes the TV, dims it so the picture looks like a print instead of a lit screen, and puts it up. A check mark shows which picture is on which TV. One tile per TV turns it off again and puts the brightness back.

| Stage | Runs on | Tested | License |
| --- | --- | --- | --- |
| Demo of a setup in daily use | Home Assistant 2024.10 or newer, button-card (HACS), a Samsung TV with DLNA and/or an LG webOS TV | Home Assistant 2026.11.2 config check, and the dashboard in a test Home Assistant with stand-in TVs. The setup it was cleaned up from runs on a Samsung Q80B and an LG OLED55B9PUA | MIT |

**[Set it up](#quickstart)** · [The full guide on forkthis](https://forkthis.ai/docs/patio-art-home-assistant/)

## What it can do

- **Show a picture on either TV.** A Patio | Living Room switch at the top of the gallery picks the TV. Every picture works on both.
- **Wake the TV first.** If the TV is off, Home Assistant sends Wake-on-LAN packets and waits for it before sending the picture, then retries once if it didn't start.
- **Look like art, not a screen.** On a Samsung, it can save the backlight, drop it to an art level you choose (12 of 50 by default), and put it back when you turn the TV off.
- **Fit the LG's screen and protect it.** The LG shows the picture through a small page in its web browser, sized to 98% of the screen so the mat is never cut off, and nudged a few pixels every minute to spread the wear on an OLED.
- **Keep the LG awake.** webOS blanks the screen after about two minutes with no remote press. While art is up, an automation keeps it on, and stops by itself when you leave the browser.
- **Always show what's up.** Each tile says "Showing on the patio TV" or "Tap to show", and the header says "Waking the patio TV…" while it works.

## See it

| Patio picked | Living Room picked, dark theme |
| --- | --- |
| <img src="docs/screens/gallery-light.jpg" width="300" alt="The Patio Art gallery with Patio picked: Snowy Cabin, and Last Cocoa at the Lodge marked as showing on the patio TV"> | <img src="docs/screens/living-room-dark.jpg" width="300" alt="The gallery in dark mode with Living Room picked: One More for the Road marked as showing on the living room TV, then the two Turn off tiles"> |

The pictures in this repository are AI-generated originals made for it. Use your own: anything turns into TV art with `tools/prep_art.py`.

## Quickstart

### Requirements

- Home Assistant 2024.10 or newer, with packages turned on (`homeassistant: packages: !include_dir_named packages` in `configuration.yaml`).
- [button-card](https://github.com/custom-cards/button-card) from HACS.
- **Samsung:** the Samsung Smart TV integration (power) and the DLNA Digital Media Renderer integration (shows the picture). Both usually find the TV on their own.
- **LG:** the LG webOS TV integration. Turn on "Turn on via Wi-Fi" (or "Mobile TV On") on the TV so it can wake.
- Each TV's Wi-Fi MAC address, from your router or the TV's network settings.

You can use one TV. Leave the other's entities missing and don't pick it.

### Install

1. Copy `packages/patio_art.yaml` into `/config/packages/`.
2. Copy `www/art/` into `/config/www/art/` (the folder holds `view.html` and the sample pictures).
3. Open `patio_art.yaml` and change every `CHANGE ME`: your Home Assistant address as the TVs reach it (an IP address, not `homeassistant.local`), each TV's MAC, your broadcast address, and the input the LG goes back to.
4. If your TV entities have other names, rename them in `patio_art.yaml` and `dashboard/patio-art.yaml`, or rename the entities in Home Assistant to `media_player.patio_tv`, `media_player.patio_tv_dlna` and `media_player.living_room_tv`.
5. Restart Home Assistant, then open `http://<your-ha>:8123/local/art/Snowy-Cabin-dim-1080p.jpg` in a browser to check the pictures are served.
6. Add the dashboard. In `configuration.yaml`:

   ```yaml
   lovelace:
     mode: storage
     dashboards:
       patio-art:
         mode: yaml
         filename: patio-art.yaml
         title: Patio Art
         icon: mdi:image-frame
         show_in_sidebar: true
   ```

   then copy `dashboard/patio-art.yaml` to `/config/patio-art.yaml` and restart. To put the gallery in an existing dashboard instead, copy the three `button_card_templates` and the view into its raw configuration.
7. Open Patio Art, pick a TV and tap a picture.

### Dim the Samsung for art

Optional, for Samsung TVs with IP Control (port 1516):

1. On the TV, turn on **IP Remote** (under External Device Manager; the wording varies).
2. On a computer on the same network, run `python3 tools/samsung_ip_token.py pair <tv-ip>` and accept the prompt on the TV. The token is saved to `~/.config/patio-art/samsung_token`.
3. Add to `secrets.yaml`, with that token in place of `YOUR_TOKEN`:

   ```yaml
   patio_tv_ip_backlight_get: '{"jsonrpc":"2.0","id":1,"method":"backlightControl","params":{"AccessToken":"YOUR_TOKEN"}}'
   patio_tv_ip_backlight_set: '{"jsonrpc":"2.0","id":1,"method":"backlightControl","params":{"AccessToken":"YOUR_TOKEN","backlight":{{ level | int }}}}'
   ```

4. Copy `optional/patio_art_backlight.yaml` into `/config/packages/`, change the TV's address in it, restart, and turn on **Dim the patio TV for art**. Set the level with **Patio TV backlight for art** (0 to 50).

## How it’s built

```text
packages/patio_art.yaml           helpers, the five scripts, the LG keep-awake automation
optional/patio_art_backlight.yaml two REST commands for Samsung IP Control (backlight)
www/art/view.html                 the LG viewer: black page, picture at 98%, a small drift every minute
www/art/*.jpg                     three sample pictures, 1920x1080, dimmed, on a mat
dashboard/patio-art.yaml          the gallery: TV picker, picture tiles, Turn off tiles (button-card)
tools/prep_art.py                 any picture to a dim 1920x1080 JPG on a mat
tools/samsung_ip_token.py         pairs with a Samsung's IP Control and saves the token
tests/run.sh                      Home Assistant's config check, then a dashboard-against-package check
```

- **One router script.** Every tile calls `script.show_tv_art` with a file name. It runs `art_on_patio_tv` or `art_on_living_room_tv` depending on the picker, so a picture added once works on both TVs.
- **Samsung over DLNA.** The picture is sent with `media_player.play_media` as `image/jpeg`, from `/local/art/`, with `?t=<time>` on the address so the TV never shows a cached older copy.
- **LG through its browser.** The LG doesn't take pictures over DLNA, so Home Assistant opens `view.html?img=<file>` with `webostv.command`. Opening a raw JPG in the TV browser zooms and crops it; the page sizes it instead.
- **State you can see.** The tiles read the TV's state, its current media or source, and the remembered picture, so the check mark is true even if someone changed the TV with the remote.

## One design decision

**A picture is just a file name.** Adding art is copying a JPG into `/config/www/art/` and one four-line tile into the dashboard. Nothing is uploaded anywhere, there's no media library to keep in sync, and the same tile shows on either TV because the router decides where it goes.

## Make it yours

- **More pictures.** Run `python3 tools/prep_art.py your-picture.jpg` (needs `pip install pillow`), copy the result into `/config/www/art/`, then copy a tile in the dashboard and change `file` and `name`. `--dim`, `--mat` and `--mat-color` change the look; `--fill` crops to fill instead of fitting the whole picture.
- **Colours.** The gallery follows your theme. Set `--pa-accent`, `--pa-on-accent`, `--pa-card`, `--pa-chip`, `--pa-ink` and `--pa-mute` in a theme to restyle it.
- **Other TV names.** Rename the picker options in `input_select.tv_art_screen` and the `Living Room` check in `script.show_tv_art` and the dashboard together.

## Known limits

- **Not run against TVs in this form.** The package is a cleaned-up copy of a working home setup. It passes Home Assistant's config check and the dashboard renders, but the scripts haven't been run against a real TV since being made generic.
- **LG Wake-on-LAN is unverified,** even in the original setup: the TV was on during testing.
- **OLED burn-in.** The drift and 98% sizing reduce the risk on an LG OLED but don't remove it. Turn it off after the party; don't leave a picture up overnight.
- **Samsung dimming needs IP Control,** which not every Samsung model has. Without it, the picture shows at the TV's normal brightness.
- **Two TVs, one of each kind.** More TVs means another script and another picker option.

## Credits and license

Free to use and adapt under the [MIT License](LICENSE). Built on [button-card](https://github.com/custom-cards/button-card) by RomRider and contributors, and Home Assistant's DLNA, Samsung Smart TV, LG webOS TV and Wake on LAN integrations.

An independent community project, not affiliated with or endorsed by Samsung, LG or Home Assistant. The sample pictures are AI-generated for this repository and released with it.

---

<p><img src="docs/readme/fork.svg" width="18" height="18" alt=""> <b>Part of <a href="https://forkthis.ai/">forkthis</a></b> · projects and proofs of concept · <a href="https://forkthis.ai/docs/patio-art-home-assistant/">the Patio Art guide</a></p>
