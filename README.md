# Interactive History of Human Progress

An llm generated, interactive, offline map of human progress: 
- Shown as a radial web or a world map, driven by a timeline slider
- 270 milestones across 15 domains (food, health, shelter, energy, science, government, empires and more), from 12,000 BCE to today

![Demo: playing through time, hovering and pinning a milestone, shift+scroll rotating the web, then zooming into the map](demo.gif)

## Running

Simply open `index.html` in a browser. No server, build step or internet connection needed (except for clicking Wikipedia links).

Generating narration audio needs the local server (requires [uv](https://docs.astral.sh/uv/) and `ffmpeg`):

```
uv run serve.py
```

Then open http://localhost:8000, or keep using `index.html` directly: it reaches the server either way. The first run downloads the Piper voice `en_US-libritts_r-medium` (~75 MB, ~900 speakers) into `voices/`.

## Using it

- **Slider / Play** — move through time. The slider is non-linear so recent centuries get more room. Colored bands mark eras.
- **Reverse** (above Play) — flips time: only milestones from the current year onward are shown, and Play and Step run backward, so going back adds older milestones instead of removing newer ones.
- **Step ◀ ▶** — jump to the next batch of milestones (8, or one era-width), and finally to today. The header lists everything new since the last step. With Reverse on, ◀ Step takes the next batch and Step ▶ undoes it.
- **Narrate** (above Play) — turns Play into a spoken walk from the last clicked node. See [Narration](#narration).
- **Milestones over time** — bar chart under the slider (open by default), stacked by domain. Click a bar to jump there.
- **Web / Map** — radial tree of domains → groups → milestones, or dots placed by region.
- **Details: Hover / Window** — in Hover mode (default), hovering a node shows a tooltip card and the details window only opens when something is pinned. In Window mode the details window stays open and follows hover.
- **Click** a group to open or close it. **Shift + click** a group to pin its details. **Click** a milestone to pin it: unrelated nodes dim and the details window shows it. **Esc** unpins.
- **Drag** to pan, **scroll** to zoom, **Shift + scroll** to rotate the web. Map icons and labels keep their size as you zoom.
- **Details window** — starts at the left edge; drag its title bar to move it; **–** shrinks it to the title bar.
- **Search** (under the Step / Play buttons), **Nodes: Expand all / Collapse all / Reset view**, **Era: Auto-expand / Hide older / Width**.
- **Domains** — collapsible box at the top left of the graph. Unchecking a domain keeps it collapsed and hides it from the map and chart.

Shapes show the kind of milestone: circle = invention, diamond = discovery, square = institution / idea, triangle = event.

Dashed links on the selected node: amber = built on, blue = led to, green = explains (a discovery that finally explained something people had already used for a long time, e.g. combustion explaining fire).

## Narration

Check **Narrate**, click a group or milestone, then press Play.

- **Generate** creates the audio if it doesn't exist yet, then plays it automatically. **Shift + click** regenerates it with fresh wording and the next narrator.
- The walk follows the Reverse checkbox: oldest to newest, or newest to oldest. A group is narrated in full; a milestone starts there and covers the rest of its group. Then the walk goes back up ("Back to Energy. Steam & fossil fuels…") through the rest of the domain.
- The slider follows the voice, jumping to each milestone as it's spoken. Only the branch being narrated stays expanded.
- While audio plays, clicks don't change the narration. While paused, clicking a node that's part of the walk jumps there; clicking any other node makes it the new target.
- Audio is saved as `audio/human_walkthrough_{node id}_{forward|reverse}.mp3`, plus a `.js` file with the timing of each milestone. Existing files play without the server.
- Narrators cycle through the speaker ids in `SPEAKERS` in `serve.py`; the tooltip shows which one was used. To audition other speakers, run `uv run samples.py [ids…]`, which renders one sentence per speaker into `audio/samples/`.

## Caveats

- Dates for ancient milestones are approximate.
- The map shows regions, not historical borders.
- Wikipedia links go through search, so a slightly off title still lands on results.

## Credits

Land outlines: [Natural Earth](https://www.naturalearthdata.com/) (public domain).

## Files

- `index.html` — the viewer (layout, styles and all logic)
- `data.js` — `REGIONS` and `NODES`, the content
- `world.js` — `LAND`, Natural Earth 1:110m land outlines as one SVG path
- `serve.py` — local server that also turns narration text into mp3 (Piper + ffmpeg)
- `samples.py` — renders voice samples for choosing narrators
- `pyproject.toml`, `uv.lock` — Python dependencies (`piper-tts`)
- `audio/`, `voices/` — generated audio and downloaded voice (not committed)
- `demo.gif` — the demo above

## Data format

Each entry in `NODES`:

| Field | Meaning |
|---|---|
| `id` | Unique id |
| `parent` | Parent group id (`humanity` for domains) |
| `name` | Display name |
| `year` | Year, negative for BCE. Omit for groups (computed from children) |
| `desc` | Description, shown in tooltips and the panel |
| `from` | Ids of earlier milestones this built on |
| `explains` | Ids of earlier milestones this discovery explained |
| `where` | A key in `REGIONS` (optional; without it the milestone is not on the map) |
| `wiki` | Wikipedia article title |
| `kind` | `invention`, `discovery`, `society` or `event`; inherited from the parent if omitted |

`from` and `explains` must point to milestones with an earlier year. New domains also need a color in `COLORS` in `index.html`; its key order sets the order around the web.

## Re-recording demo.gif

Demo steps (~14 s, 1280×760 window):

1. Start at 12,000 BCE, web view, default zoom.
2. Click **Play**, let it run ~2 s, click **Pause**.
3. Click the slider just past the 1500 tick (lands around 1620).
4. Hover a recent milestone (e.g. Flush toilet) to show its tooltip, then click it to pin the details window.
5. Hold **Shift** and scroll over the web to rotate it.
6. Press **Esc**, switch to **Map**, scroll-zoom into Europe, hover a dot (e.g. Planetary orbits).

Recording notes (last done with Playwright + headless Chromium + ffmpeg):

- Install Playwright outside the repo (`npm i playwright && npx playwright install chromium` in a temp folder).
- Record with `recordVideo` at 1280×760. At 960 wide the header wraps onto extra rows.
- Headless video has no cursor. Inject a small SVG arrow via `addInitScript` that follows `pointermove`, and drive everything with `page.mouse` (`move` with `steps`, `down`/`up`, `wheel`) so it glides between targets.
- Pick hover targets from what's on screen: filter by the `#graph` rect and check `document.elementFromPoint` hits the node.
- The recorder only writes a frame on repaint, so the final hover can go missing. Wiggle the mouse 1 px a few times at the end.
- Convert (~2.2 MB): `ffmpeg -i in.webm -vf "fps=6,scale=800:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" demo.gif`. 64 colors washes out the domain colors.
