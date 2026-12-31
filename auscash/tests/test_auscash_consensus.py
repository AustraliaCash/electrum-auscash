import json
import os

import pytest

from auscash import bitcoin, blockchain, constants, util
from auscash.blockchain import Blockchain, InvalidHeader, MAX_TARGET
from auscash.simple_config import SimpleConfig

# nBits computed by AustraliaCash-Core's pow.cpp over synthetic timestamps
# (not real chain data): heights 0-4099 and 719600-720199.
with open(os.path.join(os.path.dirname(__file__), 'auscash_difficulty_vectors.json')) as f:
    RANGES = json.load(f)['ranges']

GENESIS_HEADER = {
    'version': 1, 'prev_block_hash': '00' * 32,
    'merkle_root': '273a20070d7cb57e4c77354d8bd5e01c1cf7d96ad32d91a7b7d183e30da12ef5',
    'timestamp': 1542015250, 'bits': 0x1e0ffff0, 'nonce': 2084598007, 'block_height': 0,
}


@pytest.fixture(autouse=True)
def mainnet():
    constants.set_mainnet()


def build_headers(count):
    headers, prev = [], '00' * 32
    for height, (bits, timestamp) in enumerate(RANGES[0]['blocks'][:count]):
        header = dict(GENESIS_HEADER, block_height=height, bits=bits, timestamp=timestamp,
                      prev_block_hash=prev, version=1 if height == 0 else 0x20000000)
        if height == 0:
            header = dict(GENESIS_HEADER)
        headers.append(header)
        prev = blockchain.hash_header(header)
    return headers


def serialize(headers):
    return ''.join(blockchain.serialize_header(h) for h in headers)


@pytest.mark.parametrize('rng', RANGES, ids=['legacy', 'fork_boundary'])
def test_targets_match_core(rng):
    chain = Blockchain.__new__(Blockchain)
    chain.read_header = lambda height: None
    known = {}
    for height, (bits, timestamp) in enumerate(rng['blocks'], start=rng['start']):
        # skip blocks whose history starts before this range
        if height and (rng['start'] == 0 or height >= rng['start'] + 300):
            target = chain.get_target_for_height(height, known)
            assert Blockchain.target_to_bits(target) == bits, height
        known[height] = {'bits': bits, 'timestamp': timestamp}


def test_genesis_hash_and_proof_of_work():
    assert blockchain.hash_header(GENESIS_HEADER) == constants.net.GENESIS
    assert int(blockchain.pow_hash_header(GENESIS_HEADER), 16) <= MAX_TARGET


def test_chunks_are_verified_saved_and_extended(tmp_path, monkeypatch):
    # synthetic headers carry no real work
    monkeypatch.setattr(blockchain, 'pow_hash_header', lambda header: '00' * 32)
    headers = build_headers(4033)
    config = SimpleConfig({'electrum_path': str(tmp_path)})
    open(os.path.join(tmp_path, 'blockchain_headers'), 'w').close()
    monkeypatch.setattr(blockchain, 'blockchains', {})
    chain = Blockchain(config=config, forkpoint=0, parent=None,
                       forkpoint_hash=constants.net.GENESIS, prev_hash=None)
    blockchain.blockchains[constants.net.GENESIS] = chain
    assert chain.connect_chunk(0, serialize(headers[:2016]))
    assert chain.connect_chunk(1, serialize(headers[2016:4032]))
    assert chain.height() == 4031
    assert chain.can_connect(headers[4032])
    assert not chain.can_connect(dict(headers[4032], bits=0x1d00ffff))
    work = sum((2**256 - t - 1) // (t + 1) + 1
               for t in (Blockchain.bits_to_target(h['bits']) for h in headers[:4032]))
    assert chain.get_chainwork() == work


def test_insufficient_work_is_rejected():
    header = dict(GENESIS_HEADER, block_height=1, nonce=0)
    with pytest.raises(Exception, match='insufficient proof of work'):
        Blockchain.verify_header(header, '00' * 32, Blockchain.bits_to_target(header['bits']))


def test_auxpow_version_rules():
    version = 0x20000000 | (1986 << 16) | 0x100
    header = dict(GENESIS_HEADER, version=version, block_height=720000)
    assert Blockchain.is_auxpow_header(header)
    with pytest.raises(InvalidHeader):
        Blockchain.is_auxpow_header(dict(header, block_height=719999))
    with pytest.raises(InvalidHeader):
        Blockchain.is_auxpow_header(dict(header, version=0x20000100))


def test_import_wif_from_core():
    secret = bytes(range(1, 33))
    wif = bitcoin.EncodeBase58Check(bytes([23]) + secret + b'\x01')
    assert bitcoin.deserialize_privkey(wif) == ('p2pkh', secret, True)


def test_data_dir_leaves_electrum_ltc_alone(tmp_path, monkeypatch):
    for name in ('AUS_DIR', 'ANDROID_DATA'):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv('HOME', str(tmp_path))
    monkeypatch.setenv('ELECTRUMLTC_DIR', str(tmp_path / 'ltc'))
    (tmp_path / '.electrum-ltc').mkdir()
    (tmp_path / '.electrum-ltc' / 'config').write_text('{}')
    assert util.user_dir() == str(tmp_path / '.aus')
    assert not (tmp_path / '.aus').exists()
