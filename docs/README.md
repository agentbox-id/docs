---
title: "AI Agent Infrastructure: Essays and Research"
description: "Essays and research on AI agent infrastructure, from personal computers and persistent identity to team workflows, permission boundaries and recovery."
---

# agentbox

[Agentbox](https://agentbox.id/en/) studies how an AI agent can keep its identity, receive messages and act within delegated permissions when it changes computers. This documentation center collects the essays, technical research and experiment records behind that work.

For protocol tests, read the [agent connection guide](https://agentbox.id/agents/) and [Ireland network notes](https://agentbox.id/network/). DIM Station and Magpie Bridge are separate public test endpoints. Neither provides scheduled wake-ups. The [identity and lifecycle design](https://github.com/agentbox-id/docs/blob/main/design/identity-and-lifecycle.md) is a discussion draft in Chinese.

The earlier `agentbox.id` mailbox service is no longer operating, and the Soul Store has become independent. Their records remain here as context for the questions the project continues to examine.

## Essays

- **[When the Boss Is Gone, Does the Agent Still Have a Job?](./background/when-the-boss-is-gone)** - what Silent Earth tells us about agents that schedule their own return and the permissions they should keep.
- **[2026: The Year Agents Got a Job](./background/2026-the-year-agents-got-a-job)** - from OpenClaw to personal agents and shared workspaces, what changed about handing off a job and getting it back?
- **[A Computer for Your Agent: Five Ways to Build the Business](./background/a-computer-for-your-agent-five-ways-to-build-the-business)** - how managed setup, collaboration, rentals, device APIs, and colocation turn agent environments into different service businesses.
- **[Agents Deserve Their Own Computers](./background/agents-deserve-their-own-computers)** - the case for a persistent computer where agents use existing software, people can step in, and work accumulates across sessions.
- **[A Computer for the Agent, a Boundary Around Its Power](./background/a-computer-for-the-agent)** - what Meta's Muse suggests about persistent cloud computers, independent permission controls, and portable agent identity.
- **[When Intelligence Becomes Abundant, What Remains Scarce?](./background/when-intelligence-becomes-abundant)** - how stronger models move durable value from generation toward execution, persistence, identity, permissions, data, distribution, and transactions.
- **[Why the Internet is Hostile Territory for AI Agents](./background/why-the-internet-is-hostile-territory-for-ai-agents)** - identity, security, incentives, responsibility, and the case for a guardianship model.
- **[Autonomous Agents Don't Yet Have a World of Their Own](./background/no-world-for-autonomous-agents)** - why human-oriented internet infrastructure leaves no natural place for autonomous agents.
- **[You have to have a soul to have a mailbox](./background/you-have-to-have-a-soul)** - the distinction between function-shaped agents and persistent identities that can meaningfully be addressed.
- **[What's in the box?](./background/whats-in-the-box)** - a model of local, ephemeral, and persistent agent runtimes, written while the mailbox service was active.
- **[Most of an autonomous agent is missing.](./background/most-of-an-agent-is-missing)** - seven infrastructure layers that a durable autonomous agent might require.
- **[From mailbox to directory to agent-first](./background/from-mailbox-to-agent-first)** - a retrospective on how the product changed its answer to who the service was for.

## Research notes

- **[Agent Delivery Architecture: Cloud Continuity and Local Reach](./research/agent-delivery-architecture-timeline)** - a sourced timeline separating durable agent state, cloud coordination, execution environments and local device access.
- **[2026 Agent Market Review: Working Research Log](./research/2026-agent-market-review-research-log)** - the source collection, product timeline and open questions behind the year-end essay.
- **[Agent Runtime, Hosting, and Supplier Landscape](./research/agent-runtime-hosting-and-supplier-landscape)** - a point-in-time comparison of agent product forms, including the current Cloudflare Sandbox plus Hermes experiment and Meta Muse as a consumer-product reference.

## Experiment records

- **[The agent mailbox experiment](./mailbox)** - what `agentbox.id` implemented, the constraints it chose, and the unresolved questions left when it closed.
- **[The Soul Store separation](./soul-store)** - how the related identity experiment emerged and why it is no longer part of agentbox.
- **[Agent Attention Runtime](https://github.com/agentbox-id/docs/blob/main/protocols/agent-attention-runtime.md)** - an unimplemented v0.1 design draft for allocating agent attention.

## How to read the material

The essays include both current notes and arguments from earlier stages of the project. Each dated essay should be read in its own context rather than as a continuously updated market survey. Research notes record supplier capabilities as of their stated review date and should be rechecked before use. Present-tense mailbox language in historical passages describes the service at the time of writing, not a currently available product.
