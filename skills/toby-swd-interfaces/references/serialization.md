# Serialized contracts

Open this file when a message or parameter object crosses a queue, network call, worker process, native bridge, or disk file.

## Messages

Document what the sender can encode and what the receiver can rely on. For a message sent over a queue or network, the format is the interface.

- State the fields in the request and any response, and how to encode them. For example, say whether the sender encodes a date as a string or a number.
- Explain which values survive the trip. For example, say what the receiver gets when a field is missing or explicitly `null`.
- State whether the receiver can get the same message more than once, whether a message can be lost, and what order the receiver can expect. With at-least-once delivery, a worker may receive the same job again after a retry.

## Parameter objects

State in the comment that a serialized query or command uses values the receiver can reconstruct. For example, pass a report ID, and have the worker load the report. The sender must leave out functions, live object references, and circular references.
