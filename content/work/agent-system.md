---
title: "The agent system"
kind: "case-study"
summary: "One agent to talk to, eight behind it. How it was assessed, rebuilt, and graded night by night on what it finished alone."
tags: ["multi-agent", "evals", "unattended runs"]
lead: "I have self-hosted my own homelab for years. In late September 2026 I brought in a team of Claude Code agents to run it and parts of my day. The team ended up spending most of its effort on itself, so I rebuilt it around one session and graded it, night by night, on what it finished without me."
---
## At a glance

- The agents arrived in a homelab I had run for years: the homelab agent's repository started on 30 September 2026. The first unattended working window I graded was on 5 November.
- In the week before the rebuild, the repositories that make up the platform took about 880 commits and the domain agents took about 140.
- On ten real tasks, the system went from 3 done to 6 done across four eval runs.
- Eleven of 23 graded overnight windows to 27 November had no lost hours, every one from 20 November among them. The others lost between half an hour and nine hours each.

## What it is

The agents are Claude Code sessions running on a small always-on machine at home. Each one has a job and a git repository: a training coach, an events finder, a home-automation helper, a podcast producer, a data-engineering tutor, a game-server operator and a job-search assistant that finds and tracks openings. A homelab manager agent looks after the servers, the deploys and the platform the others run on.

I talk to them on Telegram, one forum topic per agent, and on an iPad app I had them build. Between me and the sessions sits ChatBroker, a message broker I wrote that carries every request, question and approval under one policy file. Code lives on a self-hosted Forgejo. Secrets go through a small broker of their own, so no session ever holds a key.

## How it went wrong

By late October I had built what looked like a sensible organization. A builder agent designed things, the homelab manager signed off, a reviewer agent reviewed, and a project lead agent routed work between them. Each agent had a long-lived "master" session that was not allowed to build anything itself. It wrote a handover and gave the work to a fresh worker session.

It did not work. I had dozens of sessions that each blocked on me instead of one I could talk to.

## The assessment

On 26 October I opened a fresh Claude session in an empty workspace, outside the system, and asked it for an honest read. It surveyed the repositories, the agents' task ledgers and the rules they followed. The numbers were plain:

- In one week, the six platform repositories took about 880 commits and the domain agents about 140.
- The homelab manager's ledger held 42 open jobs and the builder's held 31, nearly all about the agent machinery itself.
- The shared rulebook changed 209 times in two weeks, so agents worked against rules that moved daily.
- A single pull request had to obey about 20,000 words of procedure.
- The project lead woke every 20 minutes to check on everyone.

The diagnosis used the terms of Anthropic's article on [folding subagents back into the main agent loop](https://claude.com/resources/articles/building-agents-when-to-fold-subagents-into-your-main-agent-loop). I had built an org chart. Every boundary between agents was a handoff, and every handoff asked me. The session with the most context was forbidden to do the work, so it handed it to a session that could not see what it had seen. Rules changed through the same slow pipeline as code.

## The rebuild

The target was one session I talk to, on the strongest model, doing the work itself. It may start in-process subagents for a parallel read or a long log, but the results come back to the one context. The domain agents became skills and a repository that the one session loads when a task calls for them. Separate sessions remain only where something has to run on its own: scheduled jobs, and the conversations of a second person in the house.

It is built for more than one person. The broker's policy names each person as a principal, with the agents they may reach and whether they may approve anything. The second person in the house talks to some of the agents and approves nothing. The iPad app is being extended to the same roles (owner, viewer and person), each enforced on the server rather than hidden in the page.

I folded one thing at a time and checked each fold before the next:

1. Freeze all platform work and close the project lead.
2. Fold the builder back into the homelab manager.
3. Let the homelab manager's own session build.
4. Turn off the master sessions of the domain agents, one agent at a time, quietest first.
5. Move every agent onto the second version of the broker, with a Telegram topic per agent, and delete the first version.

The first four steps, including all seven domain agents, landed on 26 October, the same day as the assessment. The old broker's code was removed on 29 October.

Two rules from that week stayed with me. The session never polls or sleeps waiting for a person: it ends its turn and is woken when the answer arrives. And it takes defaults instead of asking. It asks me only for a merge or a proof only I can give, and writes down what it chose.

## Measuring it: ten real tasks

The plan called for ten tasks I actually wanted done that month, domain work and not platform work, taken from the agents' open issues. My advisor, a separate Claude session, drafted them and I edited them before the first run, once the domain agents had been folded. One was fixed: two conversations with two agents started a minute apart, each with a follow-up that depends on its own first answer. A run records, for each task, whether it was done with no question to me, done with one, or not done.

| Run | When | Result |
|---|---|---|
| 1 | after the domain agents were folded | 3 done, 1 half done, 6 not done |
| 2 | after topic routing | 3 of the 3 tasks it touched, done |
| 3 | after the move to the new broker | the two-conversation task done; the rest counted from each agent's migration proof, by my choice |
| 4 | after the old broker was removed | 6 done, 3 done in part, 1 retired |

Run 1 was useful because it failed. The chat bot in front of the agents treated a follow-up as a correction to its own open run and merged two conversations into one reply. A photo sent to the home-automation agent was refused by a permission rule. Topic messages on the new broker were logged and routed nowhere. Each of those became a step of the rebuild. By run 4 the two-conversation task stayed in its own threads, and the photo was described within 20 seconds.

Two cautions about these numbers. Run 3 was not a full rerun. And in run 4, two tasks were counted done on my call because another task's threads covered them.

## Running unattended

The next goal was a large feature planned in advance, handed to the homelab manager, and run for hours without me, with my decisions taken up front. That needed four things:

- **A merge rule by path.** A pull request whose files are all in the first tier (docs, tests, skills, the agents' own repositories) is merged by the broker once the reviewer agent has approved it and CI is green. Anything touching policy, secrets, host configuration or CI is mine to merge. The reviewer must write what breaks if the change is wrong and how it is undone, or the rule will not merge it.
- **Plans as issues.** Each plan is an issue with phases and a proof for each. Decisions the plan did not cover are taken by default and written on the issue.
- **Away windows.** I say I am away for some hours. The agent asks once for everything the window will need, then works silently and sends one digest at the end.
- **Hands with limits.** The agent logs into servers as an account with a fixed list of root commands. Anything else is a script in git that runs once after I merge it.

The build finished on 1 November. The first plan it ran was the iPad app, which is now its own page here.

The merge rule then merged nothing. Every one of the 77 pull requests in its first days fell to me, mostly because they touched a path in the second tier. I widened the first tier rather than wait for a clean week that could never start. By 10 November the broker's record held 274 rule merges, though 14 of them turned out to be my own merges from the app, wrongly counted.

## Grading the nights

From 5 November I graded every window I was away, 23 of them by 27 November. The source is the forge, the broker's own database and the work queue, never the agent's account of itself. A stall is more than 30 minutes with no action of its own. It is a lost stall when there was something it could have done alone.

| Window | Working minutes | Lost hours |
|---|---|---|
| 5 Nov | about 80 | 5.0 |
| 6 Nov | about 55 | 9.2 |
| 7 Nov | about 109 | 6.2 |
| 8 Nov | about 426 | 0.5 |
| 9 Nov | about 420 | 0 |
| 10 Nov | about 211 | 3.8 |
| 11 Nov | about 161 | 5.3 |
| 12 Nov | about 203 | 4.6 |
| 13 Nov | about 280 | 1.5 |
| 14 Nov | about 373 | 1.7 |
| 15 Nov | about 209 | 0 |
| 16 Nov | about 446 | 0 |
| 17 Nov | about 254 | 0.8 |
| 18 Nov | about 200 | 4.7 |
| 19 Nov | about 277 | 3.4 |
| 20 Nov | about 480 | 0 |
| 21 Nov | about 480 | 0 |
| 22 Nov | about 288 | 0 |
| 23 Nov | about 376 | 0 |
| 24 Nov | about 11 | 0 |
| 25 Nov | about 27 | 0 |
| 26 Nov | about 2 | 0 |
| 27 Nov | about 163 | 0 |

Most of the windows are eight hours long. The table is not a smooth improvement, and the reasons for the bad nights are the most useful part of the record. In most of the bad windows, the longest stall began when the agent ended its turn believing something else would wake it, and nothing did:

- It expected a pull request to merge by rule. The broker had sent it to me instead, and nothing told the author.
- It held startable work because a rule in my own process said a default had to wait for my confirmation. I changed the rule that day.
- It queued a restart of its own session because its context was large. The restart never ran.
- Two plans were waiting on a time that had already passed. The time was written in a format the broker did not parse, so the wait never ended.

Each cause became a fix in the broker or the procedure. The pattern behind them is the lesson: an agent that waits needs a signal that wakes it, and the signal has to be checked, not assumed.

From 20 November no window lost an hour. That partly measures an empty queue rather than better work: from 22 November it finished between none and five plan items a night, and from 24 to 26 November it was held at a weekly usage ceiling I set and barely worked.

Busy time alone was the wrong score, because a session could loop on one task and still look busy. So I added a count of finished work: pull requests approved or merged and issues closed inside the window, with anything reopened within a week taken back off. The best early night, 9 November, had no lost hours and finished 28 plan items, still the most of any window. Across 6,669 of its actions in the five and a half days to 10 November, no stretch of activity went longer than 73 minutes without a new state.

Over whole days, the agent's working share rose from 56% to 98% at best, on 20 to 21 November. It fell to 8% under the usage hold and was 64% on 26 to 27 November.

## Keeping the judge honest

The workspace that made the assessment stayed outside the system as my advisor. It writes the plans and checks each step from primary evidence: merged pull requests, the commit each host runs, the broker's databases. The agents' ledgers and their own docs are claims to test, not proof. It scores the evals itself from the conversation threads rather than copying the agent's results.

Because the advisor also designs much of the platform, it should not grade its own designs. So at the end of a phase, a context that has not lived in the plan reads the evidence: a fresh session, or a model from another vendor. This has paid off. When I first counted finished work per night, a fresh session recounted one window from the raw records before seeing my script. It agreed on 9 of 13 numbers and found four places where the script departed from the rule, all of them fixed.

## What did not get better

The share of commits spent on the platform. In the week to 8 November, the platform repositories took 929 commits against 168 for the domain repositories, 85% platform. That is about where it stood before the rebuild, though the counts were taken differently and the iPad app now counts as platform. More of that work now happens without me, but the system still mostly builds itself.

Notifications. In the three days to 12 November, the system sent 676 lines to the Telegram group while I wrote 12. The fix is planned: Telegram for conversations I start, and the app for everything else.

Scope. Open work grows about as fast as it closes.

## What I took from it

- Fold before you split. A boundary between agents is a handoff, and a handoff costs more than the specialization it buys.
- Measure the system on outcomes it cannot narrate. Its ledgers are claims; the forge and the broker's records are the evidence.
- Make waiting explicit. The worst stalls came from an agent assuming something would wake it.
- Keep the judge outside. The advisor is useful because it does not share the agents' account of themselves, and an outside read checks the advisor in turn.

## Public edition

The broker is being rewritten as a product others can install, with nothing of my house in it. It is linked here the day of its first release.
