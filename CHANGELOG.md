# Changelog

All notable changes to `adanos-cli` will be documented in this file.

Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
Versioning: [Semantic Versioning](https://semver.org/spec/v2.0.0.html)

## [Unreleased]

## [1.36.3] - 2026-12-30

### Changed

- The CLI sends `from` and `to` dates only and no longer uses the deprecated `days` API parameter. `--days N` still selects the last N UTC days.
- `--days` together with `--from` now stops with a usage error before a request is sent.

## [1.36.2] - 2026-12-30

### Fixed

- Keep the dollar sign inside a symbol. Earlier versions sent `MS$F` as `MSF`, which is a different symbol. Direct ticker and token requests and the `compare` command now remove only one leading `$`. Search text stays unchanged.
- News and Reddit comparisons work when the API omits daily history, including with older supported Python SDKs. Reddit Crypto now makes one request per comparison.
- Cross-platform reports show validation errors for the affected source and keep the other results.

### API 1.60.1

- The CLI help now explains listing aliases. For example, `adanos compare GOOG GOOGL --platform x-stocks` can return one `GOOGL` row.

## [1.36.1] - 2026-12-22

- Show how to use listing aliases and read canonical tickers in `endpoint call --help`.
- Cover country-qualified listings and canonical ticker responses on API 1.58.2.

## [1.36.0] - 2026-12-06

- Add daily subreddit history commands for Reddit Stocks and Reddit Crypto, with date, subreddit and pagination options.
- Document the one-character search, pagination bounds and preferred Reddit Crypto `active_symbols` field.

## [1.35.0] - 2026-11-18

### Changed
- `adanos onboard register` now points to https://adanos.com/register and makes no API call. Accounts and API keys are created on adanos.com.
- `adanos onboard recover` now points to https://adanos.com/login, where you rotate the key on the account page. It makes no request.
- The onboarding guide, wizard, welcome screen and `capabilities` describe the new path: sign up or log in on adanos.com, create the key on https://adanos.com/account, then save it with `adanos login`.
- JSON output: `onboard register` and `onboard recover` keep their `kind` values but now return `ok`, `url` and `steps`. Fields from the old API responses such as `success`, `email` and `message` are gone. The guide JSON adds `register_url`, `login_url` and `account_url`. Its `steps` and `capabilities.auth.setup` now list the adanos.com steps instead of CLI commands.
- The legacy flags of `register`, `recover` and `redeem` still parse so old scripts reach the new message. Their values are ignored.

### Removed
- `adanos onboard redeem` no longer exchanges an emailed one-time token for a key. The command stays as a stub that exits with code 2 and `onboard_redeem_removed`.
- The CLI no longer calls the retired API registration, token redemption and recovery routes.
- The error codes `onboard_register_failed`, `onboard_recover_failed`, `onboard_redeem_failed` and `onboard_redeem_destination_required` are no longer emitted.

## [1.34.1] - 2026-11-16

### Changed
- Require Python SDK `adanos>=2.8.1` so CLI installs include the API `1.55.0` Polymarket response fixes.
- Document API `1.55.0` Polymarket Graph keys, ticker migration, and error behavior in the README and endpoint descriptions.
- Add local HTTP command regressions for Graph keys, nullable compare metrics, and nonzero exits for `404`, `422`, and `503`.

## [1.34.0] - 2026-10-13

### Added
- Add `--target` to `endpoint call sentiment.analyze` for sentiment about a company name or ticker.

### Changed
- Support API 1.54.0 and use `api.adanos.com` by default. Explicit saved, environment, and flag base URLs keep their precedence.
- Use `adanos.com` for website links, account recovery, package metadata, Homebrew, and the support email address.

## [1.33.0] - 2026-08-09

### Added
- Added a global, order-independent `--json` flag and structured JSON parser errors.
- Added `--token-stdin` for secure one-time onboarding token input.
- Added confirmation gates and `--force` for local profile, config, and watchlist deletion.
- Added direct multi-asset comparisons such as `adanos compare NVDA TSLA AAPL`; natural-language comparisons remain available through `adanos ask`.
- Added a fixed shell prompt with monthly API requests remaining and an explicit `/quota` refresh command.

### Changed
- Human market output now labels source activity precisely as mentions, trades, or tracked activity instead of the ambiguous `volume` label.
- The interactive shell now uses a clean wordmark by default and renders the bundled official Adanos mark in compatible iTerm2 sessions.
- Trader commands now lead with aggregate market behavior: `trending` and `search` no longer require a platform, `stats` defaults to all platforms, and `--platform` remains an optional source-level override.
- `scan`, watchlist symbols, briefing focus lists, and `compare` now accept natural space-separated asset lists while retaining the legacy flag/comma forms.
- Search summaries now show representative matching symbols and names instead of counts alone.
- Consensus output now describes its confidence score as data confidence.
- Explicit uppercase tickers in natural-language comparisons bypass unnecessary search calls before the four source comparisons.
- `--version` remains a conventional one-line response unless JSON is explicitly requested.
- Help and authentication examples now lead with hidden-prompt, stdin, or file-based secret input.
- The repository CLI audit now tests the requested binary and covers global JSON placement, structured parser errors, nested typo hints, and conventional version output.
- Text-mode token redemption now requires `--save` before consuming the one-time token; unsaved machine workflows must explicitly request JSON.

### Fixed
- Prevented onboarding identity, delivery tokens, natural-language queries, and help invocations from leaking into the local activity log.
- Converted onboarding transport failures into concise structured errors instead of tracebacks.
- Fixed nested typo suggestions so `adanos auth curent` suggests `adanos auth current`.

## [1.32.0] - 2026-08-09

### Changed
- Synced CLI error and semantic guidance with Adanos Market Sentiment API `1.49.0`.
- Structured compare-limit errors now show `max_items`, and data-availability errors show `available_since`.
- Documented nullable Polymarket `unique_traders` and stable per-UTC-day `trend_history` semantics.

## [1.31.0] - 2026-07-03

### Added
- Added explicit `--no-color`, `--no-input`, and `--plain` global flags.
- Added `--api-key-stdin` and `--api-key-file` for `login`, `auth login`, and `config set`.
- Added grouped and filterable `adanos endpoint list --platform ... --search ...`.
- Added an offline CLI audit script and CI step for stable help/output contracts.

### Changed
- Synced CLI human reports with Adanos Market Sentiment API `1.46.0`, including Polymarket `pulse`, representative `top_mentions` evidence, `market_status`, `daily_trend[].bullish_pct` / `bearish_pct`, and clearer `market_count` vs `current_market_count` breadth labels.
- Human output for endpoint-backed commands such as `trending`, `search`, `compare`, `stats`, `health`, and `endpoint call` now uses compact summaries/tables. Use `--json` or `--output json` for raw payloads.
- JSON report outputs now consistently include `kind` and `command`, with `subcommand` where relevant.
- Help output for `trending`, `endpoint call`, `watchlist`, `export`, and `scan` now starts from concrete examples.
- `capabilities` now documents output modes, secret input methods, config paths, exit codes, and the JSON contract.

### Fixed
- Fixed `adanos ask` routing so common crypto prompts such as `How does BTC look?`, `How does ETH look?`, `How does SOL look?`, and `compare BTC and ETH` use crypto report/compare flows instead of stock reports.
- Fixed `--output text` so explicit text mode is respected even when stdout is redirected.
- Replaced raw connection-refused runtime errors with a concise API base URL/network/proxy hint.
- `doctor` now reports corrupt `config.json` or `credentials.json` instead of silently treating them as empty.

## [1.30.0] - 2026-06-23

### Added
- Added `sentiment.analyze` endpoint coverage for `POST /sentiment/v1/analyze`.
- Added account status handling for `X-RateLimit-Reset-Monthly`.

### Changed
- Synced CLI endpoint/account behavior with Adanos Market Sentiment API `1.44.0`.
- Updated paid-account quota handling for finite monthly limits introduced by API `1.41.2`.

## [1.29.0] - 2026-05-31

### Changed
- Synced CLI endpoint coverage with Adanos Market Sentiment API `1.40.0`; no endpoint or flag additions were required.
- Raised the Python SDK dependency floor to `adanos>=2.5.0` so CLI installs use the API `1.40.0` models.

## [1.28.0] - 2026-05-25

### Changed
- Synced CLI endpoint coverage with Adanos Market Sentiment API `1.39.0`.
- Removed `--from`, `--to`, and `--days` from search endpoint calls and the top-level `adanos search` command; search endpoints now accept only `--limit` and use API-managed recent summary windows.

## [1.27.2] - 2026-05-21

### Fixed
- Improved endpoint error handling so API validation payloads are returned as CLI errors instead of successful endpoint results.
- Added a clear usage error for combining `--days` with both `--from` and `--to`.
- Removed `Recommended` wording from `--from` / `--to` help text.

## [1.27.1] - 2026-05-21

### Fixed
- Fixed top-level `adanos search` so `--limit` is accepted and period arguments are forwarded consistently.

## [1.27.0] - 2026-05-21

### Added
- Synced CLI endpoint and report coverage with Adanos Market Sentiment API `1.37.0`.
- Added recommended `--from` / `--to` period options for period-capable commands and endpoint calls.

### Changed
- Updated `/stats` handling expectations for API `1.36.0` compact standardized stats payloads.
- Kept `--days` working as a legacy v1-compatible shorthand and raised the Python SDK dependency floor to `adanos>=2.3.0`.

## [1.26.0] - 2026-05-19

### Added
- Synced endpoint coverage with Adanos Market Sentiment API `1.34.0`.
- Added `root.health` endpoint coverage and `adanos health --platform root`.
- Added raw mention `--offset` support across Reddit Stocks, News Stocks, X/Twitter Stocks, Polymarket Stocks, and Reddit Crypto endpoint calls.
- Documented Polymarket `current_market_count` as live active-market breadth.

### Changed
- Raised the Python SDK dependency floor to `adanos>=2.2.0` so CLI raw mention offset calls are supported by the installed SDK.

## [1.25.0] - 2026-04-29

### Added
- Added CLI endpoint coverage for raw mentions across Reddit Stocks, News Stocks, Reddit Crypto, X/Twitter Stocks, and Polymarket Stocks.
- Added `--include-inherited` for Reddit raw mention endpoint calls.
- Added `--dimension stocks` as an alias for main stock trending lists.

## [1.24.0] - 2026-04-20

### Changed
- Updated reports and screeners for API `1.25.0` canonical fields, using `mentions`, `sentiment_score`, and `total_upvotes` instead of removed response aliases.
- Relaxed the Python SDK dependency to allow the `adanos` 2.x release line.

## [1.23.0] - 2026-04-12

### Added
- Added `x-stocks.stock.explain` endpoint coverage and X/Twitter explanation context in stock/explain reports.

## [1.22.0] - 2026-03-27

### Added
- Added `market-sentiment` endpoint coverage across Reddit Stocks, News Stocks, Reddit Crypto, X/Twitter Stocks, and Polymarket Stocks in `adanos endpoint list` and `adanos endpoint call`.

### Changed
- Renamed CLI metadata and header text from `Adanos Finance Sentiment CLI` to `Adanos Market Sentiment CLI`.

## [1.21.0] - 2026-03-19

### Added
- Search commands now support `days` and `limit` across Reddit, News, X, Crypto, and Polymarket.

### Changed
- CLI endpoint output now matches the live API search `summary` contract and the enriched compare responses.
- CLI reports now prefer canonical `mentions` while still accepting the legacy `total_mentions` alias from the API.
- Published CLI builds now depend on the standalone `adanos` Python SDK, with a runtime fallback for older environments still using `stocksentiment`.

## [1.20.5] - 2026-03-17

### Changed
- Updated CLI onboarding to the live email-first auth flow: `register` now waits for verification instructions by email, and `redeem` now uses the new secure token redemption endpoint.

## [1.20.4] - 2026-03-17

### Added
- Added `adanos onboard recover --email ...` so existing users can trigger the secure email-based recovery flow from the CLI without exposing recovery tokens in terminal output.

## [1.20.3] - 2026-03-16

### Fixed
- Standalone release binaries now boot through a package-safe PyInstaller entry point instead of failing on relative imports.
- Shell installer checksum verification now accepts the `release-upload/` paths emitted by the binary release workflow.

## [1.20.2] - 2026-03-15

### Changed
- PyPI package metadata now points `Homepage` to `https://adanos.org` while keeping API documentation under `https://api.adanos.org/docs`.
- Release binary automation now uses supported GitHub macOS runners for both Intel and Apple Silicon builds.
- Homebrew formula output is now attached directly to each published GitHub Release alongside the binary archives.

## [1.20.1] - 2026-03-15

### Changed
- PyPI publishing now triggers only from a published GitHub Release in `adanos-software/adanos-cli`.
- Binary release automation now attaches artifacts to the published GitHub Release that owns the version tag.
- Package metadata now links directly to the public repository, releases page, PyPI project, and API docs.
- Public README was trimmed to user-facing install and usage guidance, keeping release operations out of the public surface.

## [1.20.0] - 2026-03-15

### Added
- First public standalone `adanos-cli` repository under `adanos-software/adanos-cli`.
- Public README focused on install, auth, trader workflows, and agent-friendly JSON usage.
- Standalone GitHub Actions CI for tests, build, and wheel smoke installation.
- Standalone binary release workflow for macOS and Linux, plus Homebrew formula generation.
- Standalone Trusted Publishing workflow for `adanos-cli` on PyPI from this repository.

### Changed
- CLI packaging now builds from the repository-local `src/` layout instead of monorepo-specific paths.
- Binary build tooling now reads the CLI package version directly from the package itself.
- CLI runtime no longer falls back to monorepo-local SDK imports when the published Python SDK is missing.
- PyPI release ownership moved out of the API monorepo and into `adanos-software/adanos-cli`.
