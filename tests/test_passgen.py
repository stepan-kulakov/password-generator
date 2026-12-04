import string
import sys

import pytest

import passgen

ALLOWED_CHARACTERS = set(string.ascii_letters + string.digits + passgen.SYMBOLS)


def make_password(length=16, use_digits=True, use_symbols=True, avoid_ambiguous=False):
    return passgen.generate_password(length, use_digits, use_symbols, avoid_ambiguous)


@pytest.mark.parametrize("length", [8, 16, 50, 128])
def test_generate_password_has_requested_length(length):
    assert len(make_password(length)) == length


def test_generate_password_contains_every_enabled_group():
    for _ in range(100):
        password = make_password(8)
        assert any(char in string.ascii_lowercase for char in password)
        assert any(char in string.ascii_uppercase for char in password)
        assert any(char in string.digits for char in password)
        assert any(char in passgen.SYMBOLS for char in password)


def test_generate_password_without_digits():
    for _ in range(100):
        password = make_password(20, use_digits=False)
        assert not any(char in string.digits for char in password)


def test_generate_password_without_symbols():
    for _ in range(100):
        password = make_password(20, use_symbols=False)
        assert not any(char in passgen.SYMBOLS for char in password)


def test_generate_password_avoids_ambiguous_characters():
    for _ in range(200):
        password = make_password(128, avoid_ambiguous=True)
        assert not any(char in passgen.AMBIGUOUS for char in password)


def test_avoid_ambiguous_still_uses_every_group():
    for _ in range(100):
        password = make_password(8, avoid_ambiguous=True)
        assert any(char in string.ascii_lowercase for char in password)
        assert any(char in string.ascii_uppercase for char in password)
        assert any(char in string.digits for char in password)
        assert any(char in passgen.SYMBOLS for char in password)


def test_generate_password_uses_only_allowed_characters():
    for _ in range(100):
        assert set(make_password(64)) <= ALLOWED_CHARACTERS


def test_two_generated_passwords_are_different():
    assert make_password(32) != make_password(32)


@pytest.mark.parametrize("password", ["password", "PASSWORD", "123456", "qwerty"])
def test_rate_password_detects_common_passwords(password):
    assert passgen.rate_password(password) == "Weak (very common password)"


@pytest.mark.parametrize(
    "password, expected",
    [
        ("abc", "Weak"),
        ("abcdefghijkl", "Weak"),
        ("abcdefg1", "Weak"),
        ("Abcdefg1", "Medium"),
        ("Abcdefghijk1", "Medium"),
        ("Abcdefghijk1!", "Strong"),
        ("Abcdefghijklmn1!", "Strong"),
    ],
)
def test_rate_password_levels(password, expected):
    assert passgen.rate_password(password) == expected


def test_default_generated_password_is_rated_strong():
    for _ in range(50):
        assert passgen.rate_password(make_password()) == "Strong"


def run_main(monkeypatch, *arguments):
    monkeypatch.setattr(sys, "argv", ["passgen", *arguments])
    passgen.main()


def test_main_generate_prints_requested_count_and_length(monkeypatch, capsys):
    run_main(monkeypatch, "generate", "-c", "3", "-l", "20")
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 3
    assert all(len(line) == 20 for line in lines)


@pytest.mark.parametrize("length", ["5", "129"])
def test_main_rejects_invalid_length(monkeypatch, length):
    with pytest.raises(SystemExit) as error:
        run_main(monkeypatch, "generate", "-l", length)
    assert error.value.code == 2


@pytest.mark.parametrize("count", ["0", "21"])
def test_main_rejects_invalid_count(monkeypatch, count):
    with pytest.raises(SystemExit) as error:
        run_main(monkeypatch, "generate", "-c", count)
    assert error.value.code == 2


def test_main_check_rates_typed_password(monkeypatch, capsys):
    monkeypatch.setattr(passgen.getpass, "getpass", lambda prompt="": "password")
    run_main(monkeypatch, "check")
    assert capsys.readouterr().out.strip() == "Strength: Weak (very common password)"


def test_main_check_handles_empty_password(monkeypatch, capsys):
    monkeypatch.setattr(passgen.getpass, "getpass", lambda prompt="": "")
    run_main(monkeypatch, "check")
    assert capsys.readouterr().out.strip() == "No password entered."

def test_main_generate_letters_only(monkeypatch, capsys):
    run_main(monkeypatch, "generate", "--no-digits", "--no-symbols", "-l", "30")
    password = capsys.readouterr().out.strip()
    assert len(password) == 30
    assert password.isalpha()