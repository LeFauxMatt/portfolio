---
title: "Stardew Valley mods"
kind: "project"
weight: 50
summary: "Framework and storage mods for Stardew Valley, in C# on SMAPI, kept up across game updates."
tags: ["C#", ".NET", "open source"]
state: "On GitHub"
lead: "A family of framework and storage mods for Stardew Valley, written in C# on the SMAPI modding API, open source under MIT and kept up across game updates."
---
*On GitHub: [LeFauxMatt/StardewMods](https://github.com/LeFauxMatt/StardewMods), with the newer mods in their own repositories.*

## Facts

- The main repository started on 31 December 2020 and holds 812 commits.
- It has 31 stars and 43 forks.
- Better Chests alone has 68 releases in its changelog, from 1.0.0 in February 2022 to 2.18.6 in December 2024.

## The mods

The main repository lists 11 mods. The ones that carry the most:

- **FauxCore**, the shared framework under all of my other mods.
- **Better Chests**, a framework that adds features to chests: craft from chests, auto-organize, search, sort, stash to chest, resize, carry a chest, and more. Its options inherit by level, from a default chest down to a single chest, and the lowest level wins.
- **Expanded Storage**, a framework for adding new types of chests to the game.
- **Custom Bush**, a framework for custom bushes that work like the tea sapling.
- **Toolbar Icons**, shortcut icons for other mods' hotkeys and commands, with a public API other mods call.
- Smaller mods: Garbage Day turns the town's trash cans into chests, Helpful Spouses has your spouse do morning chores, Easy Access, Find Anything, Crystalline Junimo Chests and Sprite Patcher.

## What I decided, and why

**Frameworks over one-off mods.** Most of these are frameworks: they give other mods and content packs a way to add chests, bushes or toolbar icons without writing their own code. A shared core library keeps common services in one place across the mods.

**Integration with the mods players already run.** Better Chests applies its chest categories to the Automate mod, and works with Better Crafting.

**Keeping up with the game.** A mod breaks when the game or the modding API changes. The changelog records the move to game version 1.6 and .NET 6, and later updates for 1.6.10 and its SMAPI release.

**Translations by the community.** Each mod carries translation files and a status table per language, with translations contributed by others.
