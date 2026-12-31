# Follow-up: when is a container lifetime a load interval?

Exploratory intervention after small panel and first multi traces. No change to
the primary protocol. Two schedules, five new blocks each, fresh namespaces.
A cache initially loads key a. A separate startup reader loads b. Write
faulty a, then a legitimate b. A live operator may reload the cache from
current a (hot) or leave it alone (quiet), without changing the container.
A new startup reader takes a during exposure. Omit only the fault for paired
controls. The operator request is not available to inference. Exogenous
updates are serial in the action window. No ABA or unidentified consumers.
Compare restart all, dependency restart, temporal restart, temporal plus
capabilities without queries (reload all possibly affected caches),
strict incarnation filtering with the corrected verifier, and common-action
selection after querying ambiguous readers. Include no-fault controls.
Use the same scoring definitions as primary and additionally count unnecessary
reloads. No watch-derived claim for service downtime.

A startup-only read cannot change on a continuous incarnation. A cache with
a refresh interface may. Exclude by continuity only for immutable readers.
For a key outside the faulty write set, preserve a continuous startup reader's
consumed value even if the source moves on. Use the pre-action source under
the fixture contract of initial synchronization. If that contract does not
hold, require a pre-action receipt. Replacing the consumer can introduce
a change relative to the no-fault execution. Same-key external supersession
outside this contract remains a refusal. Expect all-restart to damage b,
time alone to miss hot cache, blind refresh to waste a reload in quiet,
and active reads to recover both within two queries. Any false certificate
invalidates the proposed scope. Log verification failures instead of retrying.
