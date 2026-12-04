---
name: book-launch-check
description: Use before uploading or publishing a self-published book on Amazon KDP or IngramSpark, or when the user asks whether a book is ready to launch. Builds one listing record, checks it, and walks a short manual gate so the book goes up once with no re-uploads.
---

# Book launch check

A book should go up **once**, complete. Every re-upload costs a retailer review (KDP can take up to
72 hours, IngramSpark a revision and a new proof), and a wrong spine or a late description change
means redoing everything built on top of it. This skill is the stop before the first upload: one
record, a set of checks a script can run, and a short gate only a person can confirm.

It checks. It does not write the book, fill in retailer forms, or press Publish.

## 1. Build the listing record

Everything the retailer forms will ask for lives in one file, `listing-record.json`, and every form
is copied from it. Copy `record-template.json`, then fill it with the user:

- Ask for what they already have (a draft listing, a spreadsheet, the manuscript's title page) and
  read it rather than interviewing them field by field.
- Never invent a value. A field the user hasn't decided stays empty (`null` or `""`) and the check
  will flag it. Delete the keys for formats that are not being launched.
- `descriptionHtml` is the description exactly as it will be pasted, tags included.
- `printCostUsd` and `royaltyRate` come from KDP itself: the pricing page of the draft shows the
  printing cost and royalty for the price typed in, and KDP's "Printing cost" and "Paperback
  royalty" help pages give the tables. KDP pays a lower rate on low-priced print books, and the
  figures change, so do not rely on memory. If you cannot open KDP, ask the user to read both
  numbers off the draft's pricing page, and leave the fields empty until they do.
- `print.<format>.interiorPages` is the page count of the final interior PDF.
  `coverBuiltForPages` is the page count typed into the cover calculator when the wrap was made.
- `aiDisclosure` is answered truthfully for text, images and translation: `none`, `assisted`
  (AI helped edit, brainstorm or check the user's own work) or `generated` (AI produced the words,
  images or translation, however much they were edited afterwards). KDP asks this on every title
  and requires AI-generated content to be declared. If the user is unsure which applies, read
  KDP's content guidelines with them. Do not help anyone understate it. A book with no
  translation, or no images, answers `none` for that part.
- `ebookSoldElsewhere` is `true` if the whole ebook is sold or given away anywhere but Amazon,
  including to newsletter subscribers. A short sample does not count.

`examples/example-record.json` shows a finished record.

## 2. Run the checks

If you can run code:

```
python3 scripts/check_record.py listing-record.json
```

Show the user the script's report as it is. If you cannot run code, apply the same checks by
reading the record against the list in section 5, and say that you checked by hand.

Fix each fail with the user, in the record, and run it again. A warning is a decision: say what it
means and let the user keep or change it. Do not edit the script to make a check pass.

## 3. Respect the freeze order

Each thing must be final before anything that contains it is made. When a fix changes something
earlier in this list, say what downstream now has to be remade:

1. Title, subtitle, author name, series, trim size, ISBNs.
2. Anything the book links to: a reader sign-up page, a free bonus, review links. Live and tested.
3. The front cover, final choice made.
4. The interior with its final front and back matter, and so its page count.
5. The print cover wraps, built from that page count. Retailers size spines differently, so an
   IngramSpark wrap comes from IngramSpark's template, not from the KDP one.
6. The listing record, then every retailer form copied from it in one pass.

## 4. The manual gate

The script cannot see these. Ask the user to confirm each one, and look yourself where you can
(open the PDF, read the back matter, view the cover small). The book is ready only when every
automatic check passes **and** every item here is confirmed.

| Item | What "confirmed" means |
|---|---|
| Cover is final | Chosen from at least two different directions. Still readable as a thumbnail about 160 px wide. Looks at home beside the top results for the book's main search phrase. Nothing else will be made from an earlier version. |
| Interior is final | Front and back matter in every edition. Every link opened, every QR code scanned with a phone. Copyright page carries the right ISBN for that edition. The ebook does not point at a print-only page or the reverse. |
| Previewed | Each file checked in the retailer's own previewer or a proof, start to finish, not only page one. |
| Forms filled from the record | Each retailer draft filled and saved from the record before files are attached. On IngramSpark, save the description first: new files lock the listing until the proof is approved. |
| Rights and declarations | The user holds the rights to every word and image, including any AI-generated cover art under its tool's terms. The AI answers in the forms match the record. |
| After-live plan | Written down: record the ASINs or retailer ids, check the live listing against the record, link the editions together, and whatever marketing depends on the book being live. |

## 5. What the script checks

- Title, author, formats, imprint, series number.
- ISBN-13 check digits, and that no two formats share one.
- Description: at most 4,000 characters with tags, only tags KDP accepts, no links, emails or
  emoji; warns on claim words (bestselling, #1, guaranteed) and on price or availability wording.
- Keywords: 7 slots, 50 characters each, no promotional or claim words, no repeats.
- Categories: 3 for the ebook and 3 for print.
- Prices: ebook inside KDP's 70% band ($2.99 to $9.99); print royalty per copy from the price,
  rate and printing cost, failing a loss and warning under $2; hardcover above paperback.
- Print files: page count inside KDP's limits, the wrap built for the interior's final page count,
  spine text only from 79 pages.
- Declarations: AI disclosure answered, DRM and KDP Select decided, Select not combined with
  selling the ebook elsewhere, every praise quote traceable to a source.

Retailer rules change. When a check and the retailer's current help page disagree, the help page
wins: tell the user, and follow it.

## 6. Report

End with a short verdict in plain words:

- **Ready** or **Not ready**, and why in one line.
- What is left, as a numbered list in the order to do it (freeze order).
- What the user must still confirm from the manual gate.

Never tell the user a book is ready while a fail or an unconfirmed gate item remains.
