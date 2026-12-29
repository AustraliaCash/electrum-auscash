from electrum_ltc import bitcoin, constants


def test_auscash_mainnet_parameters():
    constants.set_mainnet()
    net = constants.net
    assert net.GENESIS == "aa43989047f144331fc6400859c691b11c0e111ead1977511d340860c1c5ad1f"
    assert net.ADDRTYPE_P2PKH == 23
    assert net.ADDRTYPE_P2SH == 63
    assert net.SEGWIT_HRP == "aus"
    assert net.XPUB_HEADERS["standard"] == 0x0777C31D
    assert net.XPRV_HEADERS["standard"] == 0x0566AAF2


def test_auscash_mainnet_address_encodings():
    constants.set_mainnet()
    payload = bytes.fromhex("11" * 20)
    legacy = bitcoin.hash160_to_p2pkh(payload)
    script = bitcoin.hash160_to_p2sh(payload)
    witness = bitcoin.hash_to_segwit_addr(payload, 0)
    assert legacy.startswith("A")
    assert script.startswith("S")
    assert witness.startswith("aus1")
    assert bitcoin.is_address(legacy)
    assert bitcoin.is_address(script)
    assert bitcoin.is_address(witness)


def test_auscash_wif_prefix():
    constants.set_mainnet()
    secret = bytes.fromhex("01" * 32)
    exported = bitcoin.serialize_privkey(secret, True, "p2pkh")
    _, encoded = exported.split(":", 1)
    assert bitcoin.DecodeBase58Check(encoded)[0] == 23


def test_auscash_testnet_parameters():
    constants.set_testnet()
    net = constants.net
    assert net.GENESIS == "32fbb5ecde32b9506eec7e75efd9d390f7e9d3dc06aa7a9a430f0a131307be7e"
    assert net.ADDRTYPE_P2PKH == 23
    assert net.ADDRTYPE_P2SH == 5
    assert net.SEGWIT_HRP == "taus"
