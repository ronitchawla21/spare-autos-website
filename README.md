# Spare Autos website (v3.4, December 2026)

A static site: 32 pages, no server, no database, no prices online. Live at https://ronitchawla21.github.io/spare-autos-website/

## How to change it

1. Edit `_build/build.py` (text, brands, hours, addresses) or `_build/parts.json` (the part list).
2. Run `cd _build && python3 build.py` (needs Python 3 and Pillow). Never edit the `.html` files by hand; they are overwritten.
3. If page titles change, run `python3 share_images.py`, then `build.py` again. This redraws the link-preview pictures (needs Playwright).
4. Raise `VER` by one so phones fetch the new styles.

Settings at the top of `build.py`:

| Setting | What it does | Now |
| --- | --- | --- |
| `HOURS`, `HOURS_SCHEMA` | Opening hours in the header, footer, contact page and Google data | Mon–Sat, 10 am – 7 pm, closed Sunday (confirmed by Ronit, 25 Dec 2026). Keep the Google listing the same |
| `OPEN` | Drives the live "Open now" line, in India time. Put confirmed holidays in `closed`, e.g. `'2027-01-26'` | Same hours as `HOURS`; change both together |
| `STAGE` | Which part drawings play on the home page, and in what order | The five part groups, then the wheel-speed sensor |
| `MUMBAI_ADDR` | Mumbai office address | Area only, until Papa confirms the full address can be public |
| `ANALYTICS` | Visit counting (`ga4` or `goatcounter` plus an ID) | Google Analytics, G-1KZM5PCX95, in the spareautos2025 account. Loads only after the visitor presses Allow. Keep "Enhanced measurement" off in Google Analytics, or catalogue searches would be recorded |
| `GOOGLE_VERIFY`, `BING_VERIFY` | Search Console and Bing codes | Empty. Google is verified by the file `googlebf449279bd3a4d26.html`; do not delete it |
| `BASE` | The site address | Change this when a domain is bought |
| `ARRIVALS` | The "Arriving" band on the home page | Textar and ATE; set to `[]` when the stock lands |

## Pages

- Home, catalogue (all 686 lines), brands, hard-to-find parts, trade account, about, contact, FAQ, privacy, photo credits, 404.
- One page for each part group (5), each brand with listed parts (6) and each car make with 14 or more lines (10). These exist so people can find us in Google by brand or car.

## Enquiries

- Forms do not send anything to a server. They open WhatsApp or email with the message filled in.
- Every message started on the site ends with `(Sent from the website: <page>)`. Search WhatsApp or Gmail for "from the website" to count website enquiries.

## Design rules (Ronit, 26 Dec 2026)

- No words, dimensions or callouts inside the moving part drawings (`_build/drawings.py`). Show what a part does by how it moves; put names and counts in the page text.
- Keep the page clean: one gold button per screen, no small labels above headings, no photo behind text at the top of a page.
- Brand marks: a single slow row, all grey, and only the middle mark fades into colour. Never a second moving strip under it.
- Motion must be about car parts, crisp and calm, with a pause button where it runs by itself, and still for visitors who switch motion off.

## Security and privacy

- A Content-Security-Policy on every page allows scripts from this site only. If you add an outside service, add it in `csp()`.
- Fonts are in `assets/fonts` (Open Font License). No page contacts Google until someone presses "Show map".
- Anything typed by a visitor is escaped before it is shown.
- Never put prices, supplier terms, bank details, GST/PAN/IEC numbers or anything from "Gmail Attachments" in this folder. The GitHub copy is public.

## Rules for wording

Only publish what Papa has confirmed or what the supplier papers show. Removed in v3.2 because nothing supported them: "same working day" quotes, opening hours (confirmed and back since v3.2.2), "parts workshops reorder most".

## Version history

- v3.3: words removed from all part drawings; brakes, oil filter and seal now move like the real part; new wheel-speed sensor and delivery van drawings; Mumbai to Delhi van line; live open or closed status; search row under the hero; plain list for stocked parts; part-number ticker replaced by one slow row of brand marks, grey except the middle one; card photos and coloured badges removed; reduced-motion bug fixed; best matches first in the part finder.
- v3.2.2: opening hours shown again after they were confirmed.
- v3.2.1: Google Analytics switched on with a consent notice; Search Console verification file.
- v3.2: brand and car-make pages, privacy page, security policy, local fonts, link previews, enquiry source line, analytics hook (off), accessibility fixes.
- v3.1: five animated part drawings, exploded brake corner, part-number ticker.
- v3: technical-drawing hero, scroll-driven part groups, odometer timeline.
- v2.1: brand logos and facts from the mailbox. v2: 14-page site with catalogue and part finder.
- v3.4: headings cut to four words or fewer; story rewritten around the family trade (1961) with no launch date; year counter now shows the family's years in the trade. Never state a start date for Spare Autos that is earlier than the real one.
