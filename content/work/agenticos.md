---
title: "AgenticOS"
kind: "project"
weight: 20
summary: "An iPad app for answering and directing agents: an inbox of what waits on me, a page per agent, a page per project."
tags: ["SvelteKit", "TypeScript", "SQLite", "MQTT"]
state: "Public edition planned"
lead: "An iPad app for answering and directing agents, built by the agents in their first unattended run."
---
*"AgenticOS" is what I call it at home; the name is taken publicly, so the public edition will get its own.*

## Facts

- Planned on 29 October 2026 and started by the agents on 2 November.
- All 73 of its planned items were closed by 12 November.
- The design prototype went through more than 100 versions, each one approved by me before the agents built it.

## The problem

To see what an agent was doing, I had a status pane beside my terminal, or a remote shell from my phone into its session. Neither works from a couch. Its questions reached me on Telegram, mixed in with every notice it sent. I wanted to sit with an iPad, see what was waiting on me, and answer it.

## What it does

- **An inbox of what waits on me.** Every question, every merge that is mine and every list of steps only I can do, each with its options as buttons. The suggested option is marked, and one button takes every suggestion after a confirmation.
- **Conversations.** I can start a conversation with any agent from its page and read its replies in the app.
- **A page per agent.** What it is running now, its open issues and pull requests, its skills, a timeline, and a year of its sessions drawn like a contribution graph.
- **A page per project**, with its phases and issues on a timeline.

It is laid out for iPad landscape, with a list on the left and the detail on the right, and collapses to one pane on a phone. It installs as a home-screen web app.

## What I decided, and why

**The app decides.** An answer I give in the app is my answer, proven by a passkey sign-in and recorded by the broker under the app's own login. Telegram keeps its buttons as a fallback, and the first answer from either wins. This was the one change to the trust model: until then, no screen an agent could read was allowed to approve anything. The app can, because its login lives on its server where no agent session can read it.

**No new API on the broker.** The app's server speaks MQTT to the broker with its own login, like any other client. Browsers never see the bus; the server pushes updates to the page over server-sent events. The app never reads the broker's databases directly.

**Its own state is disposable.** The app keeps one SQLite file of the events it has seen, and can lose it. Everything else comes from the broker's retained state and a read-only account on my forge.

**Stack.** SvelteKit with Svelte 5, TypeScript, Tailwind and shadcn-svelte, Drizzle on SQLite, Auth.js with my own OpenID Connect provider, Vitest and Playwright. I set Next.js and a FastAPI and HTMX stack aside.

**Colors as tokens.** Every color is a CSS variable and a theme is one file. A CI check fails the build on a raw color in a component.

**Design first.** Before any code, a clickable HTML prototype with mock data, revised on my comments until I approved it, then frozen. What the prototype shows is the floor the build must meet.

## How it was built

This was the first plan the agents ran unattended. The homelab manager agent built it phase by phase from a plan issue, with a budget of ten pull requests or ten hours per phase. The app's repository was in the first merge tier from day one, so a pull request the reviewer agent approved, with CI green, was merged and deployed without me, at night if need be. Changes to the broker or the deployment stayed mine to merge.

My part was the design. I marked up the prototype from the iPad, often with a screenshot of another app ("something like this"), approved a version, and the agent built against it.

## What changed once I used it

- **The feed became a queue of decisions.** The first design had a home feed of everything that happened. In use, the only thing I wanted from it was what waited on me.
- **Steps for me became their own card.** Agents often ended with "the rest is yours: copy this, run that". That is not a question with options, so nothing showed it. It became a card with a checkbox per step and one Done button that tells the agent to carry on.
- **Two screens became one.** The decisions queue and the conversation list grew alike, so they merged into one inbox with two filters.

## What went wrong

- **Design asks made in chat were lost.** While using the app I asked the agent for changes in conversation. Over one evening, 16 of those messages each became an issue and a merged change, and none reached the frozen design. The next pass against the prototype would have undone them. Now an ask made in use is recorded as a design decision where the design is read.
- **The iPhone layout.** A fixed full-screen shell left the tab bar about 59 points short of the bottom of the screen on my phone, every time. The first diagnosis was wrong; I reported what I saw, the agent reverted the change first, then measured.
- **A keyboard fix I asked for broke the layout,** collapsing the message area even with the keyboard closed. I had it reverted and kept the idea for later rather than ship it untested.

## What is not done

The app cannot show or send images yet, and a conversation started on Telegram is read-only in it. Both are planned.
