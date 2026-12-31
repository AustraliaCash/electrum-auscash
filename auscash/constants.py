# -*- coding: utf-8 -*-
# AustraliaCash network parameters for Electrum.

import os
import json

from .util import inv_dict, all_subclasses
from . import bitcoin


def read_json(filename, default):
    path = os.path.join(os.path.dirname(__file__), filename)
    try:
        with open(path, 'r') as f:
            return json.loads(f.read())
    except Exception:
        return default


GIT_REPO_URL = "https://github.com/AustraliaCash/electrum-auscash"
GIT_REPO_ISSUES_URL = "https://github.com/AustraliaCash/electrum-auscash/issues"
BIP39_WALLET_FORMATS = read_json('bip39_wallet_formats.json', [])


class AbstractNet:
    NET_NAME: str
    TESTNET: bool
    WIF_PREFIX: int
    ADDRTYPE_P2PKH: int
    ADDRTYPE_P2SH: int
    SEGWIT_HRP: str
    BOLT11_HRP: str
    GENESIS: str
    BLOCK_HEIGHT_FIRST_LIGHTNING_CHANNELS: int = 0
    BIP44_COIN_TYPE: int
    LN_REALM_BYTE: int

    @classmethod
    def max_checkpoint(cls) -> int:
        return max(0, len(cls.CHECKPOINTS) * 2016 - 1)

    @classmethod
    def rev_genesis_bytes(cls) -> bytes:
        return bytes.fromhex(bitcoin.rev_hex(cls.GENESIS))


# Electrum adds WIF_SCRIPT_TYPES['p2pkh'] (48) to this base.
# This makes the resulting standard WIF prefix 23, as used by AustraliaCash Core.
_AUS_WIF_BASE = (23 - 48) & 255
_AUS_XPRV = 0x0566AAF2
_AUS_XPUB = 0x0777C31D


class BitcoinMainnet(AbstractNet):
    NET_NAME = "mainnet"
    TESTNET = False
    WIF_PREFIX = _AUS_WIF_BASE
    ADDRTYPE_P2PKH = 23
    ADDRTYPE_P2SH = 63
    SEGWIT_HRP = "aus"
    BOLT11_HRP = SEGWIT_HRP
    GENESIS = "aa43989047f144331fc6400859c691b11c0e111ead1977511d340860c1c5ad1f"
    DEFAULT_PORTS = {'s': '50002'}
    DEFAULT_SERVERS = read_json('servers.json', {})
    # Must stay empty: header verification needs every earlier header, and the
    # inherited checkpoint format assumes Litecoin's 2016-block retargeting.
    CHECKPOINTS = []
    # Difficulty and AuxPoW rules, from AustraliaCash-Core.
    DIFFICULTY_ADJUSTMENT_INTERVAL = 288   # 12 hours at 150 seconds
    POW_TARGET_TIMESPAN = 12 * 60 * 60
    NEW_POW_HEIGHT = 720000                # first block using the averaging rule
    POW_AVERAGING_WINDOW = 17
    AVERAGING_TARGET_SPACING = 60          # Core's POW_TARGET_SPACING, not 150
    POW_MAX_ADJUST_UP = 16
    POW_MAX_ADJUST_DOWN = 32
    AUXPOW_START_HEIGHT = 720000
    AUXPOW_CHAIN_ID = 1986
    XPRV_HEADERS = {
        'standard': _AUS_XPRV,
        'p2wpkh-p2sh': 0x049d7878,
        'p2wsh-p2sh': 0x0295b005,
        'p2wpkh': 0x04b2430c,
        'p2wsh': 0x02aa7a99,
    }
    XPRV_HEADERS_INV = inv_dict(XPRV_HEADERS)
    XPUB_HEADERS = {
        'standard': _AUS_XPUB,
        'p2wpkh-p2sh': 0x049d7cb2,
        'p2wsh-p2sh': 0x0295b43f,
        'p2wpkh': 0x04b24746,
        'p2wsh': 0x02aa7ed3,
    }
    XPUB_HEADERS_INV = inv_dict(XPUB_HEADERS)
    BIP44_COIN_TYPE = 1986
    LN_REALM_BYTE = 0
    LN_DNS_SEEDS = []


class BitcoinTestnet(AbstractNet):
    NET_NAME = "testnet"
    TESTNET = True
    WIF_PREFIX = _AUS_WIF_BASE
    ADDRTYPE_P2PKH = 23
    ADDRTYPE_P2SH = 5
    SEGWIT_HRP = "taus"
    BOLT11_HRP = SEGWIT_HRP
    GENESIS = "32fbb5ecde32b9506eec7e75efd9d390f7e9d3dc06aa7a9a430f0a131307be7e"
    DEFAULT_PORTS = {'s': '51002'}
    DEFAULT_SERVERS = read_json('servers_testnet.json', {})
    CHECKPOINTS = []
    XPRV_HEADERS = {
        'standard': _AUS_XPRV,
        'p2wpkh-p2sh': 0x044a4e28,
        'p2wsh-p2sh': 0x024285b5,
        'p2wpkh': 0x045f18bc,
        'p2wsh': 0x02575048,
    }
    XPRV_HEADERS_INV = inv_dict(XPRV_HEADERS)
    XPUB_HEADERS = {
        'standard': _AUS_XPUB,
        'p2wpkh-p2sh': 0x044a5262,
        'p2wsh-p2sh': 0x024289ef,
        'p2wpkh': 0x045f1cf6,
        'p2wsh': 0x02575483,
    }
    XPUB_HEADERS_INV = inv_dict(XPUB_HEADERS)
    BIP44_COIN_TYPE = 1
    LN_REALM_BYTE = 1
    LN_DNS_SEEDS = []


class BitcoinRegtest(BitcoinTestnet):
    NET_NAME = "regtest"
    SEGWIT_HRP = "raus"
    BOLT11_HRP = SEGWIT_HRP
    DEFAULT_SERVERS = {}
    CHECKPOINTS = []
    LN_DNS_SEEDS = []


class BitcoinSimnet(BitcoinTestnet):
    NET_NAME = "simnet"
    WIF_PREFIX = 0x64
    ADDRTYPE_P2PKH = 0x3f
    ADDRTYPE_P2SH = 0x7b
    SEGWIT_HRP = "saus"
    BOLT11_HRP = SEGWIT_HRP
    DEFAULT_SERVERS = {}
    CHECKPOINTS = []
    LN_DNS_SEEDS = []


class BitcoinSignet(BitcoinTestnet):
    NET_NAME = "signet"
    DEFAULT_SERVERS = {}
    CHECKPOINTS = []
    LN_DNS_SEEDS = []


NETS_LIST = tuple(all_subclasses(AbstractNet))
net = BitcoinMainnet


def set_signet():
    global net
    net = BitcoinSignet


def set_simnet():
    global net
    net = BitcoinSimnet


def set_mainnet():
    global net
    net = BitcoinMainnet


def set_testnet():
    global net
    net = BitcoinTestnet


def set_regtest():
    global net
    net = BitcoinRegtest
