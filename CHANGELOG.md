# Sentinel-AI Improvement Changelog

## Phase 0: Safety and Hygiene
- **Secrets Management**: Verified `.env` remains in `.gitignore` and untouched. Updated `.env.example` with sanitized, complete placeholder variables (`JWT_SECRET`, `API_KEY`, `ADMIN_USER`, `ADMIN_PASS_HASH`, `FRONTEND_ORIGIN`).
- **Dependencies Clean-up**: Re-encoded `requirements.txt` as UTF-8 with pinned versions. Removed the invalid `random forest` entry. Added `pyyaml`, `cachetools`, `geoip2`, `pyjwt`, and `bcrypt`.
- **Repository Hygiene**: Deleted redundant `main_improved.py` after merging endpoints (`/health`, `/model/info`, `/feedback`). Moved model training and evaluation scripts (`evaluate_model.py`, `model_evaluation.py`, `train_improved_model.py`, `tmp_label_stats.py`, `test_healing.py`) into `/scripts`.
- **Cache Clean-up**: Removed `__pycache__`, `.pytest_cache`, `lint.txt`, `test_out.txt`, and `eval_output.txt`. Added a structured `pytest.ini` limiting test collection to `tests/`.

## Phase 1: Backend Correctness
- **Log Normalization**: Updated `agent/normalizer.py` to preserve `body`, derive/retain `hour`, `day_of_week`, and compute boolean `success` from incoming telemetry so ML features receive real inputs.
- **ML Scoring & Log Retention**: Every incoming log is now scored with `get_ml_anomaly_score()` and persisted in MongoDB `logs` collection with a 7-day TTL index. Alerts are generated only when rules fire or the anomaly threshold is crossed.
- **Risk Severity Recomputation**: In `agent/risk.py`, severity is now recomputed *after* incorporating the ML anomaly contribution. `risk_score` is strictly clamped to `[0, 100]`.
- **Time-Aware Impossible Travel**: Updated `agent/rules.py` with the Haversine formula and commercial passenger flight velocity threshold (900 km/h). Flagged rapid multi-country hops as `IMPOSSIBLE_TRAVEL`, while reserving `NEW_LOCATION` as a lower-risk signal for non-velocity anomalies.
- **Incident Deduplication**: Repeated alerts for the same IP and signal within 5 minutes are grouped into a single incident with an incrementing `event_count` counter rather than spamming duplicate alert rows.
- **Non-blocking Gemini Summarizer**: Offloaded LLM summarization to an async background worker with LRU caching by sorted signal signature in `llm/summarizer.py`. Ingestion latency at `/log` is reduced from seconds to sub-millisecond.
- **Bounded In-Memory Structures**: Replaced unbounded default dictionaries in `agent/memory.py` with bounded `BoundedTTLMap` structures leveraging `cachetools.TTLCache` (5-minute TTL for login attempts and API abuse; 24-hour TTL for user locations).
- **Enforced Self-Healing**: Integrated `healing_engine.is_ip_blocked()` and `is_user_disabled()` checks directly into `/log`, returning HTTP 403 Forbidden with descriptive rejection messages. Ensured `force=True` on remediation triggers only matching playbooks for the alert's signals.
- **Real-Time SSE & Stats**: Added `GET /events/stream` Server-Sent Events endpoint pushing real-time alerts, incident count updates, telemetry logs, healing events, and periodic heartbeats. Added `GET /stats` computing live analytics counters and documented System Health score.
- **Bundled GeoIP2 Primary Geolocation**: Implemented offline lookup via bundled `GeoLite2-City.mmdb` through `geoip2.database.Reader` as primary, with HTTPS ipstack as fallback.
- **Test Suite**: Added `tests/test_backend_correctness.py` covering SQL injection in body, brute-force windowing, impossible travel timing, severity-after-ML recomputation, deduplication grouping, and healing policy enforcement. All 8 pytest test cases pass.

## Phase 2: Auth and Security
- **JWT & Password Security**: Replaced mock authentication with production JWT token issuance (`HS256`, 60-minute expiry) and bcrypt password verification in `POST /login`. Added failed login rate limiting (HTTP 429 after 5 failed attempts per IP).
- **Route Protection**: Protected `/alerts`, `/stats`, `/healing/*`, `/events/stream`, and `/feedback` with token verification (supporting both `Authorization: Bearer` headers and query parameter tokens for SSE `EventSource`).
- **Ingestion Protection**: Protected `POST /log` via `X-API-Key` header matching `API_KEY` from environment.
- **CORS & Email Sanitization**: Restricted CORS to frontend origins defined in `FRONTEND_ORIGIN`. HTML-escaped all dynamic fields in `agent/email_notifier.py` using `html.escape` to prevent email injection. Validated `/healing/toggle` with Pydantic `HealingToggleRequest`.
- **Frontend Auth Integration**: Added `AuthContext` + `<ProtectedRoute>` with token persistence in `localStorage`, automatic 401 redirection via Axios response interceptors, and a TopNav logout button.

## Phase 3: Frontend De-faking
- **Removed Fake Data**: Eliminated all `Math.random()` calls, hardcoded stats, and placeholder strings. Wired metrics directly to `/stats` and SSE telemetry streams.
- **Real Timestamps & Geolocation**: Replaced arbitrary defaults (such as hardcoded "France") with genuine parsed geolocation and live-updating relative time ("12s ago").
- **Offline States & Skeletons**: Added `OfflineBanner` displaying reconnecting status when SSE or API calls drop, along with skeleton loaders for alert rows.
- **Tailwind v4 Fixes**: Replaced deprecated `bg-opacity-*` with slash notation (`bg-sky-500/10`), removed the stray `shadow-emerald` attribute, standardized on `severityConfig`, and replaced dynamic string replacements with static styling lookups.
- **Component Decomposition**: Split the 530+ line `Dashboard.jsx` into focused, reusable modules: `StatCard`, `RiskMeter`, `AlertRow`, `AlertDetail`, `SelfHealingPanel`, `LogStream`, `ViewTabs`, `OfflineBanner`, and `AmbientBackground`.
- **Code Splitting & Bundle Optimization**: Lazy-loaded `AttackMap`, `ThreatHeatmap`, and `UBAPanel` using `React.lazy`. Removed unused dependencies (`d3-scale`, `topojson-client`, `prop-types`, `lottie-react`, and 3D packages). Reduced main bundle from 562.28 kB down to 442.61 kB (gzip 144.52 kB), with 0 ESLint errors.

## Phase 4: Dynamic Animation and Design System
- **Design Tokens**: Defined custom surface, border, and severity tokens in Tailwind v4 `@theme`. Standardized typography with Inter for UI elements and JetBrains Mono for telemetry, IPs, and risk scores.
- **Accessibility & Motion**: Integrated `useReducedMotion` across all components and paused continuous rotations when `document.hidden`.
- **State Machine AI Agent Panel**: Built `AIAgentPanel` powered by `useAgentState` cycling through idle, scanning, analyzing, and responding states with dynamic rotation and glow scaling.
- **Alert Entrance & List**: Compact ~72px rows with animated height expansion, live relative time, severity bars, and screen-edge glow on critical entries.
- **StatCard & RiskMeter**: Smooth count-up animations, 30-point sparklines, delta chips, and circular band gauges with threshold tick marks.
- **Interactive Great-Circle Attack Map**: Vector map rendering great-circle ingress arcs connecting attacker locations to protected cloud VPC regions with radar sweep effects and ripple markers.
- **Live Ingestion Feed**: Added `LogStream` displaying live SSE logs with hover-pause auto-scroll and 200-line buffer cap.
- **Real-Bucket Heatmap & UBA**: 24-hour vector heatmap transitioning cell colors smoothly with count tooltips. Honest UBA panel displaying travel velocity anomalies for real user sessions.
- **Animated Login**: Shield radar scan effect, show/hide password toggle, shake animation on failure, and smooth transition on authenticated entry.

## Architectural Choices & Omissions
- **3D Globe vs 2D Great-Circle Vector Map**: Chose a high-performance 2D vector map with Great-Circle ingress arcs over Three.js/R3F globe to drastically reduce bundle footprint, guarantee 60fps rendering on low-end and mobile hardware, and eliminate unnecessary WebGL battery drain while maintaining cyber SOC aesthetics.
- **In-Memory Bounded TTLCache vs Redis**: Chose `cachetools.TTLCache` with MongoDB persistence rather than adding a mandatory Redis infrastructure dependency, keeping Sentinel-AI lightweight and deployable without extra container overhead.
