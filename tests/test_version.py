"""Tests for the mandatory app version (GET /_dartchat/v1/verzija)."""

import json

import pytest

import invite_service as service


@pytest.fixture
def options(monkeypatch, tmp_path):
    path = tmp_path / "options.json"
    monkeypatch.setattr(service, "OPTIONS_FILE", str(path))
    monkeypatch.setattr(service, "APP_LINK", "https://play.test/app")
    monkeypatch.setattr(service, "IPHONE_LINK", "https://testflight.test/join")
    monkeypatch.setattr(service, "WEB_LINK", "https://web.test")

    def write(values):
        path.write_text(json.dumps(values))

    return write


def test_answers_the_limits_and_links(options):
    options({"min_android": 250, "min_ios": 248, "min_desktop": 0})
    assert service.get_version(None, {}) == {
        "MIN_ANDROID": 250,
        "MIN_IOS": 248,
        "MIN_DESKTOP": 0,
        "ANDROID_LINK": "https://play.test/app",
        "IOS_LINK": "https://testflight.test/join",
        "DESKTOP_LINK": "https://web.test",
    }


def test_a_new_number_counts_without_a_restart(options):
    options({"min_android": 250})
    assert service.get_version(None, {})["MIN_ANDROID"] == 250
    options({"min_android": 252, "iphone_link": "https://testflight.test/new"})
    answer = service.get_version(None, {})
    assert answer["MIN_ANDROID"] == 252
    assert answer["IOS_LINK"] == "https://testflight.test/new"


def test_missing_or_odd_values_mean_no_limit(options):
    options({"min_android": "abc", "min_ios": -5, "min_desktop": True})
    answer = service.get_version(None, {})
    assert (answer["MIN_ANDROID"], answer["MIN_IOS"], answer["MIN_DESKTOP"]) == (0, 0, 0)


def test_no_options_file_means_no_limit(monkeypatch, tmp_path):
    monkeypatch.setattr(service, "OPTIONS_FILE", str(tmp_path / "missing.json"))
    answer = service.get_version(None, {})
    assert (answer["MIN_ANDROID"], answer["MIN_IOS"], answer["MIN_DESKTOP"]) == (0, 0, 0)


def test_route_needs_no_sign_in():
    routes = [(m, p.pattern, f) for m, p, f in service.ROUTES]
    assert ("GET", "/verzija", service.get_version) in routes
