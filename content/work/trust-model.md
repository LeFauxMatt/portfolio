---
title: "The trust model"
kind: "project"
weight: 30
summary: "How agents get hands on real machines without getting the keys."
tags: ["security", "least privilege", "secrets"]
lead: "How agents get hands on real machines without getting the keys."
---
## The problem

The agents do real work on my servers: they deploy, restart services, read logs, call APIs that need tokens, and push to my Git forge, Forgejo. A model can be wrong, and text from outside (a webhook, an issue, a chat message) can try to steer it. I wanted the agents to work for hours without me, and still have no session that can read a secret, become root, or approve its own request.

## Four layers

### 1. A keeper for secrets

Each machine runs a small secrets broker I call the keeper. A session never receives a secret's value. It asks the keeper for a use, and the keeper does the work and hands back the result, with any secret scrubbed from it. The uses are a fixed set:

| Use | What the keeper does |
|---|---|
| proxy | swaps a placeholder in a header or path for the value, on an allowed host, method and path, and forwards over HTTPS |
| run | starts a root-owned wrapper script with the secret in its environment |
| mcp | starts a tool server the same way and relays its input and output |
| job | runs a wrapper that creates a value and stores it |
| file | writes a secret to a file one service reads |
| git-ssh | runs ssh with a per-user key that only the keeper holds |

The keeper trusts the kernel's report of who is calling on its local socket and nothing the client says. Its code and its registry belong to root, and its state belongs to its own user. I proposed the design, and my agents wrote it in a week as I directed: by 28 October it was one Python file of 2,785 lines with no dependencies beyond the standard library, in 146 commits, with 367 test methods. Each use is approved once on Telegram or covered by a standing rule, and each is written to an audit row.

### 2. Narrow logins to the servers

My agents' sessions run on one machine and reach the others over SSH. In late October that was the weakest point: the agents' machine was the principal on the network, so any process on it could reach root on the servers. The advisor tested it, and all four logins it tried were accepted. That mattered more than it sounds, because the broker's record of my approvals lived on one of those servers. An agent that could write as root there could fake my yes.

I closed it before any unattended run. The agents now log in to each server as an operator account with no general sudo. Its root is a fixed list of commands (unit status and restarts, reads outside the protected paths), each call logged with its arguments. Anything else that needs root is a script in git. It runs once per host after I merge it, and the run is recorded as a status on the merge commit, so my merge is the approval and the history holds the execution. The Tailscale network policy now says which user each tag may become, and its tests assert that the agents' machine cannot become root.

### 3. A merge gate the forge enforces

Agents open pull requests, and a reviewer agent reviews them. A pull request that touches only first-tier paths (docs, tests, skills, the agents' own repositories) is merged by the broker once the review approves it and CI is green. Policy, the keeper's code and registries, anything that runs as root on a host, the network policy, the stacks and CI itself are second tier and need my merge. The forge's branch rules carry the list of who may merge and protect the second-tier files, so the gate does not depend on an agent following a rule. The reviewer must write what breaks if the change is wrong and how it is undone, or the rule will not merge it.

### 4. Only a person's yes counts

An approval counts only from a client a person drives: the Telegram gateway, which passes messages from my user id alone, my forge account, or my iPad app behind a passkey. No agent session can approve a request, even one run for me. Text from outside reaches a session only inside a frame that marks it as data.

## What the review found

I had the keeper reviewed after its first week of use. The verdict was that the boundary held: in a week of about 180,000 uses, the scrubber never had to remove a secret from output. What it found was around the boundary, and it changed how I describe the design:

- **Approval is enrollment, not per-use control.** 99.9 percent of uses ran on a standing allow. A tap per use cannot work for agents that run unattended, so the real policy is the registry (hosts, methods, paths, a wrapper's fixed arguments), and an ask is for a first run or an admin window. I decided to design it that way on purpose.
- **Identity is per machine, not per agent.** Every agent session on a machine runs as the same OS user, so a grant for one agent protects nothing from another. After the rebuild the domain agents are skills of one session anyway, so I settled on one identity per machine, with per-agent forge accounts kept for attribution only.
- **Third-party tool servers ran as the keeper's own user**, so one bad package could reach everything the keeper holds. The fix is a separate system user for what the keeper starts.
- **Infisical, the secret store, was in the hot path of every use**, about 0.46 s a read and about 180,000 reads a week, for values that change monthly. The fix is a short in-memory cache.

## Where tight was too tight

One recommendation of that review was to bind a one-time approval to the exact operation it approved. It was built as written. The next admin run then asked me once per URL: 59 asks in five minutes, and the run was killed before its first write. We narrowed the rule so that one approval covers its key and host for the calling user for a set window. A control that a person has to answer 59 times is not a control; they stop reading.
