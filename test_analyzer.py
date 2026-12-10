import pytest

from pwcheck import analyze
from pwcheck.analyzer import entropy_bits, find_issues
from pwcheck.cli import main


def test_empty_password_has_zero_entropy():
    assert entropy_bits("") == 0.0


def test_entropy_grows_with_length_and_variety():
    assert entropy_bits("abcdefgh") < entropy_bits("abcdefghijkl")
    assert entropy_bits("abcdefgh") < entropy_bits("aBcDeFgH")


@pytest.mark.parametrize("pw", ["password", "123456", "Qwerty"])
def test_common_or_sequential_passwords_flagged(pw):
    assert find_issues(pw)


def test_short_password_flagged():
    assert "shorter than 8 characters" in find_issues("ab1")


def test_repeated_characters_flagged():
    assert "too many repeated characters" in find_issues("aaaaaaaaaaaa")


def test_weak_password_scores_low():
    assert analyze("password").score <= 1


def test_strong_password_scores_high():
    result = analyze("k9#Lm2$vXq8!Rt5@")
    assert result.score == 4
    assert result.issues == []


def test_cli_exit_codes(capsys):
    assert main(["--password", "k9#Lm2$vXq8!Rt5@"]) == 0
    assert main(["--password", "123456"]) == 1
    assert "Strength" in capsys.readouterr().out
