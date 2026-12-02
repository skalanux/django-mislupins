from apps.collection.models import CollectionItem
from apps.core.management.commands.import_legacy import (
    LEGACY_STATE_MAP,
    decode_legacy_text,
)


def test_decode_utf8_bytes_stored_in_latin1_columns():
    assert decode_legacy_text(b"L\xc3\xbapin") == "Lúpin"
    assert decode_legacy_text(b"Al Fe\xc3\xb1ique") == "Al Feñique"


def test_decode_true_latin1_bytes():
    assert decode_legacy_text(b"f\xf3rmula") == "fórmula"


def test_decode_none_is_empty():
    assert decode_legacy_text(None) == ""


def test_legacy_state_mapping():
    assert LEGACY_STATE_MAP[2] == CollectionItem.State.OWNED
    assert LEGACY_STATE_MAP[3] == CollectionItem.State.DUPLICATED
