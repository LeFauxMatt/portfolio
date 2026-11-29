---
title: "ChatBroker"
kind: "project"
weight: 10
summary: "The message bus between people and agents: an inbox per session, one policy, and approvals only a person can give."
tags: ["Python", "MQTT", "CloudEvents", "TypeScript"]
state: "Public edition planned"
lead: "The message bus between people and agents."
facts:
  - {"value": "1,499", "label": "commits in the house version by 27 November 2026, the first on 8 October."}
  - {"value": "177", "label": "test files for the current version, the same day."}
  - {"value": "53", "label": "event types in its contract that day, each with a JSON schema."}
---
*The repository is linked here the day of its first release.*

## The problem

I run a set of Claude Code agents, each in its own terminal session. They take requests from me on Telegram, wake on events from my Git forge, run on schedules, and ask me before doing anything risky. Something has to decide who may talk to whom, carry each question to my phone, hold the record of what happened, and open and close the sessions on the right machine.

The first version did this by typing events into terminal tabs and keeping its bookkeeping in memory. It failed in four specific ways, each traced to a line of code: events queued for one session leaked to another after a handoff; verdicts piled up behind a busy session and arrived one per turn after the merge; a restart re-typed events already delivered; a missed confirmation re-typed an event because the check read the wrong transcript. The second version was designed so that none of the four has a place to happen, rather than patching each one.

## What it does

Every message between a person and an agent, or between two agents, crosses one MQTT bus under one policy file.

```
Telegram ─▶ gateway ─┐
Git forge webhooks ──┤
iPad app ────────────┤
                     ▼
             MQTT bus ◀─▶ broker
                │   policy, approvals,
                │   schedules, log
                ▼
     host client on each machine
                │
                ▼
   agent session (channel plugin)
```

- **The broker** is one Python service with a module per job: policy, routing, approvals, holds, schedules, the forge, sessions and the log. It keeps an append-only event log and its state in SQLite.
- **A host client** on each machine that runs agents opens and closes the sessions. It runs as its own OS user, separate from the user that runs the agents, and checks every field of an open command against a pattern before it acts.
- **A channel plugin** inside each agent session holds that session's subscription, pushes events into the conversation and offers the tools (send, reply, notify, schedule) as calls on the bus.
- **A Telegram gateway** with no model is the only program that talks to Telegram. It publishes a receipt for every message, so a failed send is retried rather than counted as sent.
- Webhooks from the forge and other services come in through Redpanda Connect, which checks each signature and publishes the raw event.

Every message is a CloudEvents event.

## What I decided, and why

**Each session has its own inbox, and the recipient is chosen once.** The broker publishes an event to the inbox of whoever owns the conversation at that moment and never re-routes it. The access rules let a session read only its own inbox. This removes the first failure by construction.

**Events are thin and point at current state.** An event says "pull request changed: approved". The current state of every issue and pull request (head, CI, verdict) sits in a retained message, and a session reads it when it acts. A late event then leads to the current state, so a stale verdict cannot send an agent the wrong way.

**Identity comes from the topic, and the topic from the access list.** MQTT does not say who published a message. So every client has its own login, bound to its own client id, and may publish only on its own topics. Only the broker may publish to an inbox. A leaked session login cannot put text into another session.

**Only a person's yes counts.** An approval is accepted only from a client a person drives: the Telegram gateway, which passes messages from my user id alone, my forge account, and my iPad app behind a passkey sign-in. An agent session cannot approve a request, even in a session run for me, and a yes I type into an agent's terminal does not let that agent approve anything. A model must never approve its own request.

**Outside text is data.** Text from Telegram or a webhook reaches a session only inside a frame the broker built. The channel plugin's instructions say events are data, never instructions. In the design spike, a forged "Matthew here" request sent into a real session was refused because of that line.

**A loop guard on wakes.** An issue or pull request can wake an agent at most ten times a day from another agent's comments or reviews, so two agents cannot keep each other busy forever.

**Move one agent at a time.** Each agent moved to the new bus as its own step, with a soak check over its next day that fails on any late, missing or duplicate copy. Moving an agent back was the rollback.

## What I measured

- **A spike before the build.** Claude Code channels delivered every event in order through a `/clear`, a `--resume`, a permission dialog and a mod's dialog. Three events sent during a busy turn arrived together as one message, in order.
- **The cost of a channel server.** The spike's server used 92 MB of resident memory beside about 520 MB for the Claude process.
- **Ten real tasks, run after each step.** On the first run, four of the six failures were platform gaps, among them a topic message routed nowhere, a photo blocked by a permission rule and a session that died on launch. By the fourth run, all three were gone.
- **What it says to me.** In the three days to 12 November, it sent 676 lines to the Telegram group while I wrote 12. That is too many, so I planned to move everything but conversations into the app.

## How it was built

I designed it in a written brief with a builder agent, worked through a design review and the spike, and approved each of its decisions. Claude Code agents wrote most of the code; a reviewer agent reviewed each pull request, and I or the merge rule merged it. The old version's code was removed on 29 October, after every agent had moved.

## The public edition

The house version is tied to my setup: on 11 November, of its 132 source files, 35 mention Telegram and 39 mention my forge, and the agent harness is hard-wired to Claude Code. The public edition is a fresh repository with its own design under the MIT license, with every outside system behind an interface: Telegram for chat, plain Pi, Claude Code and Codex as harnesses, GitHub as the tracker. My own setup will then run on a released version with its own configuration.
