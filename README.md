# Portfolio analytics archive — 12 December 2026

**Download and preserve this archive plus the separately supplied private recovery key.** The private key is not in GitHub; do not upload it to GitHub or share it publicly. Save it in an encrypted local folder or password manager.

This is the historical portion of public.careersite_analytics_events before 2026-11-12 19:59:36.555355 UTC, not a backup of all Supabase data. 77,742 distinct rows, all 62 columns, 17 lossless UTF-8 JSON Lines files encrypted with OpenPGP AES-256 and compressed. See manifest.json for source and ciphertext SHA-256 checksums, types, and range coverage.

Each ciphertext was written and read back exactly. All source row counts and checksums were recomputed after export and matched. An independent encryption/decryption test passed. The full typed restore still must be performed on an isolated PostgreSQL instance; there has been no production purge. The archive is a fixed snapshot of the expired subset, not ongoing automated retention.

For recovery, import the separately saved private key in a trusted GnuPG environment; decrypt the .asc event files locally; verify each decrypted file's SHA-256 against manifest.json; then restore JSON lines into an isolated PostgreSQL table matching the 62 recorded column types and verify exact counts, IDs, and row content before considering deletion. Never put decrypted analytics or the private key in a public repo. This is an archive-only branch and must never be merged into the portfolio application branch.
