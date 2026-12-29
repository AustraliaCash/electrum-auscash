# AustraliaCash Electrum Wallet

A lightweight, self-custodial desktop wallet for AustraliaCash (AUS), based on the Electrum-LTC codebase.

## Application identity\n\n- Application name: AustraliaCash Wallet\n- Windows data directory: `%APPDATA%\\aus`\n- Linux data directory: `~/.aus`\n- macOS data directory: `~/Library/Application Support/aus`\n- Payment URI scheme: `auscash:`\n- Currency units: AUS, mAUS, uAUS and sat\n\nOn first launch, existing Electrum-LTC data is copied into the new AUS directory when the destination does not already exist. The original directory is retained as a backup. Back up wallet files before upgrading and verify your wallet before removing any old data.\n\n## Network

- Mainnet: AustraliaCash
- ElectrumX server: `207.148.87.64:50002` (TLS)
- Protocol: Electrum 1.4
- Address formats: legacy AUS, P2SH AUS, and native SegWit `aus1` addresses

## Run from source

Install Python 3.8 or newer and the project dependencies:

```sh
python3 -m pip install --user ".[gui,crypto]"
./run_electrum
```

The wallet defaults to the AustraliaCash mainnet server. Verify the server identity and network before sending funds.

## Security

This wallet is self-custodial. Keep recovery phrases and private keys offline and never share them. Test new builds with a small transaction before moving significant funds.

## Upstream

This project is based on Electrum-LTC. See the upstream project for licensing and contribution history.
