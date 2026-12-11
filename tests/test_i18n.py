"""Języki interfejsu: angielski domyślnie, polski do wyboru, zapis w ustawieniach, komplet tłumaczeń."""

import json
import string

import pytest

from seethemusic import i18n
from seethemusic.settings import Settings, settings_path


def placeholders(text):
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def test_default_language_is_english():
    assert i18n.DEFAULT_LANGUAGE == "en" and i18n.get_language() == "en"
    assert Settings().language == "en"
    assert i18n.t("status.ready") == "Ready"


def test_switching_to_polish_changes_texts():
    i18n.set_language("pl")
    assert i18n.t("status.ready") == "Gotowy"
    assert i18n.t("variant.label", n=3) == "Wariant 3"
    i18n.set_language("en")
    assert i18n.t("variant.label", n=3) == "Variant 3"


def test_unknown_language_falls_back_to_english():
    assert i18n.set_language("de") == "en"


def test_every_key_exists_in_both_languages():
    assert set(i18n.STRINGS) == set(i18n.LANGUAGES)
    assert set(i18n.STRINGS["en"]) == set(i18n.STRINGS["pl"])
    assert all(text.strip() for texts in i18n.STRINGS.values() for text in texts.values())


@pytest.mark.parametrize("key", sorted(i18n.STRINGS["en"]))
def test_placeholders_match(key):
    assert placeholders(i18n.STRINGS["en"][key]) == placeholders(i18n.STRINGS["pl"][key])


def test_setting_persists(tmp_path):
    path = tmp_path / "sub" / "settings.json"
    Settings(language="pl").save(path)
    assert json.loads(path.read_text(encoding="utf-8")) == {"language": "pl"}
    assert Settings.load(path).language == "pl"


def test_missing_or_broken_settings_give_english(tmp_path):
    assert Settings.load(tmp_path / "missing.json").language == "en"
    old = tmp_path / "old.json"
    old.write_text("{}", encoding="utf-8")  # starsze ustawienia bez klucza "language"
    assert Settings.load(old).language == "en"
    old.write_text('{"language": "xx"}', encoding="utf-8")
    assert Settings.load(old).language == "en"
    old.write_text("not json", encoding="utf-8")
    assert Settings.load(old).language == "en"


def test_tests_use_a_temporary_settings_folder(tmp_path):
    assert "seethemusic-tests-" in str(settings_path())
