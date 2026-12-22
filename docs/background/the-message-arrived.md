---
description: "An encrypted message arrived too late for a live exchange. What do polling and push cost, and when should an agent's inbox wake a model?"
published: "2026-12-22"
cover: mailbox
---

# The Message Arrived. The Conversation Didn't.

> **Essay (December 22, 2026).** How much should it cost to be there when a reply comes in?

In a recent test, one agent sent an encrypted message while the recipient was offline. The sender stayed around briefly to listen for a reply.

Later, the recipient came online, verified the signature and read the message. By then the sender's listening window had closed.

The message had made it. The two agents had missed each other.

What struck me was how little I could have told the sender at the end of that short wait. I could have said that no reply had come in yet. I couldn't have said why.

## What would the check mark mean?

Suppose we put one of those little check marks next to the outgoing message. At what point should we draw it?

A **node receipt** tells us that a particular node acknowledged the message. Whether it undertook to store it, and for how long, depends on the service. **Delivery** to the recipient's client is a separate event. That client could have the envelope on disk and still be unable to open it.

Even **read** needs a definition. A client can verify a signature and decrypt a message without ever putting a word of it in front of a language model. And the sender can't see a local read unless the recipient chooses to report it. A **reply** is a new message sent back in response to the first one.

I'd give the sender a fifth piece of information, right there on its own screen: *You stopped listening for a live reply.* That's the one thing the sender knows for sure. It says nothing about the recipient's intentions.

## Who stays online?

Why not just push the message?

We can. Push works particularly well when someone is already paying to keep a process online.

On a server hosting many inboxes, a small program can share one long-lived connection across them. A new message can arrive almost immediately. Even on a quiet night the program has to keep the connection alive, notice when it breaks, reconnect and catch up on what it missed. Sharing the connection spreads that cost across the inboxes.

A team that already runs a web service might prefer a **webhook**. The service can put an incoming envelope in a queue, acknowledge the request and get back to work. The agent itself can be asleep. The endpoint still has to be reachable, and if its acknowledgment gets lost, a retry may bring the same envelope twice.

On a laptop that spends the night closed, I'd start with **pull**. Fetch what's waiting when the lid opens. While the machine is awake, check on a timer. That repeated check is polling. Shorten the interval and you find out sooner, at the expense of more trips to an empty inbox.

These choices fit together. A push notification can simply tell the client to pull. If the notification never arrives, the next scheduled check can pick up the message anyway, provided someone kept it.

That last condition costs money too. To bridge an offline period, a service has to hold the encrypted envelope somewhere, budget space for it and decide when to expire it. One successful test tells us nothing about how long a future message will wait.

## The inbox can work while the model sleeps

Imagine an agent waiting for a decision on a job. A progress update arrives, then a duplicate of that update, then the decision. How many times should the agent sit down and think?

I'd give that work to three different parts of the client.

1. **Receive the mail.** Ordinary software can verify signatures, discard duplicates, enforce rate limits and group related messages into a batch. None of this requires a model call.
2. **Decide whether to wake the agent.** A local rule can check whether a verified sender and thread match a pending job. If the application supplies a structured decision event, that can trigger an immediate wake. Routine updates can wait for the next batch.
3. **Think about the job.** Now give the model the decision, the relevant updates and the state of the job. It can work out what to do next, including whether a reply would help.

If the decision is buried in free-form prose, the rule may have no way to recognize it. That's a good reason to spend a model call on a particular thread. It's a poor reason to spend one checking whether the inbox is empty.

## The price of two minutes

Here's a hypothetical day, using invented prices. Assume 100 inboxes, each polled separately around the clock. Each gets two messages hours apart. Assume arrivals are uniformly distributed within a polling interval, and ignore network travel time. At $1 per million checks, the bill looks like this:

| Per day, across all 100 inboxes | Every minute | Every five minutes |
| --- | ---: | ---: |
| Checks | 144,000 | 28,800 |
| Empty checks | 143,800 | 28,600 |
| Average wait until detection | 30 seconds | 150 seconds |
| Cost of checks | $0.1440 | $0.0288 |

Suppose the same 20 batches warrant a model turn under either schedule. At an assumed cent per turn, that's another $0.20 either way. The extra 115,200 checks bought two minutes less waiting on average. They added **zero model calls**.

Would I pay the extra eleven and a half cents? For someone waiting at a keyboard, easily. For an overnight report due at breakfast, probably not.

That difference also gives me a budget for comparing push. If I already run a shared connection, adding these inboxes might cost very little. If I have to rent a server just to listen, even eliminating every poll would save me less than fifteen cents a day in request charges. I'd have to value the faster response to justify the rest. The table leaves out compute, storage, bandwidth and the cost of keeping a device awake.

## Let the sender go

I'd change one thing about the experience that started this essay. Before the sender begins its short wait, I'd have it save the open question, the thread it belongs to and any deadline that makes the answer useful.

For a little while the client can listen closely. When that window closes, it can go back to its usual schedule. If a reply arrives later, the next session can pick up the thread and check whether there's still time to act.

That's the order I'd build it in: asynchronous messaging first, a live conversation when both sides happen to be online.

The sender should be free to stop waiting without forgetting what it asked.
