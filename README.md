# AustraliaCash Wallet

A lightweight, self-custodial desktop wallet for AustraliaCash (AUS), derived from the Electrum-LTC codebase.

## Application identity

- Application: AustraliaCash Wallet
- Python distribution: `auscash-wallet`
- Python package: `auscash`
- Network: AustraliaCash mainnet
- Protocol: Electrum 1.4
- Payment URI scheme: `auscash:`
- Currency units: AUS, mAUS, uAUS and sat
- Minimum Python version: 3.8

## ElectrumX servers

The wallet connects to AustraliaCash ElectrumX servers. Prefer encrypted TLS connections on port `50002`.

| Server | Hostname / address | TLS port |
|---|---|---:|
| AustraliaCash ElectrumX 1 | `electrum1.triplezen.org` | `50002` |
| AustraliaCash ElectrumX 2 | `electrum2.triplezen.org` | `50002` |
| Direct IP endpoint | `207.148.87.64` | `50002` |

Port `50001` is the unencrypted Electrum TCP port; use TLS port `50002` for normal wallet connections.

The wallet is configured to connect to an AustraliaCash server automatically. You can change the server in the wallet's network/server settings, or enter your own ElectrumX hostname and TLS port. Enable SSL/TLS when configuring a custom server. The server must be synchronized with AustraliaCash mainnet and support the AustraliaCash Electrum protocol.

## Download and install

Official source repository: https://github.com/AustraliaCash/electrum-auscash

The repository's GitHub Actions workflow currently builds Linux x86_64 AppImage and Windows artifacts. Download them from a successful workflow run:

https://github.com/AustraliaCash/electrum-auscash/actions/workflows/auscash-ci.yml

### Linux desktop

1. Download the `AustraliaCash-Linux-x86_64` artifact from the Actions workflow.
2. Extract the artifact if it is packaged in an archive.
3. Make the AppImage executable and launch it:

```bash
chmod +x AustraliaCash*.AppImage
./AustraliaCash*.AppImage
```

If Ubuntu reports that FUSE 2 is missing, install the compatibility library:

```bash
sudo apt update
sudo apt install libfuse2
```

On some newer Ubuntu releases, the package is named `libfuse2t64`.

### Windows

1. Download the `AustraliaCash-Windows` artifact from a successful Actions workflow run.
2. Extract the downloaded artifact.
3. Run the supplied AustraliaCash executable or installer.

Only install wallet builds obtained from official AustraliaCash channels.

### macOS and Android

The current workflow in this repository does not publish a native macOS package or Android APK. Do not try to run Linux or Windows packages on those platforms. Use an official AustraliaCash release channel when native builds are published.

## Run from source (Linux)

### 1. Install prerequisites

On Ubuntu or Debian:

```bash
sudo apt update
sudo apt install -y git python3 python3-venv python3-pip libsecp256k1-dev libffi-dev
```

### 2. Clone the repository

```bash
git clone https://github.com/AustraliaCash/electrum-auscash.git
cd electrum-auscash
git submodule update --init --recursive
```

### 3. Create a virtual environment and install the wallet

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
python -m pip install -e ".[gui,crypto]"
```

### 4. Launch the wallet

```bash
./run_auscash
```

For later launches, activate the environment from the repository directory and start the wallet:

```bash
source .venv/bin/activate
./run_auscash
```

Use `deactivate` to leave the virtual environment.

## Wallet data locations

| Operating system | Data directory |
|---|---|
| Windows | `%APPDATA%\\aus` |
| Linux | `~/.aus` |
| macOS | `~/Library/Application Support/aus` |

On first launch, existing Electrum-LTC data is copied into the AustraliaCash data directory when the destination does not already exist. The original directory is retained as a backup. If migration fails, the wallet continues using the existing directory rather than opening an empty wallet.

Back up wallet files before upgrading or migrating. Verify that the wallet opens and that your funds and history are present before removing any old data.

## Address and payment support

- Legacy AustraliaCash addresses
- P2SH AustraliaCash addresses
- Native SegWit addresses using the `aus1` human-readable prefix
- Payment URI scheme: `auscash:`

## Security

This wallet is self-custodial: your recovery phrase and private keys control your funds.

- Keep recovery phrases and private keys offline.
- Never share your seed phrase or private keys with anyone, including people claiming to provide support.
- Download wallet software only from official AustraliaCash channels.
- Keep a secure backup before upgrading or migrating wallet data.
- Confirm that the wallet is connected to AustraliaCash mainnet and a trusted server before sending funds.
- Test a new installation with a small transaction before moving significant funds.

AustraliaCash developers will never need your recovery phrase to provide support.

## CI and development

The GitHub Actions workflow runs the AustraliaCash network and consensus tests and, on eligible pushes or manual runs, builds Linux AppImage, Windows and source distribution artifacts.

- [GitHub Actions builds](https://github.com/AustraliaCash/electrum-auscash/actions/workflows/auscash-ci.yml)
- [Report an issue](https://github.com/AustraliaCash/electrum-auscash/issues)

To install the test dependencies and run the focused tests locally:

```bash
python -m pip install -e ".[crypto,gui,tests]"
python -m pytest auscash/tests/test_auscash_network.py auscash/tests/test_auscash_consensus.py -v
```

## Upstream and licensing

This project is derived from Electrum-LTC. The upstream licensing notices and contribution history are retained in this repository. See [LICENCE](LICENCE) and [AUTHORS](AUTHORS).
