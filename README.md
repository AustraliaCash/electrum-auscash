# AustraliaCash Wallet

A lightweight, self-custodial desktop wallet for AustraliaCash (AUS), derived from the Electrum-LTC codebase.

## Application identity

- Application name: AustraliaCash Wallet
- Python distribution: `auscash-wallet`
- Python package: `auscash`
- Windows data directory: `%APPDATA%\\aus`
- Linux data directory: `~/.aus`
- macOS data directory: `~/Library/Application Support/aus`
- Payment URI scheme: `auscash:`
- Currency units: AUS, mAUS, uAUS and sat
- Desktop launcher and CLI: `auscash`

On first launch, existing Electrum-LTC data is copied into the new AUS directory when the destination does not already exist. The original directory is retained as a backup. If migration fails, the wallet continues using the existing directory rather than opening an empty wallet. Back up wallet files before upgrading and verify your wallet before removing any old data.

The implementation lives in the `auscash` package. A small `electrum_ltc` compatibility bridge maps inherited internal imports to the same AUS module objects, avoiding duplicate wallet state while preserving upstream-derived modules and plugins.

## Network

- Mainnet: AustraliaCash
- ElectrumX server: `207.148.87.64:50002` (TLS)
- Protocol: Electrum 1.4
- Address formats: legacy AUS, P2SH AUS, and native SegWit `aus1` addresses

## Run from source

Install Python 3.8 or newer and the project dependencies:

```sh
python3 -m pip install --user ".[gui,crypto]"
./run_auscash
```

The wallet defaults to the AustraliaCash mainnet server. Verify the server identity and network before sending funds.

## Security

This wallet is self-custodial. Keep recovery phrases and private keys offline and never share them. Test new builds with a small transaction before moving significant funds.

## Upstream

This project is derived from Electrum-LTC. The upstream licensing and contribution history are retained.
