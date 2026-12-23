# Purchase photo pack — handoff for Graphy 2 and Gamer Grok

This folder is Buy Bot's reference pack of Issac Davis's real PC purchases and planned AI-PC parts. Use it to model props for Jules's basement room in *White Hat, Black Tricks*. Peyton's design spec is `docs/research/dorm_purchase_props_spec.md` (read only). Do not edit this folder from the game; treat it as read-only input.

## Where the files are

All paths are under `/workspace/dorm-sim-assets/`.

- `items.json` — the 16-item catalog (id, name, status, price, store, order number, machine, slots hint, image path, `reference_images`, `dimensions_mm`, plus keepsake flags where needed).
- `images/<id>.png` — 512 px square, transparent-background main shot for each item. Fifteen use official product photos (the Tab S and Kindle shots are generic stand-ins; see those entries). `images/uncle-painting.png` is an original stylized drawing, not a product photo and not a copy of the real painting.
- `reference/<id>/` — original official product shots, unprocessed, at the maker's resolution. Several angles when the gallery had them.
- `SOURCES.md` — the source URL for every image.

## How status maps to visuals

Follow Peyton's spec exactly:

- **owned** → a finished 3D prop (or a placeholder card if there is no photo) in its slot, lit normally.
- **ordered** → a cardboard shipping box on the `floor`, labeled with the store and short order number. Items that share an `order_number` share one box (the two iFixit tools share `M00IL8P50`). Interacting with it says "Arriving soon." When status later changes to owned, the item unboxes and moves to its real slot.
- **planned** → a gold `#FFCC40` glowing outline in the slot, with a coral `#FF3D6B` hanging price tag showing `price_usd` and the word "planned." Soft pulse, not flashing. The whole GPU build starts this way — a ghost PC waiting to be filled.

## Product photos are modeling reference only

The files in `images/` and `reference/` are official product shots, collected for Issac's personal, non-public use as modeling reference. **Do not import, texture, ship, or otherwise reuse these photos in the game.** Props must be original models or original art. Record licenses for any art you make in your staging folder's `LICENSES.md` (Graphy 2) or, once Gamer Grok brings work in, in `godot_slice/docs/art_assets_and_licenses.md`.

## Slot names

Use Peyton's slot names exactly. The rig corner is in the former chapter room of the basement dorm under the frat house. Two machines share the `pc_case` idea: the current HP Pavilion stand-in on the `desk` (`ram_1`, `m2_1`), and the future Fractal North XL tower on the `floor` (`board`, `cpu`, `ram_1`+`ram_2`, `m2_1`, `gpu`, `psu`). `m2_2` on the GPU build is kept free so the Kingston NV3 can move there later.

`items.json` `prop_hint` is coarser than the spec (some ordered items say `desk`). **Prefer the slots below.**

---

## Items

### crucial-ddr4-16gb

- **Name:** Crucial 16GB DDR4-3200 SODIMM (CT16G4SFRA32A)
- **Status:** owned
- **Size:** not published on Crucial's page. Modeling estimate (JEDEC 260-pin DDR4 SODIMM, not a Crucial measurement): about 67.6 × 30 mm; thickness is typically a few millimeters on a bare module.
- **Slot:** `desk` first (the note says he is waiting for a friend to install it); after the in-game install task, `pc_case/ram_1` (hp_pavilion).
- **Links:** maker — https://www.crucial.com/memory/ddr4/ct16g4sfra32a/ct19527072. Bought from Newegg on Nov 25, 2026, for $139.83; received Dec 4. Newegg order number and a specific listing URL are not in the records.
- **Reference:** 1 angle (front). Main shot: `images/crucial-ddr4-16gb.png`.

### sandisk-portable-ssd-2tb

- **Name:** SanDisk 2TB Portable SSD V3
- **Status:** owned
- **Size:** 96.9 × 46.9 × 9.91 mm (L × W × H), from https://shop.sandisk.com/th-th/products/ssd/external-ssd/sandisk-usb-3-2-ssd.html (US page lists 3.81 × 1.85 × 0.39 in).
- **Slot:** `shelf`
- **Links:** maker — https://shop.sandisk.com/products/ssd/external-ssd/sandisk-usb-3-2-ssd.html. Bought from B&H with the Ruggard case, for backup and moving files. Price, date, order number, and a specific B&H listing URL are not in the records.
- **Reference:** 3 angles (front, flat, right). Main shot: `images/sandisk-portable-ssd-2tb.png`.

### ruggard-case

- **Name:** Ruggard HCY-SSD1 Semi-Hard Case for Portable SSD
- **Status:** owned
- **Size:** 120.7 × 82.6 × 38.0 mm (L × W × H). Source: B&H lists 4.75 × 3.25 × 1.5 in / 12.07 × 8.26 × 3.8 cm (https://www.bhphotovideo.com/c/product/1760414-REG/ruggard_hcy_ssd1_case_for_1_portable.html). Ruggard's official external dimensions are the same inches, labeled W × D × H as 3.25 × 4.75 × 1.5 in, but the cm on that same Ruggard line (6.4 × 11.4 × 2.5 cm) do not match the inches and were not used. Weight 2.55 oz / 72.3 g.
- **Slot:** `shelf` (next to the SanDisk)
- **Links:** maker — https://www.ruggard.com/product/20948/Ruggard-HCY_SSD1-Semi_Hard-Case-for-Portable-SSD-Drive-(Black) (sku 20948, UPC 847628561670). B&H — https://www.bhphotovideo.com/c/product/1760414-REG/ruggard_hcy_ssd1_case_for_1_portable.html (BH # RUHCYSSD1, MFR # HCY-SSD1). Bought from B&H with the SanDisk. Price, date, and order number are not in the records.
- **Reference:** 6 official angles from Ruggard's gallery (front with zipper and RG/Ruggard patch, second front, back/side, open interior, two suggested-use shots). Main shot: `images/ruggard-case.png` (from official front `reference/ruggard-case/1.jpg`). Issac's own photos were used only as modeling notes and were **not** copied into this pack: the outside is black ballistic weave with a gray RG/Ruggard patch in blue lettering; the inside has a light gray lining, a mesh pocket with blue trim, an elastic strap, and an HCY-SSD1 tag. Those details match the official gallery.
- **Resolved:** Issac confirmed the inside tag reads HCY-SSD1.

### galaxy-tab-s

- **Name:** Samsung Galaxy Tab S in a black rugged folio case (model TBD)
- **Status:** owned
- **Size:** not a measurement of Issac's tablet. Official stand-in (Galaxy Tab S11, 11-inch): thickness 5.5 mm and weight 1.03 lb, from Samsung's lineup compare at https://www.samsung.com/us/tablets/galaxy-tab-s11/. Length and width were not published on that page.
- **Slot:** `desk` (it has a stand). Everyday device, not a PC part.
- **Links:** official stand-in product page — https://www.samsung.com/us/tablets/galaxy-tab-s11/ (buy/gallery: https://www.samsung.com/us/tablets/galaxy-tab-s11/buy/). Price, purchase date, and store are not in the records.
- **Reference:** 8 official Samsung gallery shots of Galaxy Tab S11 Gray SM-X730 (front and angles with S Pen, thin edge profiles, back). Main shot: `images/galaxy-tab-s.png` (front, `reference/galaxy-tab-s/2.png`). These photos are a generic stand-in only; Issac's exact Tab S model is TBD. They show the bare tablet. Issac's unit is in a black rugged folio case with a stand; the case brand and model are unknown — do not invent a SKU. Do not copy Issac's photos into the pack or the game (one photo of a device in a case shows his face in a reflection).
- **Open:** exact Galaxy Tab S model, and the folio case brand/model, still waiting on Issac.
- **Budget:** no price on record; do not add this item to spent or to the planned-build total.

### kindle

- **Name:** Amazon Kindle (model TBD)
- **Status:** owned
- **Size:** not published on the official 2026 Kindle pages used here. Do not borrow dimensions from an older Kindle unless they are clearly labeled as a different model.
- **Slot:** `shelf` (beside the SanDisk and the Ruggard case). Everyday device, not a PC part.
- **Links:** official stand-in coverage — https://www.aboutamazon.com/news/devices/new-kindle-lineup-2026. Store listing for the 2026 6-inch Kindle: https://www.amazon.com/Amazon-thinner-lighter-display-auto-renewal/dp/B0CTMQHY79 (ASIN B0CTMQHY79). Price, purchase date, and store for Issac's unit are not in the records.
- **Reference:** official Amazon press photos of the 6-inch Kindle (2026 model) in Ube: a front still, a three-quarter still, and a side still extracted at original 2000×1125 from the official hero turnaround, plus the unprocessed official GIF and one official lifestyle still. Main shot: `images/kindle.png` (front still from the official hero). These are a generic stand-in only; Issac's exact Kindle model is TBD. This is the base 6-inch Kindle, not Paperwhite, Colorsoft, or Scribe. Do not copy Issac's photos into the pack or the game.
- **Open:** exact Kindle model still waiting on Issac.
- **Budget:** no price on record; do not add this item to spent or to the planned-build total.

### uncle-painting

- **Name:** Framed rainforest painting (family keepsake)
- **Status:** owned; **not for sale**. Personal keepsake that belonged to Issac's late uncle.
- **Size:** not measured.
- **Slot:** `wall`. Peyton's original wall use in the 13-item spec was a pegboard/corkboard for the GPU-build plan. This painting is a new personal item outside that spec; `wall` is still the right slot. Hang it as a quiet keepsake — no price, no price tag, and no joke treatment.
- **Description for Graphy 2:** the real painting is a mossy rainforest scene with tall trees and a brown bird, in a gold ornate frame with a cream mat and a burgundy inner border. **Model an original stylized take from this written description, not a copy of the photograph or of the Page drawing.** Issac's photo was not copied into this pack.
- **Reference:** `images/uncle-painting.png` is an original simple stylized drawing made for the Page (gold beaded frame, cream mat, burgundy liner, tall trees, moss, a small brown bird). It is not a product photo and it is not a reproduction of the real painting.
- **Budget:** no price; not a purchase; `not_for_sale` and `keepsake` in `items.json`. Do not include it in spent, remaining, or planned-build figures.

### ifixit-essential-toolkit

- **Name:** iFixit Essential Electronics Toolkit
- **Status:** ordered
- **Size:** not published on the product page.
- **Slot:** `floor` shipping box first (shared with the wrist strap, order `M00IL8P50`); later `toolbox`.
- **Links:** maker and store — https://www.ifixit.com/products/essential-electronics-toolkit. iFixit order M00IL8P50, Dec 3, 2026. Order total $43.87 covers this toolkit and the strap; the per-item split is not recorded. Expected Dec 10–21.
- **Reference:** 3 angles (closed kit, open kit, bit chart). Main shot: `images/ifixit-essential-toolkit.png`.

### ifixit-antistatic-strap

- **Name:** iFixit Anti-Static Wrist Strap
- **Status:** ordered
- **Size:** not published on the product page.
- **Slot:** `floor` shipping box first (same box as the toolkit, order `M00IL8P50`); later `toolbox`.
- **Links:** maker and store — https://www.ifixit.com/products/anti-static-wrist-strap. Same order as the toolkit.
- **Reference:** 3 angles (full strap, band close-up, snap connector). Main shot: `images/ifixit-antistatic-strap.png`.

### kingston-nv3-2tb

- **Name:** Kingston NV3 2TB M.2 NVMe PCIe Gen 4 SSD (SNV3S/2000G)
- **Status:** ordered
- **Size:** 80 × 22 × 2.3 mm, from https://www.kingston.com/en/ssd/nv3-nvme-pcie-ssd (M.2 2280).
- **Slot:** `floor` shipping box first (Sonnet, `GNZEZ75PF`); later `pc_case/m2_1` (hp_pavilion). Peyton keeps `pc_case/m2_2` on the GPU build free so this drive can move there later.
- **Links:** maker — https://www.kingston.com/en/ssd/nv3-nvme-pcie-ssd. Store listing — https://www.sonnetstore.com/products/kingston-ssd-2tb. Sonnet order GNZEZ75PF, Dec 4, 2026, $239.99, free shipping. Signature required on delivery.
- **Reference:** 2 shots. The main shot (`images/kingston-nv3-2tb.png`) is from Sonnet's listing and still has a "Great Price / 2TB" badge. Kingston's own clean 2TB shot is `reference/kingston-nv3-2tb/2.jpg` if you want a cleaner modeling view.

### gpu-msi-rtx5080

- **Name:** MSI RTX 5080 16G Ventus 3X OC White
- **Status:** planned
- **Size:** 303 × 121 × 49 mm, from https://in.msi.com/Graphics-Card/GeForce-RTX-5080-16G-VENTUS-3X-OC-WHITE/Specification
- **Slot:** `pc_case/gpu` (gpu_build). Outline + tag $1,652.66.
- **Links:** maker — https://www.msi.com/Graphics-Card/GeForce-RTX-5080-16G-VENTUS-3X-OC-WHITE. Listed at Amazon on the Dec 4 AI PC Build Tracker; not bought. Tracker listing: https://www.amazon.com/MSI-Graphics-DisplayPort-Blackwell-Architecture/dp/B0DSWQNGYF
- **Reference:** 7 angles (boxed, fans, top, backplate, I/O end, angled). Main shot: `images/gpu-msi-rtx5080.png`.

### cpu-ryzen9-9950x

- **Name:** AMD Ryzen 9 9950X (with bundled 240mm AIO)
- **Status:** planned
- **Size:** not published on AMD's product page. Modeling estimate (standard AM5 package, not an AMD measurement on that page): the CPU IHS is about 40 × 40 mm. The bundled 240 mm AIO size is also not on that page.
- **Slot:** `pc_case/cpu` (gpu_build). Outline + tag $539.00.
- **Links:** maker — https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-9-9950x.html. Listed at Newegg on the Dec 4 tracker; not bought. Tracker listing: https://www.newegg.com/amd-ryzen-9-9000-series-ryzen-9-9950x-granite-ridge-socket-am5-desktop-cpu-processor/p/N82E16819113841
- **Reference:** 1 angle only (boxed retail shot). Main shot: `images/cpu-ryzen9-9950x.png`. No bare-CPU or cooler photos were on the page.

### mobo-asus-proart-x870e

- **Name:** ASUS ProArt X870E-Creator WiFi
- **Status:** planned
- **Size:** 305 × 244 mm (ATX 30.5 × 24.4 cm). Height is not published. Source: https://www.asus.com/motherboards-components/motherboards/proart/proart-x870e-creator-wifi/techspec/
- **Slot:** `pc_case/board` (gpu_build). Outline + tag $511.99.
- **Links:** maker — https://www.asus.com/motherboards-components/motherboards/proart/proart-x870e-creator-wifi/. Listed at Newegg on the Dec 4 tracker; not bought. Tracker listing: https://www.newegg.com/asus-proart-x870e-creator-wifi-atx-motherboard-amd-x870-am5/p/N82E16813119688
- **Reference:** 7 angles (front and turns). Main shot: `images/mobo-asus-proart-x870e.png`.

### ram-klevv-64gb-ddr5

- **Name:** KLEVV Bolt V 64GB (2×32GB) DDR5-6000 CL30
- **Status:** planned
- **Size:** 137.8 × 34 × 8 mm per module (the kit is two modules), from https://www.klevv.com/ken/products_details/memory/Klevv_BoltV
- **Slot:** `pc_case/ram_1` and `pc_case/ram_2` (gpu_build, two-stick kit). Outline + tag $1,079.99.
- **Links:** maker — https://www.klevv.com/ken/products_details/memory/Klevv_BoltV. Listed at Newegg on the Dec 4 tracker; not bought. The gray kit on the tracker was out of stock that day. Tracker listing: https://www.newegg.com/klevv-64gb-2-x-32gb-ddr5-6000-pc5-48000-cas-latency-cl30-desktop-memory-black/p/N82E16820101097
- **Reference:** 3 images, all marketing renders with feature tiles mixed in, of the charcoal-gray kit the tracker names. The main shot (`images/ram-klevv-64gb-ddr5.png`) is cropped from one of them.

### ssd-samsung-990pro-2tb

- **Name:** Samsung 990 Pro 2TB
- **Status:** planned
- **Size:** 80 × 22 × 2.3 mm, from https://www.samsung.com/us/computing/memory-storage/solid-state-drives/990-pro-pcie-4-0-nvme-ssd-2tb-mz-v9p2t0b-am/
- **Slot:** `pc_case/m2_1` (gpu_build). Outline + tag $408.95.
- **Links:** maker — https://www.samsung.com/us/computing/memory-storage/solid-state-drives/990-pro-pcie-4-0-nvme-ssd-2tb-mz-v9p2t0b-am/. Listed at Newegg on the Dec 4 tracker; not bought. The tracker used a Newegg category search, not a single product URL: https://www.newegg.com/p/pl?N=100011693+600038497
- **Reference:** 3 product shots (lifestyle and infographic frames were dropped). Main shot: `images/ssd-samsung-990pro-2tb.png`.

### psu-corsair-rm1000x-shift

- **Name:** Corsair RM1000x Shift
- **Status:** planned
- **Size:** 180 × 150 × 86 mm, from https://www.corsair.com/us/en/p/psu/cp-9020253-na/rm1000x-shift-80-plus-gold-fully-modular-atx-power-supply-cp-9020253-na
- **Slot:** `pc_case/psu` (gpu_build). Outline + tag $169.99.
- **Links:** maker — https://www.corsair.com/us/en/p/psu/cp-9020253-na/rm1000x-shift-80-plus-gold-fully-modular-atx-power-supply-cp-9020253-na. Listed at Newegg on the Dec 4 tracker; not bought. The tracker used a Newegg search, not a single product URL: https://www.newegg.com/p/pl?d=corsair+shift
- **Reference:** 5 shots (front and side-panel views; marketing slides were dropped). Main shot: `images/psu-corsair-rm1000x-shift.png`.

### case-fractal-north-xl

- **Name:** Fractal North XL
- **Status:** planned
- **Size:** 503 × 240 × 509 mm (L × W × H), from https://www.fractal-design.com/products/cases/north/north-xl/
- **Slot:** `floor` (gpu_build tower). Outline + tag $194.99. Until it is bought, this is the empty glowing outline of the future build; its insides are outlines too.
- **Links:** maker — https://www.fractal-design.com/products/cases/north/north-xl/. Listed at Newegg on the Dec 4 tracker; not bought. The tracker used a Newegg search, not a single product URL: https://www.newegg.com/p/pl?d=fractal+north+xl
- **Reference:** 21 angles (front, sides, back, top, open, exploded, interior). Main shot: `images/case-fractal-north-xl.png`.
- **Open:** the tracker did not name a color. All 21 photos are the Chalk White Mesh variant, which is what Fractal's page shows. Do not treat that color as a confirmed purchase.

---

## Open gaps

1. **Galaxy Tab S model TBD** — official photos are a generic Galaxy Tab S11 (11-inch, Gray, SM-X730) stand-in. The folio case brand and model are also unknown.
2. **Kindle model TBD** — official photos are a generic 6-inch Kindle (2026 model, Ube) stand-in. Published exterior dimensions were not found on the official pages used here.
3. **Single-angle items** — Crucial (front only) and the Ryzen 9 9950X (boxed only). No bare-CPU or AIO shots.
4. **Fractal color unconfirmed** — photos are Chalk White Mesh; the tracker did not name a color.
5. **Missing purchase records** — no order numbers for the Newegg RAM or the B&H SanDisk and Ruggard; no prices for the SanDisk, the Ruggard, the two iFixit items individually (only the $43.87 order total), the Tab S, or the Kindle.
6. **Kingston main shot** — still has Sonnet's badge; use `reference/kingston-nv3-2tb/2.jpg` for a clean modeling view.
7. **KLEVV images** — marketing renders, not clean packshots.
8. **ASUS board height** and **Crucial / iFixit / Ryzen / 2026 Kindle / Tab S11 length and width** — not published on the pages used; only the estimates or partial figures above, clearly labeled.
9. **Budget setting** — still waiting on Issac ($5,000 default vs $6,000). Spent remains $423.69. The Tab S, Kindle, and painting have no prices and do not change that figure.

Planned prices are Dec 4, 2026 listed prices from the AI PC Build Tracker, not payments. The seven planned parts total **$4,557.57**. Peyton puts that running total on the wall build-plan sheet. The family painting shares the `wall` slot as a personal keepsake and is not part of that plan sheet.
