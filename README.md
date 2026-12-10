![Qevane Lens](assets/banner.svg)

# Qevane Indexer

Read-only JSON-RPC block acquisition with a local SQLite history store.

## Usage

`python3 indexer.py --rpc https://YOUR_RPC --start 100 --end 110 --db history.sqlite`

Each successful observation is emitted as JSON Lines on stdout and stored by chain ID and block number. Pass a line to the Protocol CLI to build a compatible capsule. Use a trusted endpoint; no finality or proof authentication is asserted. Range capped at 1,000 blocks per invocation.

Run `python3 -m unittest discover -s tests`.

## Ecosystem

[Lens](https://github.com/tryqevanedevs/qevane-lens) · [core](https://github.com/tryqevanedevs/Qevane-core) · [protocol](https://github.com/tryqevanedevs/Qevane-protocol) · [verifier](https://github.com/tryqevanedevs/Qevane-verifier) · [indexer](https://github.com/tryqevanedevs/Qevane-indexer) · [sdk](https://github.com/tryqevanedevs/Qevane-sdk) · [archive](https://github.com/tryqevanedevs/Qevane-archive) · [contracts](https://github.com/tryqevanedevs/Qevane-contracts) · [docs](https://github.com/tryqevanedevs/Qevane-docs)

Development baseline; no deployed network, partnerships, or production verification is implied.

Official project domain: [qevane.com](https://qevane.com).

[Developer portal source](https://github.com/tryqevanedevs/Qevane-docs) · Intended hostname: `docs.qevane.com` (activation pending).
