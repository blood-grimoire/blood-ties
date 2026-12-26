# Blood Ties — the spell

**Status:** Cast

## Purpose

The spell reads one account's trust lines (account_lines) from a public node and returns them in a normalized shape with provenance. A peer argument narrows the read to the one line between the account and that peer. The spell speaks exactly one method: `account_lines`. The methods change nothing on any ledger. The spell stands on the Communion chain: Blood Gate's policy judges the node, the policy configures the transport, and `pkg/http` carries the read that rides POST.

## The law of this spell

Ties never signs. Ties never submits. The spell holds no keys. The spell's requests are reads, and reads are all the spell can express: no code path in this spell builds a transaction, a signature, or a submission.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds an Fs read of the policy file, the Clock for the witness line, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Enforced restriction:** three mechanisms bind this spell, and each is named. The Gate judgement runs before the request is built, and a DENY ends the run with no wire contact. The parsed policy becomes the `ClientFetchConfig`, so judge and client read the same document in the same run. The response limit is enforced by `pkg/http` while the body arrives.
- **Stated plainly:** the spell reads only the policy file named in its first argument and queries only the node the policy admits. Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## Protocol

Usage: `blood_ties <policy-file> <account> [peer] [node-url]`. The node defaults to `http://s.altnet.rippletest.net:51234/`, a public XRPL testnet node in its plain-HTTP form. The verdict set stands in the source header of `main.blood`, and the protocol block in README.md shows a real run.

- Exit 0 on a rendered result.
- Exit 1 on a Gate denial, a node error, or a transport failure.
- Exit 2 on a shape, policy, or usage error, before any wire contact.

## The rendering

- Balances render as the node's own decimal strings, carried through untouched, sign included. A trust-line balance can be negative. The spell renders the sign; it does not interpret it.
- The peer narrowing rides the node's `peer` parameter. The node's `peer_account` parameter is silently ignored by this node build — the control proved it, returning every line — so the spell does not use it. The finding stands here in the open.
- The node names the ledger reference ledger_current_index for an open-ledger answer and ledger_index for a pinned one. The spell reads either, and the witness prints the value under ledger_index always.

## Limits

One account, one node, one read per run. The response limit is 262144 bytes at the wire. The request timeout is 20 seconds. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Failure modes

- A denied node earns no wire contact.
- A malformed argument earns no wire contact and no policy judgement.
- A node error renders in the node's own word. The spell never invents a friendlier one.
- An undecodable reply earns `bad_response`. The spell never renders a partial result as if it were whole.

## Proof tier

The headline proof is a **live read**: the cross-check compares the spell's live lines for the fixture account against a control fetched in the same run, row for row, and does the same for the peer-narrowed read and for an account that holds no lines.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
