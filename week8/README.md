# Week 8 — Give your intent a schema

A YANG model (`wic2005-intent.yang`) for `intent.yaml`, wired in front of
`sync.py` as a gate: an intent that breaks the model stops before anything is
planned or sent to the API.

## Files

| File | What it is |
|---|---|
| `intent.yaml` | My intent — VLANs + ACLs |
| `wic2005-intent.yang` | Revision 2 of the intent schema (adds `log` on ACL entries) |
| `old/wic2005-intent.yang` | Revision 1, kept for the compatibility check |
| `validate.py` | The lab's harness with `to_json()` filled in — YAML → JSON, then `yanglint` against the module |
| `sync.py` | Plan + apply from the intent, gated: `validate()` first, then credentials |
| `tests/good.yaml` | The intent, which must be VALID |
| `tests/bad-*.yaml` | 8 files, each breaking exactly one rule |
| `run_tests.sh` | Runs them all; OK = behaves as expected |
| `evidence/tests.txt` | Output of `sh run_tests.sh` — 9 passed, 0 failed |
| `evidence/gate.txt` | `sync.py` on a bad file with no credentials — stops at the model |
| `evidence/update.txt` | Revision 2 vs revision 1: compatible; two pyang misses; one pyang catch |
| `scratch/wic2005-intent.yang` | Scratch copy with a breaking change (`string` → `uint16`) |

To run: `docker exec yanglab sh -c "cd /lab && sh run_tests.sh"` from this folder.
Every graded check runs inside the `yanglab` container (pyang 2.7.1, yanglint 3.12.2).

## Answers

**Which rules could I not express in YANG, or only awkwardly?**
Two.

The rule "addresses only from my block 10.50.0.0/16" is expressible — I used
`must "starts-with(., '10.50.')"` on both `source` and `destination`. That
works, but it's a hack: `starts-with` on the textual prefix accepts `10.50.0.0/8`,
which nominally starts with `10.50.` yet actually covers the whole internet.
A correct expression would need range restrictions on the integer address which
YANG cannot compute from a string either.

The other awkwardness: `ipv4-prefix` accepts a prefix with host bits set, like
`10.50.40.5/24`. The model sees a valid prefix; yanglint is happy. What's wrong
is semantic — `10.50.40.0/24` is meant, but the address given is `10.50.40.5`.
The lab API returned 422 for the same value because Python's
`ipaddress.ip_network(..., strict=True)` rejects it. YANG has no built-in
"reject host bits"; it would need a `must` that re-derives the address and
compares, which the language does not do well.

**How would one model shared by the class express "addresses from the owner's block"?**
By making the model take the owner's prefix as a parameter — a `leaf
owner-block { type inet:ipv4-prefix; }` and a `must` on each address leaf
checking the address is inside it. Without an XPath `subnet-of` builtin, the
standard workaround is a `grouping` for the address leaf, reused with
`uses { must "..." }`, where the block is set by one `leaf owner-block` in
each instance's configuration. Every student supplies their own 10.NN.0.0/16,
and one shared module enforces the right block for each.

**In the lab API, which data would be `config false` if it had a YANG model?**
Three things the API reports but the client never sets:

- `oper-status` of an interface — is it actually up
- `uptime` of the API process — however long it has been running
- `clients` count on a VLAN, or a comparable membership number

All are the device's view of itself, not the operator's intent. In NMDA terms,
they live in `<operational>`, not `<candidate>` or `<running>`.

**The lab API answered a bad VLAN with a 422. What would the model's answer tell a client that the 422 can't?**
The 422 says "no". The model's rejection is `libyang err : ...` with a path
inside the schema, like `/wic2005-intent:intent/vlan/id`. That path says which
leaf, in which container, under which module — an address a web client can jump
straight to. It uses the same vocabulary the model declares, so an automated
client can map the error to a form field and retry with a corrected value. The
422 said "invalid VLAN" but not "the range rule failed at the id leaf".

**Which change in G4 would break my `sync.py` or someone else's client — and why didn't mine?**
The change I actually submitted (revision 2) only added an optional `log` leaf
with a default. Clients that don't know `log` never see it. Clients that do know
it send `"log": false` or omit it. That is backward compatible, and `pyang
--check-update-from` agreed (no output, which we read as `COMPATIBLE`).
The scratch copy changed `description`'s type from `string` to `uint16`: that
changes how every existing JSON document is meant to be read, so any existing
client's payload would be rejected. `pyang` caught that one.

**A measured value like round-trip time: config or state? How is it marked, and which NMDA datastore?**
State. It is what the device observes, not what the operator asks for. Marked
`config false;` and read back with `ro` in the YANG tree, e.g. `+--ro rtt
uint32;` on the same entry. It lives in `<operational>`, not `<candidate>` or
`<running>`. Setting `rtt` is a model error, and yanglint with `-t config`
would reject a file that tried to.

## On pyang's blind spot (from `evidence/update.txt`)

`pyang --check-update-from` missed both narrowing (128→64 on the same type) and
deleting a leaf, but caught a type change (`string`→`uint16`). The lecture asks
exactly which breaking change is missed. From `evidence/update.txt`:

- changing a string's `length` range is not flagged (a real break)
- deleting a node is not flagged either (another real break)
- changing the base type is flagged

`--check-update-from` is a starter check, not a proof. Real version discipline
needs models reviewed against their clients.

## AI use

Level 3 (Open) - I used AI to assist in this assignment, directed it by explaining everything I understand and helped out in fixing issues of my implmentations
