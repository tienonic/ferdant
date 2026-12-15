# Ferdant design direction

Read this before changing the interface. It replaces the November 10 location-first direction, which stays in Git under `guides-site-20261110`.

## December 15: nationwide search and paused hiring

The site presents a nationwide U.S. acquisition search across independent electrical testing, calibration labs, recurring industrial and commercial services, and vertical B2B software. Primary navigation focuses on `What we do`, `For owners`, and `Contact`, with `Careers` in the footer. Active hiring and internships are closed (`hiring_open: false`, `form_access_key` empty, no live application form, `/interns/` and `/interns/thanks/` marked `noindex`, and old `/careers/*` paths redirected to `/careers/`). Visual rules below remain unchanged.

## November 25: the holding company site

The site describes the search for a first electrical testing or repair shop and lists paid roles across deal operations, power systems diligence, and applied engineering. It keeps the Ferdant manner and uses a restrained photographic hero.

### Hero

Every page opens with a photograph of a named place near Davis, shown in greyscale under a light pine-green tint so the place stays visible, with a soft dark gradient behind the text. The home page shows the Sutter Buttes above a valley orchard; the other pages show Englebright Dam on the Yuba River. A small caption names the place in the bottom corner. The wordmark and navigation sit in white over the photograph, then the page title in large white Newsreader and a short Newsreader statement beneath. The home hero fills most of the first screen while keeping the paper ground visible at the fold; inner pages are shorter. Nothing moves: the text is visible at first paint.

### Type and colour

The wordmark is lowercase `ferdant.` in Newsreader: white over the hero, ink with a pine dot on paper. Newsreader regular sets titles, section headings and role names. Geist sets navigation and reading text. Both are self-hosted with their SIL Open Font License notices; no external font request.

| Role | Value |
| --- | --- |
| Paper | `#FBFCFA` |
| Ink | `#14202B` |
| Muted ink | `#525C62` |
| Hairline | Ink at 13% opacity |
| Accent (links, button, tint) | Pine `#1F4A33` |

Pine is the only accent. Below the hero: paper ground, generous whitespace and hairlines, square or 2px corners, underlined text links without arrows. No card grids, pills, shadows, or extra gradients. When hiring is active, the one native `<select>` on the site is the role picker on the Web3Forms application form at `/interns/#apply`, and filled buttons stay minimal (hero apply and submit). While hiring is closed, no forms or filled buttons render. There is no JavaScript.

### Sections

On wide screens a section's heading (and optional hairline-divided `!meta` rows when roles are active) sits in the left column and its text in the right, with a hairline between sections. On phones they stack in natural reading order. Lists are rows divided by hairlines. The home page starts with a row of plain links under the hero. While hiring is closed, `/interns/` carries a `noindex` status notice and old `/careers/*` addresses redirect to `/careers/`.

### California

The home page's "Based in California, searching nationwide" section and the Contact page show a static California outline with faint county lines and one pine dot for Davis. It is drawn from U.S. Census TIGERweb county boundaries (public domain) and has no interaction.

### Checks

Every page must read well from 360 to 430px and 1280 to 1680px wide with no sideways scrolling, keep tap targets at least 44px, and keep text contrast at least 4.5:1. `scripts/check-site.py` covers pages, redirects, head tags, links, the apply subject, banned words (including the whole word "this") and select elements; screenshots at 390×844 and 1440×900 cover the rest.
