# Book Launch Check

A free skill for Claude from [PubHatch](https://www.pubhatch.com). Run it before you upload a book
to Amazon KDP or IngramSpark. It builds one listing record with you, checks it with a script, and
walks a short manual gate, so the book goes up once instead of being re-uploaded.

The skill is the [`book-launch-check`](book-launch-check) folder. Install steps, what it checks and
what it does not do are in [its README](book-launch-check/README.md).

**What the script checks:** ISBN-13 check digits and reuse, description length, tags, links and
unprovable claims, the seven keyword slots, categories, ebook price band, print royalty per copy
after printing, page counts, whether the cover wrap was built for the final page count, spine text,
AI disclosure answers, DRM, and KDP Select against selling the ebook elsewhere.

**What it does not do:** write your book, log in to anything, fill in retailer forms, or publish.
The script uses the Python standard library only and never touches the network.

**Download, no sign-up:** [book-launch-check.zip](https://github.com/pubhatch/book-launch-check/raw/main/book-launch-check.zip). Upload it in Claude (Customize, then Skills, then +, then Upload a skill), or unzip it into `~/.claude/skills/` for Claude Code.

**How it was built:** Claude Code turned our own pre-upload checklist into the SKILL.md and wrote the checker script. A second Claude Code session, with no context, then tried to break the script; it found crashes on wrong-typed input and some wrong results on edge cases, which were fixed before release.

Not affiliated with Amazon, IngramSpark or Anthropic. Free to use and share unchanged. No warranty.
