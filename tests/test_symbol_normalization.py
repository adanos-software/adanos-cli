"""A `$` before a symbol is dropped; one inside it stays, so `MS$F` (a preferred share) is never sent as `MSF`."""

from __future__ import annotations

from argparse import Namespace
from typing import Any

import pytest

from adanos_cli.endpoints import invoke_endpoint
from adanos_cli.main import _resolve_stock_ticker
from adanos_cli.summaries import (
    build_crypto_compare_report,
    build_crypto_report,
    build_stock_compare_report,
    build_stock_report,
)
from adanos_cli.utils import CliUsageError, csv_to_list


class _Source:
    """One API service that records the symbols it is asked for."""

    def __init__(self) -> None:
        self.sent: dict[str, Any] = {}

    def __getattr__(self, name: str):
        def call(*args: Any, **_kwargs: Any) -> dict[str, Any]:
            self.sent[name] = args[0] if args else None
            return {}

        return call


class _Client:
    def __init__(self) -> None:
        self.news, self.reddit, self.x, self.polymarket, self.crypto = (_Source() for _ in range(5))


def test_symbol_lists_drop_only_a_leading_dollar() -> None:
    assert csv_to_list(" $tsla,TSLA,MS$F,ms$f, $ ,brk.b") == ["TSLA", "MS$F", "BRK.B"]


@pytest.mark.parametrize(("sent", "expected"), [("$tsla", "TSLA"), (" tsla ", "TSLA"), ("ms$f", "MS$F")])
def test_reports_send_the_symbol_without_a_leading_dollar(sent: str, expected: str) -> None:
    client = _Client()

    build_stock_report(client, sent, days=7)
    build_stock_compare_report(client, [sent, "NVDA"], days=7)
    build_crypto_report(client, sent, days=7)
    build_crypto_compare_report(client, [sent, "BTC"], days=7)

    for source in (client.news, client.reddit, client.x, client.polymarket):
        assert source.sent["stock"] == expected
        assert source.sent["compare"] == [expected, "NVDA"]
    assert client.crypto.sent["token"] == expected
    assert client.crypto.sent["compare"] == [expected, "BTC"]


def test_ticker_resolution_never_falls_back_to_a_symbol_without_its_inner_dollar(monkeypatch) -> None:
    queries: list[str] = []
    monkeypatch.setattr("adanos_cli.main._iter_stock_search_hits", lambda _client, query: queries.append(query) or [])

    assert _resolve_stock_ticker(_Client(), "MS$F", "MS$F") == (None, None, None)
    assert "MSF" not in queries
    assert _resolve_stock_ticker(_Client(), "$tsla", "$tsla")[0] == "TSLA"


@pytest.mark.parametrize(("endpoint", "flag", "raw", "expected"), [
    ("reddit-stocks.stock", "ticker", "$TSLA", "TSLA"),
    ("reddit-crypto.token.mentions", "symbol", "$btc", "BTC"),
    ("x-stocks.stock.explain", "ticker", "$SAP.DE", "SAP.DE"),
    ("news-stocks.stock.mentions", "ticker", "MS$F", "MS$F"),
    ("polymarket-stocks.stock", "ticker", "$$TSLA", "$TSLA"),
    ("x-stocks.search", "q", "$tsla", "$tsla"),
])
def test_direct_endpoints_strip_one_prefix_only_for_asset_paths(endpoint, flag, raw, expected):
    client = _Client()
    invoke_endpoint(client, endpoint, Namespace(limit=None, offset=None, **{flag: raw}))
    assert [v for src in vars(client).values() for v in src.sent.values()] == [expected]


def test_empty_cashtag_is_not_a_path_segment():
    with pytest.raises(CliUsageError, match="ticker"):
        invoke_endpoint(_Client(), "x-stocks.stock", Namespace(ticker=" $ "))


def test_stock_report_marks_an_invalid_x_share_class_as_an_error():
    client = _Client()
    client.x.stock = lambda *a, **kw: {"detail": [{"loc": ["path", "ticker"], "msg": "Invalid ticker"}]}

    report = build_stock_report(client, "BRK.B", days=1)

    assert report["reddit"]["ok"] is True
    assert report["x"]["ok"] is False
    assert report["x"]["error"] == "path.ticker: Invalid ticker"
