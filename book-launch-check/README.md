# Book launch check

A free skill for Claude from PubHatch. Run it before you upload a book to Amazon KDP or
IngramSpark. It builds one listing record with you, checks it with a script, and walks a short
manual gate, so the book goes up once instead of being re-uploaded.

## Install

- **Claude (claude.ai or the desktop app):** open Customize, then Skills. Press +, choose Create
  skill, then Upload a skill, and pick `book-launch-check.zip`. For the script to run, turn on
  code execution under Settings, then Capabilities; without it Claude does the same checks by
  reading.
- **Claude Code:** unzip into `~/.claude/skills/` (or your project's `.claude/skills/`).

Menus move. If these have, search Claude's help for "use skills in Claude".

## Use

Say "run the book launch check on my book" and give Claude what you have: a draft listing, your
description, prices, page count. It will tell you what is missing and what to fix first.

## What it does not do

It does not write your book, log in to anything, fill in retailer forms, or publish. It makes no
promise about sales. Retailer rules change: where this skill and the retailer's help page disagree,
the help page wins.

Made by PubHatch from the launch checklist we run on our own books. Free to use and share
unchanged. No warranty.
