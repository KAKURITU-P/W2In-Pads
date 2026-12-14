# W2IN 0.1 reference material

Pinned reference: **W2IN `v0.1.0-beta.7` / `f933ebd39fa0cfd1e06c7cb9bc565d59e8136a6e`**
(<https://github.com/KAKURITU-P/W2In>).

Files kept here:

| File | Purpose |
| --- | --- |
| `manifest.schema.json` | Public manifest schema (`schemas/manifest.schema.json` upstream) |
| `w2in-sdk.d.ts` | Public SDK TypeScript definitions (`sdk/w2in-sdk.d.ts` upstream) |

These are reference copies for development and validation. They are not
bundled into the packages: the runtime serves the real SDK at
`/__w2in/sdk.js`. The protocol version is 1 and the package spec version is
`0.1`.

Copyright 2026 W2IN contributors. Licensed under the Apache License 2.0.
See `../../THIRD_PARTY_NOTICES.md`.

To update: choose a new W2IN commit, copy the two files, review the diff, and
update the pinned commit in the README and in
[`../../docs/provenance.md`](../../docs/provenance.md).
