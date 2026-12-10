# Open library books: checkout, reading channel, and fading ink

Design research for *White Hat, Black Tricks*. Written Fri Dec 4, 2026 (America/Los_Angeles). For Gamer Grok (engine), New Bot 1 (librarian lines), and the rest of the team. Nothing in this document was written into `godot_slice/` or any other do-not-touch folder.

## In plain words

The student can walk into the library, pick a real public-domain book from a shelf (or ask for almost any other one), and check it out. The librarian NPC actually walks into the back and fetches the text from a public-domain archive. A library slip appears, and the book opens in a Reading Channel app on CampusOS / HarborNet (Jules's dorm PC, a Learning Commons terminal, or the phone).

The student reads one page at a time. The game loads a few pages ahead. Once they are more than halfway through, the pages already behind them start disappearing from the device, like ink going home to the stacks. That saves a little space, but the real point is the joke and the visit back to the desk: if you want to reread a vanished page, you check the book out again.

This is **not** a dump of all 75,000+ Project Gutenberg books into the game install. There is a curated starter shelf of 96 titles, and a "request any book" path that searches the full catalog.

## 1. Sources and the rules for fetching them

### 1.1 Project Gutenberg (primary source)

Project Gutenberg is the oldest digital library of texts whose United States copyrights have expired, plus a smaller set of items posted only with a copyright holder's permission (Project Gutenberg, "Terms of Use"; Project Gutenberg, "The Project Gutenberg License").

**The main website is for people, not for robots.** The terms say, in so many words, that www.gutenberg.org is "intended for human users only," and that any perceived use of automated tools against that site can earn a temporary or permanent IP block (Project Gutenberg, "Terms of Use"). The robot-access page repeats that rule and then lists the official exceptions (Project Gutenberg, "Information About Robot Access to our Pages").

If the game needs many books, it must not scrape or bulk-download from the main site. "Many books" is defined in a footnote as more than about 100 per day (Project Gutenberg, "Terms of Use"). The approved paths are:

- **Mirrors**, not www.gutenberg.org, for automated or bulk downloads (Project Gutenberg, "Terms of Use"; Project Gutenberg, "Information About Robot Access to our Pages").
- **The official harvest endpoint**, with a polite delay, if a harvest is really needed: `wget -w 2 -m -H "https://www.gutenberg.org/robot/harvest?filetypes[]=txt"` (the `-w 2` waits two seconds between requests). File types include `txt`, `html`, `epub.images`, `epub.noimages`, and others (Project Gutenberg, "Information About Robot Access to our Pages").
- **A private mirror over rsync**, which is the recommended way to keep a full local copy (Project Gutenberg, "Mirroring How-To"; Project Gutenberg, "Information About Robot Access to our Pages").
- **Offline catalogs and feeds** for metadata, "instead of crawling or roboting the website" (Project Gutenberg, "Offline Catalogs and Feeds").

**Do not deep-link ebook files on the main site.** Links in UI, credits, or a "View on Project Gutenberg" button should go to the landing page, such as `https://www.gutenberg.org/ebooks/84`, not to `.../files/84/84-h/84-h.htm`. The site uses cookies, captchas, and referrer checks, and it may move files (Project Gutenberg, "Terms of Use"; Project Gutenberg, "Project Gutenberg Permissions, Licensing and other Common Requests"). If the game needs a specific file, it should host its own copy or fetch from a **mirror**.

**Do not wrap or fake a Gutenberg front end** that serves their files off their bandwidth while the game looks like the source (Project Gutenberg, "Terms of Use").

**OPDS apps** (if we ever use Gutenberg's own OPDS feed) must send a real User-Agent with a contact address, must not request faster than a person with a browser, and should host their own copy of the catalog if the volume gets high. An OPDS 2 JSON feed is in testing; the older XML OPDS feed is expected to be retired in 2027 (Project Gutenberg, "Terms of Use"; Project Gutenberg, "Offline Catalogs and Feeds").

**Automated blocks** on the main site are applied by traffic volume and usually expire after a few days (Project Gutenberg, "Terms of Use").

**Plain-text URL patterns** (use these on a mirror host, not as deep links on www.gutenberg.org):

| Kind | Pattern | Notes |
|---|---|---|
| Generated UTF-8 text | `/cache/epub/{id}/pg{id}.txt` | Verified live on the PGLAF mirror, 4 Dec. 2026, for IDs 84, 2554, 1184, 35, and 1661 |
| Manual UTF-8 text (common) | `/files/{id}/{id}-0.txt` | Older layout; not every book has this exact name |
| Convenience URL on the main site | `https://www.gutenberg.org/ebooks/{id}.txt.utf-8` | Often redirects; treat as a human landing convenience, not a robot target |

**Mirror hosts from the official `MIRRORS.ALL` list**, retrieved 4 Dec. 2026 (Project Gutenberg, *MIRRORS.ALL*):

- `https://gutenberg.pglaf.org/` — Project Gutenberg, San Diego, "high-speed mirror," includes generated `cache/` files. This is the recommended runtime fetch host for the game.
- `https://mirror.cs.odu.edu/gutenberg/` and `https://mirror.cs.odu.edu/gutenberg-epub/` — Old Dominion University
- `http://mirror.csclub.uwaterloo.ca/gutenberg/` — University of Waterloo
- `http://www.mirrorservice.org/sites/ftp.ibiblio.org/pub/docs/books/gutenberg/` — UK Mirror Service
- `https://www.gutenberg.org/dirs/` — listed as the main ibiblio collection, still on the Gutenberg domain, so it is a poor choice for automated game clients

**Catalog feeds** (Project Gutenberg, "Offline Catalogs and Feeds"):

- CSV, updated weekly: `https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv.gz` (same path on mirrors). The copy pulled from `gutenberg.pglaf.org` for this research had a gzip header date of 8 Nov. 2026, with 79,769 rows (78,518 of type Text, 63,162 of those in English).
- XML/RDF, updated daily: the concatenated dump lives under `cache/epub/feeds/` (commonly `rdf-files.tar.bz2`; confirm the current filename on the feeds page before a harvest). Per-book `.rdf` files also live under `cache/epub/{id}/`.
- `GUTINDEX.ALL` is a plain-text accession list, updated at least monthly. It is **not** recommended as input to a database; use the CSV or RDF instead.
- MARC records, weekly on Sundays, in the same feeds collection.
- A weekly `txt-files.tar.zip` of all plain-text files is also offered, for people who want the whole collection at once.
- Catalog metadata is granted to the public domain (Project Gutenberg, "Information About Robot Access to our Pages").

Project Gutenberg metadata includes a **release date** (when they posted the ebook), not the original print publication year (Project Gutenberg, "Offline Catalogs and Feeds"). The `year` fields in `library_catalog_starter.json` are therefore our own, with unverified ones flagged.

**The main site can go down.** On 4 Dec. 2026, *The Register* reported that Project Gutenberg had been offline for more than two weeks after an 15 Nov. 2026 intrusion, and that the site had been ready to return days later while its university host was still reviewing a security checklist (Page). Policy pages on www.gutenberg.org and the PGLAF mirror were reachable during this research, but a live Gutendex query from the research box was not. The game must not depend on www.gutenberg.org being up. Bundle the starter shelf, and fetch "any book" requests from a mirror, with a funny librarian line when even the mirror fails.

### 1.2 Gutendex (catalog search API)

[Gutendex](https://gutendex.com/) is a third-party JSON API for Project Gutenberg metadata, documented as MIT-licensed and self-hostable (`github.com/garethbjohnson/gutendex`). No API key is required. The public docs say that for long-term use you should run your own server (Johnson).

Useful endpoints, from the official docs (Johnson):

- `GET https://gutendex.com/books` — paginated list, 32 results per page, default sort by popularity
- `GET https://gutendex.com/books/{id}` — one book
- Query flags: `search` (title and author), `ids` (comma-separated), `languages=en`, `copyright=false` (US public domain), `topic`, `mime_type=text/plain`, `sort`

The `formats` object maps MIME types to URLs, often pointing at www.gutenberg.org. **Rewrite those download URLs onto a mirror host** before the game fetches a file. Use `copyright=false` as a first filter, then still read the ebook header, because the catalog can be wrong (Project Gutenberg, "The Project Gutenberg License").

This research used the official CSV, not a live Gutendex query, to verify IDs. A `curl` to `gutendex.com` from the research box timed out (the name resolved to `198.18.0.1`). Treat live Gutendex availability as **unverified** from this box, and ship a bundled catalog snapshot so search still works if the public API is down. If the game will hit the public instance at all, be polite: identify a User-Agent with a contact address, cache results, and prefer a self-hosted copy if traffic grows.

### 1.3 Standard Ebooks (optional later edition, not the default fetch)

Standard Ebooks makes carefully formatted US-public-domain editions and dedicates "the entirety of each of our ebook files, including markup, cover art, and everything in between, to the public domain" (Standard Ebooks, "Standard Ebooks and the Public Domain"). They only accept works that have entered the US public domain, generally things published before 1 January 1931, and they note that US public domain is not the same as public domain everywhere (Standard Ebooks, "Collections Policy").

Their New Releases RSS/Atom feeds are open. **Most other feeds, including the full OPDS catalog, are a Patrons Circle (or equivalent) benefit** (Standard Ebooks, "Ebook Feeds"). The game should not lean on a patron-only feed.

A runtime fetch of a Standard Ebooks file is legally comfortable in the US (the files are dedicated to the public domain), but it is not the first path: the collection is smaller than Gutenberg's, the full machine catalog is gated, and we should not hammer a volunteer site. If we want their typography later, prefer a one-time download of the titles we need (their public GitHub repositories are a documented distribution path) and cache them with the starter shelf. I did not find a Gutenberg-style "humans only" ban; politeness still applies. Mark a full terms-of-service review of standardebooks.org as incomplete if we go beyond occasional, cached use.

### 1.4 Wikisource (fallback for a missing translation, not the default)

Public-domain works on Wikisource may be reused by anyone, and a transcription does not create a new copyright. Some Wikisource items are **licensed** (for example CC BY-SA) rather than public domain, and the reuser has to follow that license. Status is based on US law and is not guaranteed (Wikisource contributors). Wikimedia API etiquette still applies: a descriptive User-Agent with contact information, serial not parallel requests, and caching (Wikimedia, "API:Etiquette"; Wikimedia, "Wikimedia APIs/Content reuse"). Use Wikisource only when a title is missing from Gutenberg, and only after checking that page's license.

### 1.5 Open Library and Internet Archive lending (do not use for the in-game book files)

Open Library's APIs are fine for **discovery and metadata** (search, covers, edition records) if we ever want a richer card catalog. They ask that we register the app, send a User-Agent with an email, cache responses, avoid HTML scraping, and not use the API as a bulk data backend. Default rate limit: 1 request per second, or 3 with an identified User-Agent. Bulk use should go through monthly data dumps (Open Library).

**Lending is a different system, and it is not the public domain.** Internet Archive / Open Library loans of in-copyright scans are time-limited (often 1-hour or 14-day), may be DRM-wrapped with LCP, and require an archive.org account (Internet Archive). That is library lending, not a text the game may download, keep, page out, or redistribute. **Exclude borrowed/lendable in-copyright items from checkout.** A "Borrow" badge on Open Library is a stop sign, not a fetch URL.

Public-domain scans do also live on archive.org, but the catalog mixes those with restricted loans. Gutenberg (via a mirror) is the cleaner source for this feature.

### 1.6 Legal notes that have to travel with the feature

**US public domain is not world public domain.** Project Gutenberg is based in the United States and follows US copyright law. A work free in the US may still be restricted where the player is, and the opposite is also true. Gutenberg's standard header tells non-US readers to check their own country's laws before using the ebook (Project Gutenberg, "The Project Gutenberg License"; Project Gutenberg, "Project Gutenberg Permissions, Licensing and other Common Requests"; Project Gutenberg, "Terms of Use"). The game should show a short US-centric notice the first time a book is opened, and should flag titles that are especially likely to differ abroad (see the starter catalog's `us_pd_elsewhere_caution` field). *The Mysterious Affair at Styles* (Agatha Christie, 1920) is the sharpest case: it is public domain in the US, but Christie died in 1976, so many life+70 countries keep it until 2047.

**The Project Gutenberg trademark is not public domain, even when the book text is.** A Gutenberg ebook is "made out of two parts": the unrestricted book text, and the "non public domain Project Gutenberg trademark and license" (Project Gutenberg, "The Project Gutenberg License"). Two honest ways to ship text in the game:

1. **Keep the name and the full header.** Then the copy must stay verbatim (reformatting is all right), must keep the license attached, must show the 1.E.1 paragraph with a link to the license, and must not charge money for the work unless royalties are paid under 1.E.8 (Project Gutenberg, "The Project Gutenberg License").
2. **Strip the license and every reference to "Project Gutenberg"** from the body text. What remains, for a work not restricted by US copyright, is unrestricted in the US, and can be paged, truncated, and stored however the game needs (Project Gutenberg, "The Project Gutenberg License," sections 1.C and 1.E). Credit in an acknowledgements or colophon, with a link to the landing page, is appreciated and is **not** treated as trademark use (Project Gutenberg, "The Project Gutenberg License"; Project Gutenberg, "Project Gutenberg Permissions, Licensing and other Common Requests").

**Recommendation:** use path 2 for the Reading Channel (we will cut the text into pages and delete old ones, so we cannot honestly keep a verbatim "Project Gutenberg" copy on disk). Credit "Public-domain text; original posting at Project Gutenberg" plus the landing-page link, in the library's about screen and in each book's slip. Keep one untouched copy of the fetched file, including the header, only long enough to confirm the license and to honor 1.E.6 if we ever redistribute; we do not need to keep that copy after the header check. Never put the words "Project Gutenberg" on a shop screen, a paid DLC pack, or the box art.

**Works posted only with a copyright holder's permission are not ours to redistribute.** The catalog can be wrong; the header inside the file is the authority. If the header says the work is copyrighted and posted with permission, the game must refuse the checkout and have the librarian say so. A concrete example already in the Gutenberg catalog is Bruce Sterling's *The Hacker Crackdown* (ID 101), which is not on the starter shelf and must not be auto-fetched.

**"No sweat of the brow":** Gutenberg claims no copyright in its markup or typography, and neither can we, at least in the US (Project Gutenberg, "Project Gutenberg Permissions, Licensing and other Common Requests").

### 1.7 How the game should be polite (summary)

| Source | Runtime fetch in the game? | How to be polite |
|---|---|---|
| www.gutenberg.org | **No** (except a human "Open landing page" link) | Humans only; no scraping, no deep file links, no fake front end |
| Project Gutenberg mirrors (PGLAF first) | **Yes, one book per checkout**, after a header check | User-Agent with contact; cache in `user://`; retry slowly; one request at a time |
| Official catalog CSV / RDF | **Yes, preferably bundled** | Download the feed, don't crawl HTML |
| Gutendex | **Metadata / search only**, if up; prefer a self-hosted or bundled catalog | User-Agent; cache; `copyright=false`; rewrite file URLs to a mirror |
| Standard Ebooks | Optional, cached, later | Don't use patron-only feeds; don't hammer the site |
| Wikisource | Rare fallback | Check the page license; Wikimedia User-Agent and serial requests |
| Open Library / IA lending | **No for book files** | Metadata only, and never "Borrow" items |

**Preferred shipping plan:** bundle the 96 starter-shelf texts with the game (on the order of 50–80 MB; see storage math below). That is the kindest option for the archives, and it works when the campus is "offline." Live mirror fetches are for "request any book," and for a reread after the ink has faded.

## 2. The catalog

"All of them" is close to 75,000 books, and a little larger than that now. The official CSV snapshot dated 8 Nov. 2026 has 79,769 records and 78,518 texts. Shipping every one is neither kind to the archives nor useful in a first playable section. The design is two tiers.

### 2.1 The starter shelf (96 titles, all IDs verified)

The full list, with title, author, year, Gutenberg ID, genre, and in-game shelf, is in [`library_catalog_starter.json`](library_catalog_starter.json). Every ID was checked against the official `pg_catalog.csv` pulled from `gutenberg.pglaf.org` (file dated 8 Nov. 2026). **96 of 96 IDs verified. 0 unverified IDs.** A live Gutendex check was not possible from the research box.

Shelves in the Old Mill Square library, and how they lean toward what Issac likes:

| Shelf | Count | What is on it |
|---|---|---|
| Gods and Heroes | 17 | The *Iliad* and the *Odyssey* (Butler), the *Aeneid*, Ovid, Hesiod and the Homeric Hymns, Bulfinch's *Age of Fable*, the *Argonautica*, *Prometheus Bound*, the Oresteia, Sophocles, *Medea*, *The Bacchae*, Herodotus, *The Golden Ass*, Aesop |
| The Armory | 14 | *Le Morte d'Arthur*, *Idylls of the King*, *Ivanhoe*, Bulfinch's *Age of Chivalry*, Pyle's King Arthur, *A Connecticut Yankee in King Arthur's Court*, *Sir Gawain* (Weston prose and the Middle English text), Robin Hood, *The Song of Roland*, the *Mabinogion*, *The White Company*, *The Faerie Queene* vol. 1 |
| The River Road | 12 | *Treasure Island*, *The Count of Monte Cristo*, *The Three Musketeers*, *Kidnapped*, *Robinson Crusoe*, *King Solomon's Mines*, *The Call of the Wild*, *White Fang*, *Moby-Dick*, *The Last of the Mohicans*, *The Prisoner of Zenda*, *The Scarlet Pimpernel* |
| The Modern Prometheus | 15 | *Frankenstein* and *The Last Man*, Verne, Wells, *Jekyll and Hyde*, *A Princess of Mars*, *The Lost World*, *Flatland* |
| The Porfiry Stack | 16 | *Crime and Punishment*, *The Brothers Karamazov*, *Notes from the Underground*, the Sherlock Holmes novels and collections, Poe vol. 1, *The Moonstone*, *The Woman in White*, Father Brown, *The Mysterious Affair at Styles* |
| Required Reading | 22 | Austen, the Brontës, Dickens, Hawthorne, Twain, Wilde, Conrad, *The Great Gatsby*, Kafka's *Metamorphosis* (Wyllie/PG translation only), Shakespeare, *Paradise Lost*, Plato's *Republic*, the *Divine Comedy*, *Faust* Part 1, *Beowulf* (Gummere, not Heaney), *Don Quixote*, the *Canterbury Tales*, *Dracula* |

**Not on the shelf, on purpose:**

- *The Mists of Avalon* (Marion Zimmer Bradley, 1983) is still under copyright and cannot be included.
- *The Once and Future King*, the Heaney *Beowulf*, the Tolkien *Sir Gawain*, the Fagles / Lattimore / Fitzgerald Homer, and the Pevear and Volokhonsky Dostoyevsky are still under copyright (or are modern translations we do not have rights to). The starter shelf uses older, public-domain English versions instead, and the catalog notes say so.
- Frazer's *The Library of Apollodorus* was **not found** as an English Gutenberg text in the 8 Nov. 2026 catalog. It is omitted, not guessed.
- E. M. Forster's *The Eternal Moment, and Other Stories* (Gutenberg 72890, New York, 1928) does contain "The Machine Stops," and the header records a 1928 Harcourt publication, which is old enough for the US public domain. It is left off the starter shelf because Forster died in 1970, so the book is a poor default outside the US. A student can still request it; the librarian should give the US-only caution.
- Aristotle's *Nicomachean Ethics*, Gutenberg 8438, has no translator named in the catalog or in the opening of the file (the introduction is by J. A. Smith, and a bibliography lists many translators). It is omitted until someone confirms the translation.

Years in the JSON are in-game display years (first publication of the work, or of this English translation when the original is ancient). Fifteen of those years, or their translation years, are flagged `year_unverified` because this pass did not re-check them against a print colophon. IDs themselves are verified.

### 2.2 "Request any book"

At the desk, the student can search by title or author. The search should run first against the bundled catalog snapshot (the official CSV, trimmed to English `Text` records, or a Gutendex-shaped cache built from it). If the network is up, a live Gutendex query with `languages=en` can refresh hits.

On a request:

1. Show the card: title, author, language, Gutenberg ID, and a short "US public domain" or "Needs a closer look" badge.
2. If `copyright` is true, or the ebook header says the work is posted only with permission, the librarian refuses, kindly.
3. If it is a starter-shelf title, hand over the bundled copy (the walk can still happen, just shorter).
4. Otherwise the librarian walks to the back; the game fetches the plain text from the PGLAF mirror (see checkout, below).
5. Cap open checkouts (suggestion: 3) so a curious student cannot launch a hundred downloads. Extra requests become holds.

## 3. Checkout as gameplay

### 3.1 Where it happens

Harbor End already has **a public library in Old Mill Square** (`docs/research/harbor_end_town_map.md`). College Hill has the **Learning Commons**, which is the natural place for extra HarborNet reading terminals, not a second full stacks-and-desk scene.

**Recommendation:** the checkout conversation and the walk into the stacks happen at the Old Mill Square public library. The book then appears in the **Reading Channel**, a small CampusOS / HarborNet app on Jules's dorm PC, a Learning Commons terminal, or the phone. That matches the first-playable brief, where Jules's PC already talks to CampusOS (`docs/research/first_playable_gameplay_brief.md`).

The librarian's name is not canon yet. Suggestions for Issac / New Bot 1, in the Fable register: **Ms. Callie Ward** (a quiet Calliope joke), or simply "the librarian" until someone names her.

### 3.2 The beat

1. Jules talks to the librarian at the desk, or browses a visible shelf (the six starter sections above) and carries a book to the desk.
2. The librarian takes the request, makes a small remark, and **walks into the back** (the stacks, a cage of rolling shelves, or a clanking terminal that looks like it was installed by people who had just heard of electricity).
3. **That walk is the download.** Time it to the fetch: a bundled starter book is a short trip; a live request can stretch the walk, a ladder, a dropped cart, or a muttered argument with a card catalog. If the fetch finishes early, she still takes a second to stamp the slip. If it runs long, she calls from the back rather than freezing the scene.
4. She returns, hands over a **library slip** (or a punched card, Harbor-State orange and gold), and the Reading Channel shows a new book.
5. The slip has the title, a due date, a doodled Greek key border, and a line like "Property of the Old Mill Square Free Library, in the sense that the ink is only visiting you."

### 3.3 Due dates, holds, late fees, and rereads

These are jokes first, systems second.

- **Due date:** 14 in-game days, stamped in a serious official typeface. The book does not actually vanish at midnight. A day or two late, the librarian remembers. A week late, she is delighted to see you and will tell you so at length.
- **Late fees:** not real money. A small hit to librarian rapport, or a "copper drachma" paid in campus points, or standing still while she recites the overdue policy "in dactylic hexameter." Ties to the existing `qualify()` rapport code in the gameplay brief.
- **Holds:** if the student is already at the checkout cap, the librarian writes a hold slip and will "send a runner" (a HarborNet ping) when a slot is free.
- **Return:** the student can return a book early, which deletes the local pages and clears a checkout slot. The bookmark can stay, so a later checkout opens at the same place.
- **Reread after the ink fades:** checking the book out again is the only way to get deleted pages back. The librarian treats this as a perfectly normal, slightly smug transaction.

### 3.4 When the fetch fails

If the mirror is down, the phone is offline, or the header check refuses the file, the scene still resolves. The librarian comes back empty-handed and is funny about it, then offers to "leave a note for the night courier" (a retry later) or to press a bundled starter book into Jules's hands instead.

### 3.5 Librarian lines (Fable-style; for New Bot 1 to finish)

Walk into the stacks:

- "I'll just pop into the stacks. If I'm not back in a minute, assume the card catalog has eaten me again."
- "Don't follow me. The back room is protected by a filing system and one very principled ladder."

A long book (*The Count of Monte Cristo*, *The Brothers Karamazov*):

- "You'll want a stronger lamp. And a sandwich. And possibly a will."

*Frankenstein*:

- "Ah, the one the chemistry department keeps trying to 'correct.' We stamp it back into literature every semester."

*Crime and Punishment*:

- "People always think this one will make them late for supper. They're usually right, and not because of the page count."

A failed fetch:

- "The scroll hasn't arrived from Alexandria. Try again when the river fog lifts—or when the campus Wi-Fi does. Same weather, really."
- "Homer didn't have this problem, and he was blind. The invisible wires are having a sulk."

A copyrighted or permission-only title:

- "I can tell you the title. I cannot put it in your bag. Some authors are still using their words."

Late fees:

- "That'll be three copper drachmas, or you can stand very still while I recite the overdue policy in dactylic hexameter. Most people pay."

Coming back for vanished pages:

- "Back for the first half, are we? The ink went home to the gods. I'll send a runner."

None of this should feel mean, edgy, or occult. The librarian is pleased with her own jokes and pleased with anyone who actually reads.

## 4. The reader and the fading ink

### 4.1 What Issac asked, and how to read it

Issac's words: after the student finishes "half of the way past the start of a point into the book," "the other half starts deleting to save space or something."

There are two honest readings:

**A. Rolling window (recommended).** Once the reader is past the halfway point, the pages already *behind* them start disappearing from local storage. The game keeps a small window around the current page, fetches a few pages ahead, and discards what has been left behind. A reread of a vanished page means checking the book out again.

**B. The unread half vanishes (alternative).** Once the reader passes halfway, the *remaining* unread pages start deleting, from the midpoint forward or from the end backward, so the second half of the book eats itself.

**Recommendation: A.** It matches "save space," it rewards finishing a book instead of punishing it, and it still gives a reason to walk back to the desk. Reading B is a good joke for a rare **unstable imprint** (a later quest item, or a Hermes trick), not for the default library. A student who is halfway through *Frankenstein* should not lose the ending.

Be upfront about the storage: the space saved is small. The mechanic works because it feels like **ink fading**, or like **Hermes taking the pages back to the ledger**, not because a phone is out of room.

### 4.2 Paging, prefetch, and the bookmark

- Strip the Gutenberg header and footer *after* the license check (see 1.6). Split the remaining text on paragraph boundaries into pages of about **1,800 characters** (roughly 300 words, a comfortable phone or PC page). Do not cut in the middle of a word.
- Track `current_page` and `furthest_page`.
- Prefetch **N = 8** pages ahead of `current_page`. That is only about 14 KB and hides turn-page hitch.
- The bookmark file outlives the pages. It stores `gutenberg_id`, `current_page`, `furthest_page`, `total_pages`, `checked_out_at`, `due_day`, and a short title. It is never deleted by the ink-fade.

### 4.3 The deletion rule (recommended)

On every page turn, after the new page is marked read:

```
if furthest_page > total_pages / 2:
    for each stored page P where P <= furthest_page - KEEP_BEHIND:
        delete P from disk
```

`KEEP_BEHIND` of **10** pages lets the student flip back a little to catch a name without running to the desk. Pages in front of the reader are not deleted. Pages in the first half stay on disk **until** the halfway mark is passed; after that, the window starts walking forward and the early pages go.

When the student turns back onto a deleted page, the reader shows a faded leaf and a line such as: "This page has been returned to the stacks." A button, "Ask the library for a new copy," starts the checkout beat again. **Do not auto-download on scrollback.** That would undo the mechanic.

### 4.4 Where it lives on disk

Godot user data, not the project folder:

```
user://library/<gutenberg_id>/bookmark.json
user://library/<gutenberg_id>/meta.json          # title, author, total_pages, license_ok
user://library/<gutenberg_id>/pages/0001.txt
user://library/<gutenberg_id>/pages/0002.txt
...
```

Return, or a fresh checkout that replaces a faded copy, writes a new page set and keeps the bookmark.

### 4.5 Storage math (measured, 4 Dec. 2026)

Plain-text sizes on the PGLAF mirror, ``/cache/epub/{id}/pg{id}.txt` `, including the Gutenberg header:

| Book | ID | Bytes | About |
|---|---|---|---|
| *The Time Machine* | 35 | 204,384 | 0.20 MB |
| *Frankenstein* | 84 | 448,885 | 0.43 MB |
| *The Adventures of Sherlock Holmes* | 1661 | 607,606 | 0.58 MB |
| *Crime and Punishment* | 2554 | 1,202,773 | 1.15 MB |
| *The Count of Monte Cristo* | 1184 | 2,785,469 | 2.66 MB |

A typical novel on the shelf is **about 0.5 to 1.5 MB**. The monster is *Monte Cristo*, still only a couple of megabytes. Ninety-six starter texts, if they average 0.8 MB, are about **75 MB** bundled with the game, or less after a light compression pass. Deleting the first half of *Crime and Punishment* frees around 0.5 MB. That will not save a struggling install. **The fade is flavor**, and a reason to see the librarian again, in the same family as the "Hermes' Ledger" unlock joke already in the first-playable brief (`docs/research/first_playable_gameplay_brief.md`).

### 4.6 Godot 4 notes for Gamer Grok (no code in `godot_slice/`)

This is an outline only. Please don't run Godot against the project from this work, and please don't drop this into `godot_slice/` until you are ready in the gameplay phase.

- Use an `HTTPRequest` node with `use_threads = true`, a descriptive `User-Agent` header that includes a contact address, and a single in-flight request. Do not fire parallel downloads.
- Target `https://gutenberg.pglaf.org/cache/epub/{id}/pg{id}.txt` (or another official mirror), never a deep file URL on www.gutenberg.org.
- Write the raw bytes to a temp path under `user://library/<id>/`, read the header on a background thread, refuse permission-only works, then split pages and delete the raw file (or keep it only if you need an untouched copy for a "save a copy" option that still follows section 1.6).
- The reader itself is a Control: title, page label, body text, back/forward, bookmark. Turning a page updates `furthest_page`, prefetches, and runs the deletion rule.
- If CampusOS is offline, the Reading Channel should still open bundled books and already-fetched pages, and should say something human when a live request cannot go out, the way the Python lab already says "CampusOS offline" instead of freezing (`docs/research/first_playable_gameplay_brief.md`).
- Suggested sketch, not drop-in code:

```
# checkout.gd (sketch only)
func checkout(id: int) -> void:
    librarian.play("walk_to_stacks")
    if bundled.has(id):
        await fade_walk_short()
        install_from_bundle(id)
    else:
        var http := HTTPRequest.new()
        http.use_threads = true
        add_child(http)
        http.request(mirror_url(id), ["User-Agent: HarborNet-ReadingChannel/0.1 (contact: ...)"])
        var result = await http.request_completed
        if result[0] != HTTPRequest.RESULT_SUCCESS:
            librarian.play("empty_handed")
            return
        var text := result[3].get_string_from_utf8()
        if not license_ok(text):
            librarian.play("cannot_lend")
            return
        write_pages(id, split_pages(strip_header(text)))
    librarian.play("hand_slip")
    reading_channel.add_book(id)

func on_page_turned(id: int, page: int) -> void:
    var b := load_bookmark(id)
    b.current_page = page
    b.furthest_page = max(b.furthest_page, page)
    save_bookmark(b)
    prefetch(id, page + 1, 8)
    if b.furthest_page > b.total_pages / 2.0:
        delete_pages_through(id, b.furthest_page - 10)
```

## 5. Rewards and quest hooks

Keep this light in the first playable section. Reading is already the reward. A thin layer on top is enough:

- **Letters / Lore XP:** a small bump the first time a student finishes a chapter-sized chunk (every 40 pages, or a whole short book). Not a grind bar.
- **Librarian rapport** through the existing `qualify()` system. Returning on time, finishing a long book, or requesting something odd can all land a line and a gesture (Dramatic Bow, Shrug, Heroic Salute) from the expression wheel in the gameplay brief.
- **Hermes' Ledger flavor:** the same joke already used when the transit-log parser unlocks ("NEW ARTIFACT ACQUIRED... Hermes' Ledger") can name the fade. The pages go back to the messenger's ledger. No occult styling (`docs/research/first_playable_gameplay_brief.md`; `docs/research/darkness_tone_guide.md`).

Quest hooks, tied to the darkness-tone guide and the first-playable brief. These are suggestions, not new canon:

- **Finish *Frankenstein*:** unlocks a later lab beat, "The Thing You Made." The tool Jules is proud of gets reused in someone else's hands, which is the guide's "creator responsibility" idea and the already-sketched "Your Python Tool Learns Bad Habits" beat (`docs/research/darkness_tone_guide.md`).
- **Finish *Crime and Punishment*:** a prompt to open the **Name Log** and write down one person a HarborNet stunt actually touched, by name, not as a number (Theme A / Theme E in the same guide).
- **Finish the *Odyssey*:** a Harbor End "get home after curfew" wander, using the town's shortcuts and, later, parkour. Humor first.
- **Finish *Le Morte d'Arthur* or *Ivanhoe*:** a chance to re-swear the white-hat "knight's oath" the tone guide already connects to Jules breaking and remaking his own code.
- **Prometheus Bound** or the *Frankenstein* subtitle, *The Modern Prometheus*: a name the VR or arcade later can steal for a fire-thief boss, as the tone guide already allows.

Do not pull adult or self-harm-adjacent content out of *Witnessed*. The game uses Issac's books for their themes only, the same way the tone guide already says.

## 6. What this document is not

- Not a change to `godot_slice/`, `campus_os/`, `docs/designs/`, or the root README.
- Not a commit, a push, a Godot run, or an install into the project.
- Not a request to crawl www.gutenberg.org from the shipped game.
- Not permission to include *The Mists of Avalon* or any other in-copyright book.

## Works Cited

Internet Archive. "Borrowing From The Lending Library." *Internet Archive Help Center*, [help.archive.org/help/borrowing-from-the-lending-library/](https://help.archive.org/help/borrowing-from-the-lending-library/). Accessed 4 Dec. 2026.

Johnson, Gareth B. "Gutendex." *Gutendex*, [gutendex.com](https://gutendex.com/). Accessed 4 Dec. 2026.

Open Library. "APIs." *Open Library*, last edited 25 Nov. 2026 by AgentSapphire, [openlibrary.org/developers/api](https://openlibrary.org/developers/api). Accessed 4 Dec. 2026.

Page, Carly. "Project Gutenberg Stuck Offline after Vandal Turns Book Pages into Smut Link Farm." *The Register*, 4 Dec. 2026, [www.theregister.com/security/2026/12/04/project-gutenberg-stuck-offline-after-vandal-turns-book-pages-into-smut-link-farm/5314326](https://www.theregister.com/security/2026/12/04/project-gutenberg-stuck-offline-after-vandal-turns-book-pages-into-smut-link-farm/5314326). Accessed 4 Dec. 2026.

Project Gutenberg. "Information About Robot Access to our Pages." *Project Gutenberg*, [www.gutenberg.org/policy/robot_access.html](https://www.gutenberg.org/policy/robot_access.html). Accessed 4 Dec. 2026.

Project Gutenberg. "Mirroring How-To." *Project Gutenberg*, [www.gutenberg.org/help/mirroring.html](https://www.gutenberg.org/help/mirroring.html). Accessed 4 Dec. 2026.

Project Gutenberg. *MIRRORS.ALL*. [www.gutenberg.org/MIRRORS.ALL](https://www.gutenberg.org/MIRRORS.ALL). Accessed 4 Dec. 2026.

Project Gutenberg. "Offline Catalogs and Feeds." *Project Gutenberg*, [www.gutenberg.org/ebooks/offline_catalogs.html](https://www.gutenberg.org/ebooks/offline_catalogs.html). Accessed 4 Dec. 2026.

Project Gutenberg. "The Project Gutenberg License." *Project Gutenberg*, [www.gutenberg.org/policy/license.html](https://www.gutenberg.org/policy/license.html). Accessed 4 Dec. 2026.

Project Gutenberg. "Project Gutenberg Permissions, Licensing and other Common Requests." *Project Gutenberg*, [www.gutenberg.org/policy/permission.html](https://www.gutenberg.org/policy/permission.html). Accessed 4 Dec. 2026.

Project Gutenberg. "Terms of Use." *Project Gutenberg*, [www.gutenberg.org/policy/terms_of_use.html](https://www.gutenberg.org/policy/terms_of_use.html). Accessed 4 Dec. 2026.

Standard Ebooks. "Collections Policy." *Standard Ebooks*, [standardebooks.org/contribute/collections-policy](https://standardebooks.org/contribute/collections-policy). Accessed 4 Dec. 2026.

Standard Ebooks. "Ebook Feeds." *Standard Ebooks*, [standardebooks.org/feeds](https://standardebooks.org/feeds). Accessed 4 Dec. 2026.

Standard Ebooks. "Standard Ebooks and the Public Domain." *Standard Ebooks*, [standardebooks.org/about/standard-ebooks-and-the-public-domain](https://standardebooks.org/about/standard-ebooks-and-the-public-domain). Accessed 4 Dec. 2026.

Wikimedia. "API:Etiquette." *MediaWiki*, [www.mediawiki.org/wiki/API:Etiquette](https://www.mediawiki.org/wiki/API:Etiquette). Accessed 4 Dec. 2026.

Wikimedia. "Wikimedia APIs/Content reuse." *MediaWiki*, [www.mediawiki.org/wiki/Wikimedia_APIs/Content_reuse](https://www.mediawiki.org/wiki/Wikimedia_APIs/Content_reuse). Accessed 4 Dec. 2026.

Wikisource contributors. "Wikisource:Reusing Wikisource content." *Wikisource*, [en.wikisource.org/wiki/Wikisource:Reusing_Wikisource_content](https://en.wikisource.org/wiki/Wikisource:Reusing_Wikisource_content). Accessed 4 Dec. 2026.
