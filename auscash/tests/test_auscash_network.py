from auscash import bitcoin, constants


def test_auscash_mainnet_parameters():
    constants.set_mainnet()
    net = constants.net
    assert net.GENESIS == "aa43989047f144331fc6400859c691b11c0e111ead1977511d340860c1c5ad1f"
    assert net.ADDRTYPE_P2PKH == 23
    assert net.ADDRTYPE_P2SH == 63
    assert net.SEGWIT_HRP == "aus"
    assert net.XPUB_HEADERS["standard"] == 0x0777C31D
    assert net.XPRV_HEADERS["standard"] == 0x0566AAF2


def test_auscash_mainnet_address_encodings_and_roundtrip():
    constants.set_mainnet()
    payload = bytes.fromhex("11" * 20)
    addresses = (
        bitcoin.hash160_to_p2pkh(payload),
        bitcoin.hash160_to_p2sh(payload),
        bitcoin.hash_to_segwit_addr(payload, 0),
    )
    assert addresses[0].startswith("A")
    assert addresses[1].startswith("S")
    assert addresses[2].startswith("aus1")
    for address in addresses:
        assert bitcoin.is_address(address)
        script = bitcoin.address_to_script(address)
        assert bitcoin.script_to_address(script) == address


def test_auscash_wif_export_import_roundtrip():
    constants.set_mainnet()
    secret = bytes.fromhex("01" * 32)
    exported = bitcoin.serialize_privkey(secret, True, "p2pkh")
    _, encoded = exported.split(":", 1)
    assert bitcoin.DecodeBase58Check(encoded)[0] == 23
    txin_type, imported, compressed = bitcoin.deserialize_privkey(exported)
    assert txin_type == "p2pkh"
    assert imported == secret
    assert compressed is True


def test_auscash_internal_segwit_wif_roundtrip():
    constants.set_mainnet()
    secret = bytes.fromhex("02" * 32)
    exported = bitcoin.serialize_privkey(secret, True, "p2wpkh", internal_use=True)
    assert bitcoin.DecodeBase58Check(exported)[0] == (constants.net.WIF_PREFIX + bitcoin.WIF_SCRIPT_TYPES["p2wpkh"]) & 255
    txin_type, imported, compressed = bitcoin.deserialize_privkey(exported)
    assert txin_type == "p2wpkh"
    assert imported == secret
    assert compressed is True


def test_auscash_testnet_parameters():
    constants.set_testnet()
    net = constants.net
    assert net.GENESIS == "32fbb5ecde32b9506eec7e75efd9d390f7e9d3dc06aa7a9a430f0a131307be7e"
    assert net.ADDRTYPE_P2PKH == 23
    assert net.ADDRTYPE_P2SH == 5
    assert net.SEGWIT_HRP == "taus"


def test_auscash_currency_and_uri_identity():
    from auscash import util
    assert util.base_units == {"AUS": 8, "mAUS": 5, "uAUS": 2, "sat": 0}
    assert util.BITCOIN_BIP21_URI_SCHEME == "auscash"


def test_windows_user_dir_migrates_legacy_wallet_without_deleting_it(tmp_path, monkeypatch):
    from auscash import util

    roaming = tmp_path / "Roaming"
    legacy = roaming / "Electrum-LTC"
    wallet = legacy / "wallets" / "default_wallet"
    wallet.parent.mkdir(parents=True)
    wallet.write_text("wallet-data", encoding="utf-8")

    monkeypatch.setattr(util.os, "name", "nt")
    monkeypatch.setenv("APPDATA", str(roaming))
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    monkeypatch.delenv("AUS_DIR", raising=False)
    monkeypatch.delenv("ELECTRUMLTC_DIR", raising=False)

    new_dir = util.user_dir()
    assert new_dir == str(roaming / "aus")
    assert (roaming / "aus" / "wallets" / "default_wallet").read_text(encoding="utf-8") == "wallet-data"
    assert wallet.read_text(encoding="utf-8") == "wallet-data"


def test_legacy_namespace_alias_uses_same_module_objects():
    import electrum_ltc
    import electrum_ltc.bitcoin as legacy_bitcoin
    from auscash import bitcoin as auscash_bitcoin
    assert electrum_ltc.__name__ == "auscash"
    assert legacy_bitcoin is auscash_bitcoin


def test_mainnet_block_explorer_is_australiacash():
    from auscash import util
    constants.set_mainnet()
    assert util.block_explorer_info() == {
        "AustraliaCash Explorer": (
            "https://australiacash.github.io/simple-explorer/",
            {"tx": "tx/", "addr": "address/"},
        )
    }


def test_australiacash_logo_asset_is_packaged_and_self_contained():
    import base64
    import xml.etree.ElementTree as ET
    from pathlib import Path

    logo = Path(__file__).parents[1] / "gui" / "icons" / "auscash.svg"
    root = ET.parse(logo).getroot()
    ns = {"svg": "http://www.w3.org/2000/svg", "xlink": "http://www.w3.org/1999/xlink"}
    assert root.attrib["viewBox"] == "197 20 168 168"
    assert root.find("svg:title", ns).text == "AustraliaCash kangaroo coin logo"
    image = root.find("svg:image", ns)
    embedded = image.attrib["{http://www.w3.org/1999/xlink}href"]
    assert embedded.startswith("data:image/png;base64,")
    decoded = base64.b64decode(embedded.split(",", 1)[1], validate=True)
    assert decoded.startswith(b"\x89PNG\r\n\x1a\n")
