<p align="center"><img src="assets/logo.png" alt="Blood Ties" width="280"></p>

# Blood Ties

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Ties speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell reads one account's trust lines (account_lines) from a public node and returns them in a normalized shape with provenance. A peer argument narrows the read to the one line between the account and that peer. The spell speaks exactly one method, `account_lines`. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_ties fixtures/policy-testnet.txt rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT
TIES peer=rMk3ixPuJk3tuStmB1y86EfFzqthm6eeBN currency=031D4857BE920E5830EF5EC8DD77C29050FCD8F9 balance=141421.3562373095 limit=0 limit_peer=0 quality_in=0 quality_out=0 no_ripple=true no_ripple_peer=false
TIES peer=rDNoXJPZSxzTCpBUv3qN1k8o7Crz1tAFXU currency=FOO balance=4600 limit=100000 limit_peer=0 quality_in=0 quality_out=0 no_ripple=true no_ripple_peer=true
TIES_TOTAL lines=2
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=795042 retrieved_unix=1798243621 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is a **live read**: the cross-check compares the spell's live lines for the fixture account against a control fetched in the same run, row for row, and does the same for the peer-narrowed read and for an account that holds no lines.

## Caller

`ties.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 ties.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **3 of 3**
- Binary: `blood_ties`, 1,854,720 bytes, native ELF
- Lab run: Blood Mock served the recorded fixture (the fixture holder's real account_lines response, captured 2026-12-25) and the spell rendered both lines whole
- Live run: the spell read the fixture holder's lines from the live node and matched the control row for row; the peer-narrowed read returned the single FOO line; the witness ledger matched the control's ledger reference
- Cross-check: `ties.py check` — **AGREE** on all 5 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
