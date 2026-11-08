# Phase 7 — Technical Implementation Map

**Repository:** GaurviDEEP
**Working Branch:** `phase7-research`
**Base Commit:** `c978968ec822aa20453920c8708673fcaa736695`
**Governing Standard:** Pre-registered, modular, fail-closed quantitative research architecture.
**Created:** 2026-10-05

---

## 1. Architectural Architecture & Module Mapping

```mermaid
flowchart TD
    subgraph Phase7Package["Dedicated Phase 7 Package (phase7/)"]
        subgraph Data["1. Data Engine (phase7/data/)"]
            Contracts["contracts.py<br/>(Pydantic Schemas & Hashes)"]
            Universe["universe.py<br/>(PIT Nifty 500 Builder)"]
            Loaders["loaders.py<br/>(Cutoff-Enforced Loaders)"]
            CAEngine["corporate_actions.py<br/>(Splits & Bonuses)"]
        end

        subgraph Targets["2. Target Engine (phase7/targets/)"]
            T20["engine.py<br/>(20d Sector-Relative & 60d Residual)"]
        end

        subgraph Validation["3. Validation (phase7/validation/)"]
            WF["walk_forward.py<br/>(10 Expanding Folds)"]
            PE["purge_embargo.py<br/>(Purge >=20d, Embargo >=5d)"]
        end

        subgraph Features["4. Features (phase7/features/)"]
            Mom["momentum.py<br/>(12-1m, 6m Rel, 3m Res)"]
            Qual["quality.py<br/>(SUE, Cash Flow, Dilution)"]
            Val["valuation.py<br/>(Percentiles, Yields)"]
        end

        subgraph Models["5. Models (phase7/models/)"]
            Baselines["baselines.py<br/>(EW, Sector-Neutral, Momentum)"]
            Linear["linear.py<br/>(Ridge, ElasticNet)"]
            Trees["tree.py<br/>(LightGBM, XGBoost)"]
            Rankers["ranking.py<br/>(LambdaRank)"]
        end

        subgraph Portfolio["6. Portfolio & Execution (phase7/portfolio/)"]
            Cons["construction.py<br/>(Top 20 Long-Only, EW)"]
            Costs["costs.py<br/>(25, 50, 75 bps Staged Costs)"]
            Risk["constraints.py<br/>(Max 5% Stock, 25% Sector)"]
        end

        subgraph Metrics["7. Metrics & Robustness (phase7/metrics/)"]
            RankIC["ranking.py<br/>(Rank IC, Monotonicity)"]
            Perf["performance.py<br/>(Sharpe, Sortino, Calmar, MaxDD)"]
            Robust["deflated_sharpe.py<br/>(Bootstrap, DSR, PBO)"]
        end

        subgraph Gov["8. Governance & Auditing (phase7/governance/)"]
            Reg["registry.py<br/>(Append-Only Experiment Store)"]
            DecLog["decision_log.py<br/>(Decision Ledger)"]
            Bound["boundary.py<br/>(Phase 6 Vault Defense)"]
        end

        subgraph Shadow["9. Live Shadow (phase7/live_shadow/)"]
            Ledger["ledger.py<br/>(Append-Only Predictions)"]
            Eval["evaluator.py<br/>(T+1 Executable Returns)"]
        end
    end

    Data --> Targets
    Data --> Features
    Targets --> Validation
    Features --> Validation
    Validation --> Models
    Models --> Portfolio
    Portfolio --> Metrics
    Metrics --> Gov
    Gov --> Shadow
```

---

## 2. Existing Modules to Reuse vs Quarantined Code

### 2.1 Existing Modules to Reuse (with Adaptation)
1. **`scripts/phase6/corporate_action_engine.py` $\to$ `phase7/data/corporate_actions.py`:**
   - Reuse verified regex parsing for NSE bonus and split circulars (`bonus N:D`, `split from X to Y`).
   - Enhance to handle cash dividends and compute cumulative Total Return adjustment factors.
2. **`scripts/phase6/data_loader.py` Pattern $\to$ `phase7/data/loaders.py`:**
   - Adopt the strict fail-closed boundary enforcement pattern (`_validate_date_bounds`, `PreRegistrationDataLeakError`).
   - Reconfigure for Phase 7 temporal split boundaries and multi-table schemas.
3. **`data/fundamentals/sue_features_quarterly.csv`:**
   - Ingest as verified historical point-in-time standardized unexpected earnings data for 134 equities (2018–2025).
4. **`scripts/verification/*_stress_test.py` $\to$ `phase7/metrics/robustness.py`:**
   - Reuse calculation logic for maximum drawdowns, underwater series, and Covid-period regime stress slicing.

### 2.2 Modules Requiring Complete Isolation or Quarantining
1. **`features/universe.py`:**
   - **Status:** The static legacy universe is prohibited as a Phase 7 universe provider and protected by automated boundary tests.
   - **Phase 7 Replacement:** `phase7/data/universe.py` constructs dynamic, point-in-time universes per date.
2. **`features/indicators.py`:**
   - **Quarantine:** Contains 27 legacy technical indicators (RSI, MACD, Stochastics, Williams %R) which are not authorized in Phase 7 without an approved preregistered amendment.
3. **`service/app.py` & `service/routes_*.py`:**
   - **Quarantine:** Production API endpoints. Phase 7 research code must have zero runtime coupling with FastAPI service routes.
4. **`service/models/*`:**
   - **Quarantine:** Legacy model weights (`.pt`, `.pkl`) and cached states must never be loaded into Phase 7 pipelines.
5. **Phase 6 Scripts (`scripts/phase6/*`):**
   - **Quarantine:** Phase 6 models evaluated single-stock 5-day directional binary labels. Must remain untouched as historical records.

---

## 3. Proposed Phase 7 Package Structure

```
GaurviDEEP/
├── config/
│   └── phase7.yaml                     # Frozen Phase 7 research configuration
├── phase7/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   ├── contracts.py                # Pydantic schemas, column validators, hash checkers
│   │   ├── universe.py                 # Point-in-time eligible universe builder & filters
│   │   ├── loaders.py                  # Strict time-bounded data loaders with fail-closed checks
│   │   └── corporate_actions.py        # Corporate action split/bonus/dividend adjustment engine
│   ├── targets/
│   │   ├── __init__.py
│   │   ├── contracts.py                # TargetSpecificationRecord, PredictionEventRecord, observation records, enums
│   │   ├── returns.py                  # Discrete return calculation, price adjustment compatibility validation
│   │   ├── alignment.py                # T+1 forward trading date alignment engine, session counting, duplicate checks
│   │   ├── sector_relative.py          # 20-day sector-relative forward target calculation engine, PIT sector resolution
│   │   ├── residual.py                 # 60-day beta-adjusted residual target calculation engine, PIT beta validation
│   │   └── audit.py                    # Target dataset quality audit, zero-performance invariant enforcement
│   ├── features/
│   │   ├── __init__.py
│   │   ├── momentum.py                 # 12-1m, 6m sector-rel, 3m residual, 52w high distance
│   │   ├── quality.py                  # SUE, cash flow, debt, margin, and dilution metrics
│   │   └── valuation.py                # Sector-relative valuation percentiles and yields
│   ├── validation/
│   │   ├── __init__.py
│   │   ├── walk_forward.py             # >=10 expanding walk-forward fold generator
│   │   └── purge_embargo.py            # Purge (>=20d) and embargo (>=5d) interval masking
│   ├── models/
│   │   ├── __init__.py
│   │   ├── baselines.py                # EW universe, Sector-neutral EW, 12-1 Momentum, Composites
│   │   ├── linear.py                   # Fold-local Ridge regression, ElasticNet
│   │   ├── tree.py                     # Constrained LightGBM & XGBoost regressors
│   │   └── ranking.py                  # LightGBM LambdaRank & XGBoost pairwise ranking
│   ├── portfolio/
│   │   ├── __init__.py
│   │   ├── construction.py             # Top 20 long-only, weekly rebalance, equal-weight allocation
│   │   ├── costs.py                    # Granular transaction-cost engine (STT, GST, spread, impact)
│   │   └── constraints.py              # Max 5% stock, 25% sector, liquidity cap (<=5% 60d MDTV)
│   ├── metrics/
│   │   ├── __init__.py
│   │   ├── ranking.py                  # Cross-sectional Rank IC, monotonicity, quintile spreads
│   │   ├── performance.py              # Net Sharpe, Sortino, Calmar, Max Drawdown, Turnover
│   │   └── deflated_sharpe.py          # Block-bootstrap CIs, Deflated Sharpe, PBO estimation
│   ├── governance/
│   │   ├── __init__.py
│   │   ├── registry.py                 # Append-only experiment trial ledger (JSONL/Parquet)
│   │   ├── decision_log.py             # Preregistration amendment and decision logging
│   │   ├── boundary.py                 # Guard tests asserting zero Phase 6 vault intrusion
│   │   └── schemas.py                  # JSON schema validation for phase7.yaml
│   └── live_shadow/
│       ├── __init__.py
│       ├── ledger.py                   # Append-only live prediction recording (SELECT/WATCH/NO_OPP)
│       └── evaluator.py                # T+1 executable price outcome grader & health auditor
├── tests/phase7/               # Test suites (uses rootdir discovery without __init__.py)
│   ├── test_point_in_time_integrity.py
│   ├── test_no_future_features.py
│   ├── test_universe_survivorship.py
│   ├── test_data_loaders.py
│   ├── test_corporate_action_adjustments.py
│   ├── test_target_contracts.py
│   ├── test_target_isolation.py
│   ├── test_target_alignment.py
│   ├── test_sector_relative_targets.py
│   ├── test_residual_targets.py
│   ├── test_target_terminal_handling.py
│   ├── test_purge_embargo.py
│   ├── test_fold_local_preprocessing.py
│   ├── test_transaction_costs.py
│   ├── test_portfolio_constraints.py
│   ├── test_experiment_registry.py
│   ├── test_prediction_immutability.py
│   ├── test_phase6_boundary.py
│   └── test_config_schema.py
└── artifacts/phase7/
    └── .gitkeep
```

---

## 4. Proposed Implementation by Milestone

| Milestone | Key Deliverables | Code & Configuration Modules | Unit & Guard Tests |
|---|---|---|---|
| **M1: Preregistration & Config** | Preregistration document, execution plan, data dictionary, model card template, YAML config, boundary guard | `config/phase7.yaml`, `phase7/__init__.py`, `phase7/governance/__init__.py`, `phase7/governance/schemas.py` | `tests/phase7/test_phase6_boundary.py`, `tests/phase7/test_config_schema.py` |
| **M2: Data Contracts & Universe** | Data contracts, PIT universe builder, exclusion codes, CA engine | `phase7/data/contracts.py`, `phase7/data/universe.py`, `phase7/data/loaders.py`, `phase7/data/corporate_actions.py` | `tests/phase7/test_point_in_time_integrity.py`, `tests/phase7/test_universe_survivorship.py`, `tests/phase7/test_corporate_action_adjustments.py` |
| **M3: Target Engine** | 20d sector-relative target, 60d residual target, T+1 forward alignment, terminal policies, audit engine | `phase7/targets/contracts.py`, `phase7/targets/returns.py`, `phase7/targets/alignment.py`, `phase7/targets/sector_relative.py`, `phase7/targets/residual.py`, `phase7/targets/audit.py` | `tests/phase7/test_target_contracts.py`, `tests/phase7/test_target_isolation.py`, `tests/phase7/test_target_alignment.py`, `tests/phase7/test_sector_relative_targets.py`, `tests/phase7/test_residual_targets.py`, `tests/phase7/test_target_terminal_handling.py` |
| **M4: Walk-Forward Validation** | 10 expanding folds, purge ($\ge 20$d), embargo ($\ge 5$d), fold-local scaling | `phase7/validation/walk_forward.py`, `phase7/validation/purge_embargo.py` | `tests/phase7/test_purge_embargo.py`, `tests/phase7/test_fold_local_preprocessing.py` |
| **M4.8 / M4.9A: Safe NSE Adapter & Single-Use Authorization Guard** | Fail-closed adapter package, HTTP denial detection, normalization, manifests, single-use scope-bound authorization marker, atomic consumption | `phase7/sources/contracts.py`, `phase7/sources/authorization.py`, `phase7/sources/pilot_guard.py`, `phase7/sources/pilot.py`, `phase7/sources/__init__.py` | `tests/phase7/test_source_authorization.py`, `tests/phase7/test_source_pilot_guard.py`, `tests/phase7/test_source_pilot_guardrails.py`, `tests/phase7/test_source_isolation.py` |
| **M5: Non-ML Baselines** | EW universe, Sector-neutral EW, 12-1 Momentum, Multi-factor composite | `phase7/models/baselines.py`, `phase7/metrics/ranking.py`, `phase7/metrics/performance.py` | `tests/phase7/test_baselines_reproducibility.py` |
| **M6: Linear Models** | Ridge regression, ElasticNet, append-only experiment logging | `phase7/models/linear.py`, `phase7/governance/registry.py` | `tests/phase7/test_linear_models.py`, `tests/phase7/test_experiment_registry.py` |
| **M7: Tree & Ranking Models** | Constrained LightGBM, XGBoost, LambdaRank, feature stability | `phase7/models/tree.py`, `phase7/models/ranking.py` | `tests/phase7/test_ranking_models.py` |
| **M8: Portfolio & Cost Engine** | Top 20 allocation, constraints (5% stock, 25% sector), 25/50/75 bps costs | `phase7/portfolio/construction.py`, `phase7/portfolio/costs.py`, `phase7/portfolio/constraints.py` | `tests/phase7/test_transaction_costs.py`, `tests/phase7/test_portfolio_constraints.py` |
| **M9: Robustness & Multiple Testing** | 6 regimes, sector attribution, jackknife (drop best month/5 trades), DSR, PBO | `phase7/metrics/deflated_sharpe.py`, `phase7/metrics/robustness.py` | `tests/phase7/test_deflated_sharpe.py`, `tests/phase7/test_regime_stability.py` |
| **M10: Development Freeze** | Candidate model card, freeze manifest, environment lock, holdout procedure | `docs/PHASE7_CANDIDATE_MODEL_CARD.md`, `artifacts/phase7/freeze_manifest.json` | Full test suite verification |
| **M11: Sealed Holdout Evaluation** | Single holdout run on new Phase 7 vault, immutable results log | `phase7/governance/holdout_audit.py` | `tests/phase7/test_holdout_access_integrity.py` |
| **M12: Live Shadow Portfolio** | Append-only shadow ledger, weekly predictions, $t+1$ tracking | `phase7/live_shadow/ledger.py`, `phase7/live_shadow/evaluator.py` | `tests/phase7/test_prediction_immutability.py` |

---

## 5. Data Flow and Integrity Architecture

```
Point-in-Time Data Sources
  ├── NSE Historical Daily OHLCV + Turnover (Adjusted for splits/bonuses)
  ├── Point-in-Time Nifty 500 Additions/Deletions with Effective Dates
  ├── Sector & Industry Reclassification Master with Effective Dates
  └── Corporate Disclosures with broadCastDate / first_seen_timestamp
       │
       ▼
[phase7.data.loaders & contracts]
  ├── Validates row hashes, monotonic timestamps, schema types
  └── Refuses any row with timestamp > fold_cutoff_timestamp
       │
       ▼
[phase7.targets.engine] ─── (Isolated from Feature Engine)
  ├── target_20d_sector_relative = stock_ret(t+1 -> t+20) - sector_ret(t+1 -> t+20)
  └── target_60d_residual = stock_ret(t+1 -> t+60) - beta * market_ret(t+1 -> t+60)
       │
       ▼
[phase7.validation.walk_forward]
  ├── Defines Fold k: Train[t0 -> tk], Test[tk + Purge + Embargo -> tk + Window]
  ├── Fits Preprocessing (imputation, winsorization, rank-scaling) STRICTLY on Train fold
  └── Evaluates Cross-Sectional Rank IC & Monotonicity on Out-of-Sample Test fold
       │
       ▼
[phase7.portfolio.construction & costs]
  ├── Ranks eligible universe cross-sectionally
  ├── Filters: Liquidity >= INR 10 cr MDTV, Price >= INR 20, 252d history
  ├── Selects Top 20 stocks; weights: min(equal_weight, 5% max stock weight)
  ├── Bounds sector exposure <= 25%
  └── Simulates execution at next-session executable price with 25/50/75 bps cost deduction
       │
       ▼
[phase7.governance.registry]
  └── Appends immutable trial record (hashes, parameters, IC, Sharpe, Drawdown, decision)
```

---

## 6. Dependency Plan & Environment Strategy

1. **Python Runtime Resolution (BLK-06):**
   - The current default host Python runtime (Python 3.14.4) encounters fatal Windows memory access violations in pandas datetime indexing.
   - For all Phase 7 research execution and testing, configure execution under Python 3.11 (`C:\Users\r_chh\AppData\Local\Programs\Python\Python311\python.exe`) or Python 3.12 (matching GitHub Actions).
2. **Package Version Pinning:**
   - Standardize dependencies via an explicit `requirements-phase7.txt` referencing pinned versions:
     - `numpy==2.2.*` or `numpy>=1.26,<3`
     - `pandas>=2.2,<3`
     - `scikit-learn>=1.5,<2`
     - `lightgbm>=4.5`
     - `xgboost>=3.0`
     - `scipy>=1.14`
     - `pyyaml>=6.0`
     - `pydantic>=2.10`
     - `pytest>=8.0`

---

## 7. Explicit List of Files Proposed for Milestone 1

Upon receiving explicit owner approval (`APPROVE MILESTONE 1`), Milestone 1 will author and commit exactly the following set of governance, documentation, and configuration files:

### Documentation Deliverables:
1. `docs/PHASE7_RESEARCH_PREREGISTRATION.md` (Formal binding preregistration document).
2. `docs/PHASE7_EXECUTION_PLAN.md` (Step-by-step operational research protocol).
3. `docs/PHASE7_DATA_DICTIONARY.md` (Formal schemas, column definitions, units, and timestamps).
4. `docs/PHASE7_MODEL_CARD_TEMPLATE.md` (Standardized reporting card for candidate models).
5. `docs/PHASE7_HOLDOUT_PROTOCOL.md` (Sealed holdout partitioning, blinding, and verification rules).
6. `docs/PHASE7_LIVE_SHADOW_PROTOCOL.md` (Paper trading ledger, execution delay, and audit standards).
7. `docs/PHASE7_DECISION_LOG.md` (Append-only record of all research decisions and amendments).

### Configuration & Schema Deliverables:
8. `config/phase7.yaml` (Machine-readable configuration specifying targets, folds, universe, features, costs).
9. `phase7/__init__.py` (Phase 7 top-level package initialisation).
10. `phase7/governance/__init__.py` (Governance package initialisation).
11. `phase7/governance/schemas.py` (Pydantic / JSON schema validator for `config/phase7.yaml`).

### Guard Tests:
12. `tests/phase7/__init__.py`
13. `tests/phase7/test_phase6_boundary.py` (Automated CI test asserting zero intrusion on Phase 6 vaults or files).
14. `tests/phase7/test_config_schema.py` (Automated CI test verifying validity of `config/phase7.yaml`).

No quantitative models will be trained, and no market data will be ingested during Milestone 1.

---

## 8. Milestone 2 Delivered Artifacts & Requirements-to-Tests Matrix

Milestone 2 delivered canonical data contracts, point-in-time universe interfaces, corporate action adjustments, and fail-closed loaders under the status **`CONTRACT_READY_REAL_DATA_BLOCKED`**:

### Delivered Modules (`phase7/data/`):
1. `phase7/data/__init__.py`: Package export initialization.
2. `phase7/data/contracts.py`: Frozen dataclasses (`DailyPriceRecord`, `PITMembershipRecord`, `PITMembershipEventRecord`, `PITSectorClassificationRecord`, `CorporateActionAdjustmentRecord`, `EligibilitySuspensionRecord`, `PITFinancialStatementRecord`, `PITCorporateAnnouncementRecord`, `PITShareholdingRecord`), enums (`TradedValueStatus`, `PriceAdjustmentState`, `CorporateActionType`, `ExclusionReason`), event-to-interval conversion (`convert_membership_events_to_intervals`), and deterministic SHA-256 `compute_row_hash`.
3. `phase7/data/corporate_actions.py`: `CorporateActionEngine` handling splits, bonuses, cash dividends, total-return factor adjustments, canonical alias mapping, double-adjustment rejection, and fail-closed routing for complex actions (`MANUAL_REVIEW`).
4. `phase7/data/universe.py`: `PointInTimeUniverseBuilder` implementing 252-day history, 60-day MDTV $\ge$ INR 10 crore, and price $\ge$ INR 20 filters, multi-reason exclusion codes, deterministic universe hash, and granular status outputs (`SUCCESS`, `BLOCKED_MISSING_MEMBERSHIP`, `BLOCKED_MISSING_PRICE_LIQUIDITY`, `BLOCKED_MISSING_SECTOR_HISTORY`, `VALID_EMPTY_UNIVERSE`).
5. `phase7/data/loaders.py`: Streaming fail-closed CSV and JSONL loaders (`CSVDataLoader`, `JSONLinesDataLoader`, `parse_membership_event_row`) tracking 1-based row numbers, rejection reasons, non-zero coercion of malformed values, and duplicate key detection.
6. `phase7/data/audit.py`: Dataset audit report generator capturing structural summary and explicitly prohibiting return or alpha reporting.

### Delivered Test Suites (`tests/phase7/`):
1. `tests/phase7/test_point_in_time_integrity.py`: 23 tests verifying deterministic SHA-256 hashing, UTC normalization, open-ended intervals, point-in-time membership boundaries, event-to-interval conversion edge cases, sector temporal intervals, gated interface timestamp distinctions, hash tampering detection, and ISIN structural-format validation.
2. `tests/phase7/test_no_future_features.py`: 4 tests verifying future price isolation, future sector backfill prevention, future source timestamp rejection, and quarterly period-end vs availability date separation.
3. `tests/phase7/test_universe_survivorship.py`: 17 tests verifying survivorship filters, 252-day history, liquidity thresholding, multi-reason exclusion tracking, trading suspension handling, turnover derivation rules, granular universe build statuses, deterministic sorting/hashing, security-level vs build-level data validation failures, future data accounting and audit counters, and missing vs invalid turnover differentiation.
4. `tests/phase7/test_corporate_action_adjustments.py`: 8 tests verifying stock split ratios, bonus ratios, cash dividend total return adjustments, canonical alias mappings, double-adjustment rejection, and manual review routing for complex/restructuring actions.
5. `tests/phase7/test_data_loaders.py`: 5 tests verifying 1-based CSV row tracking, rejection reason preservation, non-zero coercion, zero investment performance reporting in audit reports, audit future-record tracking and turnover status separation, and zero forbidden imports.
6. `tests/phase7/test_phase6_boundary.py`: 6 tests verifying Phase 6 vault defense, static universe provider prohibition, and governance documentation integrity.
7. `tests/phase7/test_config_schema.py`: 7 tests verifying configuration schema, basis points enforcement, negative cost prevention, and execution delay.
8. `test_phase6_safeguards.py`: 4 tests verifying Phase 6 development cutoff and data access boundaries.

### Requirements-to-Tests Traceability Matrix

| Requirement Area | Detailed Specification | Test Module | Test Method(s) | Status |
|---|---|---|---|---|
| **Data Contracts & Hashing** | Frozen dataclasses, Decimal fields, ISO UTC timestamps, deterministic SHA-256 row hash | `tests/phase7/test_point_in_time_integrity.py` | `test_deterministic_row_hash_identical_records`, `test_equivalent_utc_instants_normalize_consistently`, `test_field_order_difference_does_not_change_hash`, `test_material_field_change_alters_hash`, `test_row_hash_field_itself_excluded`, `test_supplied_hash_mismatch_detected`, `test_timezone_naive_timestamp_rejected` | **VERIFIED** |
| **ISIN Structural Validation** | Strict 12-char alphanumeric regex (`^[A-Z]{2}[A-Z0-9]{9}[0-9]$`), check-digit calculation disclaimed | `tests/phase7/test_point_in_time_integrity.py` | `test_missing_or_invalid_isin_raises_error`, `test_isin_structural_format_validation` | **VERIFIED** |
| **Membership Event Conversion** | Interval synthesis from ADD/REMOVE events, fail-closed on duplicate add, remove-without-add, conflicting timestamps | `tests/phase7/test_point_in_time_integrity.py` | `test_membership_conversion_normal_add_then_remove`, `test_membership_conversion_open_ended_addition`, `test_membership_conversion_re_addition_after_removal`, `test_membership_conversion_duplicate_addition_fails_closed`, `test_membership_conversion_removal_without_prior_addition_fails_closed`, `test_membership_conversion_same_time_conflicting_events`, `test_membership_conversion_future_events_ignored_at_prediction_time` | **VERIFIED** |
| **Point-in-Time Intervals** | Half-open intervals $[t_{\text{from}}, t_{\text{to}})$, open-ended intervals, point-in-time cutoff | `tests/phase7/test_point_in_time_integrity.py` | `test_stock_added_in_2022_not_eligible_in_2021`, `test_stock_eligible_on_or_after_addition`, `test_stock_removed_in_2023_not_eligible_after_removal`, `test_open_ended_interval_works`, `test_invalid_interval_bounds_fail`, `test_sector_classification_pit_checks` | **VERIFIED** |
| **Gated Interface Timestamps** | Segregation of announcement/filing timestamps from disclosure effective dates | `tests/phase7/test_point_in_time_integrity.py`, `tests/phase7/test_no_future_features.py` | `test_gated_interface_contracts_timestamp_distinction`, `test_period_end_date_not_treated_as_availability` | **VERIFIED** |
| **Temporal Cutoff Enforcement** | Exclusion of future prices, sectors, and future source timestamps | `tests/phase7/test_no_future_features.py` | `test_future_price_does_not_enter_history`, `test_future_sector_cannot_backfill_earlier_date`, `test_future_source_timestamp_disqualifies_record` | **VERIFIED** |
| **Corporate Actions Adjustment** | Split/bonus multipliers, cash dividend total-return factor, reference price validation | `tests/phase7/test_corporate_action_adjustments.py` | `test_stock_split_1_to_2_produces_factor_2`, `test_bonus_ratios`, `test_cash_dividend_total_return_factor` | **VERIFIED** |
| **Corporate Action Aliases & Routing** | Canonical aliases (`RIGHTS_ISSUE`, `AMALGAMATION`, etc.), routing restructuring and delisting to `MANUAL_REVIEW` | `tests/phase7/test_corporate_action_adjustments.py` | `test_corporate_action_canonical_aliases_mapping`, `test_ambiguous_or_unknown_action_type_returns_manual_review`, `test_symbol_change_and_delisting_return_manual_review`, `test_unsupported_complex_actions_return_manual_review` | **VERIFIED** |
| **Double-Adjustment Prevention** | Reject adjusting already adjusted series (`TOTAL_RETURN_ADJUSTED`), reject unknown adjustment state | `tests/phase7/test_corporate_action_adjustments.py` | `test_prevent_double_adjustment_and_unknown_state` | **VERIFIED** |
| **Fail-Closed Loaders** | 1-based CSV/JSONL row tracking, error message capture, no silent zero coercion | `tests/phase7/test_data_loaders.py` | `test_csv_loader_returns_accepted_and_rejected_with_row_numbers`, `test_invalid_values_not_silently_coerced_to_zero` | **VERIFIED** |
| **Audit Utility Integrity & Future Tracking** | Structural report generation, zero investment performance reporting, future records counter, turnover status separation | `tests/phase7/test_data_loaders.py` | `test_audit_report_contains_zero_investment_performance_metrics`, `test_audit_report_tracks_future_records_and_traded_value_statuses` | **VERIFIED** |
| **Static Boundary & Vault Defense** | Zero Phase 6 script imports, zero Phase 6 vault references, static universe provider prohibition | `tests/phase7/test_data_loaders.py`, `tests/phase7/test_phase6_boundary.py` | `test_active_phase7_modules_have_no_forbidden_imports`, `test_no_import_of_phase6_training_scripts_in_phase7`, `test_no_phase6_vault_archives_in_phase7_active_config`, `test_no_phase6_vault_paths_in_phase7_code`, `test_static_current_universe_cannot_be_provider` | **VERIFIED** |
| **Universe Liquidity & History** | Minimum 252 valid observations, 60d MDTV $\ge$ INR 10 crore, minimum price $\ge$ INR 20.00 | `tests/phase7/test_universe_survivorship.py` | `test_duplicate_dates_do_not_increase_history_count`, `test_liquidity_threshold_evaluation` | **VERIFIED** |
| **Turnover Derivation Safeguards** | Prohibit Close-alone derivation (`CLOSE_X_VOLUME`), prohibit method on exchange reported, require method on derived | `tests/phase7/test_universe_survivorship.py` | `test_traded_value_derivation_contract_safeguards` | **VERIFIED** |
| **Turnover Status Differentiation** | Distinguish `EXCHANGE_REPORTED`, `MISSING`, `INVALID`; zero turnover with MISSING vs INVALID exclusion reasons | `tests/phase7/test_universe_survivorship.py` | `test_missing_and_invalid_turnover_handling` | **VERIFIED** |
| **Granular Exclusion Reasons** | Preserve and report distinct reasons (`NOT_IN_PIT_UNIVERSE`, `MISSING_MEMBERSHIP_HISTORY`, `MISSING_PRICE_HISTORY`, `INSUFFICIENT_HISTORY`, etc.) | `tests/phase7/test_universe_survivorship.py` | `test_missing_membership_history_causes_exclusion`, `test_suspension_causes_exclusion`, `test_multiple_exclusion_reasons_preserved`, `test_distinction_not_in_pit_universe_vs_missing_membership_history`, `test_distinction_missing_price_history_vs_insufficient_history`, `test_distinction_missing_sector_vs_conflicting_sector`, `test_duplicate_security_record_exclusion`, `test_future_data_detected_exclusion` | **VERIFIED** |
| **Security vs. Build Validation Status** | `ExclusionReason.DATA_VALIDATION_FAILURE` (security level) distinct from `UniverseBuildStatus.DATA_VALIDATION_FAILURE` (build level); neither aliased to unknown | `tests/phase7/test_universe_survivorship.py` | `test_data_validation_failure_security_vs_build_status` | **VERIFIED** |
| **Future Data Handling in Universe** | Never qualifies earlier predictions, increments audit counter, tracks reason and evidence | `tests/phase7/test_universe_survivorship.py` | `test_future_data_handling_and_audit_counter`, `test_future_data_detected_exclusion` | **VERIFIED** |
| **Universe Build Lifecycle** | Granular statuses (`SUCCESS`, `BLOCKED_MISSING_*`, `VALID_EMPTY_UNIVERSE`, `DATA_VALIDATION_FAILURE`), `is_real_data_blocked` property | `tests/phase7/test_universe_survivorship.py` | `test_missing_blk01_or_blk02_produces_explicit_blocked_status`, `test_universe_build_status_full_lifecycle_and_empty_valid` | **VERIFIED** |
| **Deterministic Sorting & Hash** | Output symbols sorted, reproducible SHA-256 universe snapshot hash | `tests/phase7/test_universe_survivorship.py` | `test_deterministic_ordering_and_hash_reproducibility` | **VERIFIED** |
| **Configuration Schema Validation** | Enforce schema types, basis points integer format, negative cost rejection, execution delay | `tests/phase7/test_config_schema.py` | `test_canonical_config_passes_validation`, `test_forbidden_universe_provider_fails`, `test_forbidden_vault_reference_fails`, `test_missing_required_section_raises_error`, `test_negative_or_zero_cost_scenarios_fail`, `test_non_integer_basis_points_fail`, `test_same_day_execution_rejected` | **VERIFIED** |

### Verification Summary:
- Phase 7 unit tests: **70 passing** (`pytest tests/phase7/ -v`).
- Phase 6 safeguard tests: **4 passing** (`pytest test_phase6_safeguards.py -v`).
- Total passing tests: **74 of 74** (100% pass rate).
- Real Data Readiness: **`CONTRACT_READY_REAL_DATA_BLOCKED`** (Gate 1 real-data evaluation blocked pending BLK-01 and BLK-02).

---

## 9. Phase 7 Research Environment Specification (`.venv-phase7`)

- **Standard Runtime:** Python 3.12.10 (MSC v.1943 64 bit AMD64 on Windows).
- **Environment Interpreter:** `.venv-phase7\Scripts\python.exe`
- **Dependency Baseline:** Installed exclusively from `requirements-phase7.txt` (SHA-256: `5484bd0b91edbc22542476aa40f5294ea759a27e93a5ce31eae3b3b3efc2c88d`).
- **Compatibility Status:** Verified via `pip check` (zero broken requirements).
- **Test Verification:** 74 of 74 automated tests passing under Python 3.12.10 (`.venv-phase7\Scripts\python.exe -m pytest tests/phase7/ test_phase6_safeguards.py -v`).
- **Runtime Stability:** Narrow pandas datetime operations (`pd.date_range`) verified stable; C-level access violation crash observed under development Python 3.14.4 is completely eliminated.
- **Mandatory Invocation Rule:** All subsequent Phase 7 Python commands, CI scripts, test runners, and tools MUST explicitly use `.venv-phase7\Scripts\python.exe`.
- **Milestone 3 Runtime Readiness:** The environment is runtime-ready for Milestone 3 implementation.
- **Remaining Blockers:** Real-data blockers BLK-01 (historical Nifty 500 membership) and BLK-02 (complete OHLCV and daily traded value) remain `CONTRACT_READY_REAL_DATA_BLOCKED`. BLK-06 is `ENVIRONMENT STABLE; LEGACY TEST FAILURES REQUIRE REVIEW`. Gate 1 real-data evaluation remains blocked until genuine historical datasets are ingested.

---

## 10. Milestone 3 Delivered Artifacts & Requirements-to-Tests Matrix

Milestone 3 delivered the comprehensive Target Engine (`phase7/targets/`), covering canonical target contracts, $t+1$ execution alignment, 20-day sector-relative return formulation, 60-day beta-adjusted residual return formulation, terminal corporate action/suspension/delisting handling, cutoff truncation, forward window overlap detection, real-data readiness gating, and zero-performance data quality auditing under the canonical status **`TARGET_ENGINE_READY_REAL_DATA_BLOCKED`**:

### 10.1 Requirements-to-Tests Matrix with Exact Pytest Node IDs

| Requirement | Mathematical & Operational Invariants | Implementation Module | Automated Test File | Exact Pytest Node IDs | Status |
|---|---|---|---|---|:---:|
| **Frozen Endpoint Semantics** | Horizon 20 selects obs 1 ($t+1$) & 20 ($t+20$), 19 intervals; Horizon 60 selects obs 1 ($t+1$) & 60 ($t+60$), 59 intervals; same-day $t$ never selected | `phase7/targets/alignment.py` | `tests/phase7/test_target_alignment.py` | `tests/phase7/test_target_alignment.py::test_frozen_endpoint_semantics_20d_and_60d`<br/>`tests/phase7/test_target_alignment.py::test_normal_t_plus_1_alignment_20d`<br/>`tests/phase7/test_target_alignment.py::test_same_day_entry_prohibited` | **VERIFIED** |
| **Observation Identity & Integrity** | Exact match on symbol and ISIN between predictions and observations; fail-closed on duplicate dates or truncated series | `phase7/targets/alignment.py` | `tests/phase7/test_target_alignment.py` | `tests/phase7/test_target_alignment.py::test_session_counting_skips_weekends_and_holidays`<br/>`tests/phase7/test_target_alignment.py::test_missing_entry_price_when_empty`<br/>`tests/phase7/test_target_alignment.py::test_duplicate_date_observation_fails_closed`<br/>`tests/phase7/test_target_alignment.py::test_insufficient_forward_observations_at_truncation`<br/>`tests/phase7/test_target_alignment.py::test_unordered_observation_inputs_sorted_deterministically`<br/>`tests/phase7/test_target_alignment.py::test_identity_mismatch_fails_closed`<br/>`tests/phase7/test_target_alignment.py::test_invalid_horizon_or_lag_raises_value_error` | **VERIFIED** |
| **Target Specification Contracts** | Immutable frozen dataclasses, positive horizon ($> 0$), execution lag $\ge 1$, deterministic SHA-256 spec hash | `phase7/targets/contracts.py` | `tests/phase7/test_target_contracts.py` | `tests/phase7/test_target_contracts.py::TestTargetContracts::test_target_specification_record_frozen_and_hashing`<br/>`tests/phase7/test_target_contracts.py::TestTargetContracts::test_prediction_event_record_validation`<br/>`tests/phase7/test_target_contracts.py::TestTargetContracts::test_forward_price_observation_record_positive_price`<br/>`tests/phase7/test_target_contracts.py::TestTargetContracts::test_beta_input_record_finite_and_validation`<br/>`tests/phase7/test_target_contracts.py::TestTargetContracts::test_target_result_record_valid_invariants` | **VERIFIED** |
| **Cutoff Truncation Logic** | Pure trading sessions (no forward-filling or calendar extrapolation); block outcomes extending beyond authorized cutoff; record blocked counts; security-specific terminal handling | `phase7/targets/truncation.py` | `tests/phase7/test_target_cutoff_truncation.py` | `tests/phase7/test_target_cutoff_truncation.py::TestTargetCutoffTruncation::test_exact_boundary_success_20_and_60`<br/>`tests/phase7/test_target_cutoff_truncation.py::TestTargetCutoffTruncation::test_one_observation_short_fails_closed`<br/>`tests/phase7/test_target_cutoff_truncation.py::TestTargetCutoffTruncation::test_outcome_beyond_cutoff_blocked`<br/>`tests/phase7/test_target_cutoff_truncation.py::TestTargetCutoffTruncation::test_weekend_and_holiday_gaps`<br/>`tests/phase7/test_target_cutoff_truncation.py::TestTargetCutoffTruncation::test_different_terminal_histories_two_securities`<br/>`tests/phase7/test_target_cutoff_truncation.py::TestTargetCutoffTruncation::test_deterministic_hash_and_immutability` | **VERIFIED** |
| **Overlap Detection Engine** | Retain all labels; security isolation; closed interval $[entry, exit]$; boundary touching ($entry_B = exit_A$) is overlap; chained connected component deterministic grouping; zero model metrics | `phase7/targets/overlap.py` | `tests/phase7/test_target_overlap.py` | `tests/phase7/test_target_overlap.py::TestTargetOverlap::test_non_overlapping_windows`<br/>`tests/phase7/test_target_overlap.py::TestTargetOverlap::test_partially_overlapping_and_boundary_touching_windows`<br/>`tests/phase7/test_target_overlap.py::TestTargetOverlap::test_identical_windows_are_overlapping`<br/>`tests/phase7/test_target_overlap.py::TestTargetOverlap::test_chained_overlaps_form_connected_component_group`<br/>`tests/phase7/test_target_overlap.py::TestTargetOverlap::test_different_securities_never_grouped_together`<br/>`tests/phase7/test_target_overlap.py::TestTargetOverlap::test_input_order_independence_and_preservation` | **VERIFIED** |
| **Real-Data Readiness Gate** | BLK-01 blocks real target generation; BLK-02 blocks real target generation; BLK-04 blocks sector-relative targets; compound blocker tracking; missing dataset version fails closed; empty real output cannot report success | `phase7/targets/readiness.py` | `tests/phase7/test_target_readiness.py` | `tests/phase7/test_target_readiness.py::TestTargetReadiness::test_blk01_blocks_real_target_generation`<br/>`tests/phase7/test_target_readiness.py::TestTargetReadiness::test_blk02_blocks_real_target_generation`<br/>`tests/phase7/test_target_readiness.py::TestTargetReadiness::test_blk04_blocks_sector_relative_target_generation`<br/>`tests/phase7/test_target_readiness.py::TestTargetReadiness::test_multiple_simultaneous_blockers_preserved`<br/>`tests/phase7/test_target_readiness.py::TestTargetReadiness::test_missing_dataset_version_fails_closed`<br/>`tests/phase7/test_target_readiness.py::TestTargetReadiness::test_empty_real_data_output_cannot_be_reported_as_success`<br/>`tests/phase7/test_target_readiness.py::TestTargetReadiness::test_synthetic_readiness_does_not_imply_real_data_readiness` | **VERIFIED** |
| **Target Hash Sensitivity & Provenance** | Immutable hash includes values, statuses, reason codes, dataset versions, `universe_hash`, and dates; target_hash excludes itself; primary and secondary spec hashes differ; deterministic ordering | `phase7/targets/contracts.py` | `tests/phase7/test_target_hashing.py` | `tests/phase7/test_target_hashing.py::TestTargetHashing::test_identical_results_create_identical_hashes`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_value_changes_alter_hashes`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_status_changes_alter_hashes`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_reason_code_changes_alter_hashes`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_dataset_version_changes_alter_hashes`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_universe_hash_changes_alter_hashes`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_entry_date_changes_alter_hashes`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_exit_date_changes_alter_hashes`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_target_hash_excludes_itself`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_primary_and_secondary_specification_hashes_differ`<br/>`tests/phase7/test_target_hashing.py::TestTargetHashing::test_canonical_ordering_deterministic` | **VERIFIED** |
| **Quality Audit Engine & Zero Alpha Invariant** | Record conservation ($input = accepted + rejected + blocked$); dual future-beta counting; separate entry/exit, suspension/delisting, corporate actions, missing benchmarks; overlap count; zero investment performance metrics | `phase7/targets/audit.py` | `tests/phase7/test_target_audit.py`<br/>`tests/phase7/test_target_contracts.py` | `tests/phase7/test_target_audit.py::TestTargetAudit::test_accepted_rejected_blocked_counts_and_conservation`<br/>`tests/phase7/test_target_audit.py::TestTargetAudit::test_future_beta_dual_counting`<br/>`tests/phase7/test_target_audit.py::TestTargetAudit::test_missing_entry_and_exit_are_separate`<br/>`tests/phase7/test_target_audit.py::TestTargetAudit::test_suspension_and_delisting_are_separate`<br/>`tests/phase7/test_target_audit.py::TestTargetAudit::test_corporate_action_review_and_missing_benchmark_counted`<br/>`tests/phase7/test_target_audit.py::TestTargetAudit::test_overlap_counting`<br/>`tests/phase7/test_target_audit.py::TestTargetAudit::test_audit_hash_deterministic_and_sensitive_to_count_changes`<br/>`tests/phase7/test_target_audit.py::TestTargetAudit::test_strict_zero_investment_performance_metrics`<br/>`tests/phase7/test_target_contracts.py::TestTargetContracts::test_target_audit_record_zero_performance_metrics`<br/>`tests/phase7/test_target_contracts.py::TestTargetContracts::test_audit_target_results_counts_and_future_beta` | **VERIFIED** |
| **Target Module Isolation Boundary** | Zero imports of `features`, `scripts.phase6`, `service`, `models`, `portfolio`, `backtest`; no wildcard export leakage; no input mutation; no writes to `data/`; zero vault references; feature cutoff distinct from outcomes | `phase7/targets/` | `tests/phase7/test_target_isolation.py` | `tests/phase7/test_target_isolation.py::TestTargetIsolation::test_target_modules_have_no_forbidden_imports`<br/>`tests/phase7/test_target_isolation.py::TestTargetIsolation::test_target_modules_have_no_phase6_vault_references`<br/>`tests/phase7/test_target_isolation.py::TestTargetIsolation::test_target_classes_do_not_expose_feature_generation_methods`<br/>`tests/phase7/test_target_isolation.py::TestTargetIsolation::test_no_wildcard_export_leaks_and_clean_target_namespace`<br/>`tests/phase7/test_target_isolation.py::TestTargetIsolation::test_target_functions_do_not_mutate_immutable_inputs`<br/>`tests/phase7/test_target_isolation.py::TestTargetIsolation::test_target_code_does_not_write_to_data_directory`<br/>`tests/phase7/test_target_isolation.py::TestTargetIsolation::test_feature_cutoff_and_outcome_timestamps_remain_distinct` | **VERIFIED** |
| **20-Day Sector-Relative Target Engine** | $R_i(t+1 \to t+20) - R_{S(i)}(t+1 \to t+20)$; PIT sector classification resolution; fail-closed on missing/conflicting sector; future classification rejection | `phase7/targets/sector_relative.py` | `tests/phase7/test_sector_relative_targets.py` | `tests/phase7/test_sector_relative_targets.py::test_20d_sector_relative_target_calculation_success`<br/>`tests/phase7/test_sector_relative_targets.py::test_missing_pit_sector_fails_closed_as_blocked`<br/>`tests/phase7/test_sector_relative_targets.py::test_conflicting_pit_sector_fails_closed`<br/>`tests/phase7/test_sector_relative_targets.py::test_future_sector_record_leak_prevention`<br/>`tests/phase7/test_sector_relative_targets.py::test_missing_sector_benchmark_observations`<br/>`tests/phase7/test_sector_relative_targets.py::test_incompatible_adjustment_state_rejected`<br/>`tests/phase7/test_sector_relative_targets.py::test_sector_benchmark_with_direct_return_value` | **VERIFIED** |
| **60-Day Beta-Adjusted Residual Engine** | $R_i(t+1 \to t+60) - \hat{\beta}_{i,t} \cdot R_{\text{market}}(t+1 \to t+60)$; PIT beta verification ($\le t$); rejection of future beta, non-finite beta, and benchmark mismatches | `phase7/targets/residual.py` | `tests/phase7/test_residual_targets.py` | `tests/phase7/test_residual_targets.py::test_60d_residual_target_calculation_success`<br/>`tests/phase7/test_residual_targets.py::test_future_beta_estimate_rejected`<br/>`tests/phase7/test_residual_targets.py::test_missing_beta_fails_closed`<br/>`tests/phase7/test_residual_targets.py::test_non_finite_beta_rejected`<br/>`tests/phase7/test_residual_targets.py::test_beta_identity_mismatch_rejected`<br/>`tests/phase7/test_residual_targets.py::test_beta_benchmark_mismatch_rejected`<br/>`tests/phase7/test_residual_targets.py::test_missing_market_benchmark_observation`<br/>`tests/phase7/test_residual_targets.py::test_market_benchmark_adjustment_state_violation` | **VERIFIED** |
| **Terminal Observation Policies** | Suspension $\to$ `SUSPENDED_DURING_HORIZON`; delisting $\to$ `DELISTED_DURING_HORIZON`; restructuring $\to$ `CORPORATE_ACTION_REVIEW_REQUIRED`; target value strictly `None` on invalidation | `phase7/targets/sector_relative.py`<br/>`phase7/targets/residual.py` | `tests/phase7/test_target_terminal_handling.py` | `tests/phase7/test_target_terminal_handling.py::test_suspension_during_forward_horizon_sector_relative`<br/>`tests/phase7/test_target_terminal_handling.py::test_delisting_during_forward_horizon_residual`<br/>`tests/phase7/test_target_terminal_handling.py::test_suspension_outside_horizon_does_not_invalidate`<br/>`tests/phase7/test_target_terminal_handling.py::test_complex_corporate_action_requiring_review`<br/>`tests/phase7/test_target_terminal_handling.py::test_incompatible_adjustment_state_fails_closed` | **VERIFIED** |

### 10.2 Architectural & Operational Specifications

1. **Exact Endpoint Semantics:**
   - Under frozen Phase 7 research rules, $t+1$ represents the first executable trading session post-prediction instant $t$ (execution lag $\ge 1$ day; same-day $t$ execution prohibited).
   - $t+20$ is the 20th trading session post-$t$, defining a 20-session observation window containing exactly 19 close-to-close returns.
   - $t+60$ is the 60th trading session post-$t$, defining a 60-session observation window containing exactly 59 close-to-close returns.
   - `horizon_trading_days` specifies the numbered forward endpoint.
2. **Cutoff-Truncation Logic:**
   - Pure trading session counting without forward-filling, calendar day extrapolation, or session invention.
   - Predictions whose required forward observation windows cross the authorized research cutoff datetime are assigned status `OUTCOME_EXCEEDS_AUTHORIZED_CUTOFF` and preserved in audit blocked totals.
   - Securities with truncated terminal histories return `INSUFFICIENT_FORWARD_OBSERVATIONS`.
3. **Overlap Convention:**
   - Closed interval holding duration: $[entry\_date, exit\_date]$.
   - Two windows $A$ and $B$ for the same security overlap if $\max(entry_A, entry_B) \le \min(exit_A, exit_B)$. Boundary-touching windows where $entry_B = exit_A$ share that session and are classified as overlapping.
   - Chained overlaps form connected components assigned deterministic, order-independent group IDs (`grp_<hash>`).
4. **Readiness Status Standard:**
   - Canonical status: `TARGET_ENGINE_READY_REAL_DATA_BLOCKED`.
   - Distinguishes synthetic readiness (`is_synthetic_ready = True`) from real-data readiness (`is_real_data_blocked = True`).
   - Multiple simultaneous blockers preserved (`BLOCKED_BLK_01_MEMBERSHIP`, `BLOCKED_BLK_02_OHLCV_LIQUIDITY`, `BLOCKED_BLK_04_SECTOR_HISTORY`).
   - Missing dataset versions fail closed (`DATA_VALIDATION_FAILURE`).
   - Generating 0 target records in real-data mode fails closed and cannot report success.
5. **Quality Audit Invariants:**
   - Record conservation: $input\_record\_count = accepted + rejected + blocked$.
   - Tracks `corporate_action_review_count`, `missing_benchmark_count`, and `overlap_count`.
   - Strict prohibition against investment performance / alpha metrics (Sharpe, IC, Drawdown, etc.).
6. **Target Hash Provenance:**
   - Every `TargetResultRecord` deterministically computes a 64-character SHA-256 hash across all fields, including `universe_hash`, excluding `target_hash` itself. Canonical dictionary key ordering guarantees platform-independent reproducibility.
7. **Handoff to Milestone 4 (Walk-Forward Validation):**
   - Milestone 4 expanding walk-forward validation framework consumes target window boundaries and connected overlap groups.
   - Preregistered purge gap: 20 trading days for primary 20d target; 60 trading days for secondary 60d target.
   - Preregistered embargo: 5 trading days post-validation for primary target; 10 trading days for secondary target.

### 10.3 Milestone 3 Verification Summary:
- Milestone 1 & 2 baseline tests: **74 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -v`).
- Milestone 3 target engine tests: **82 passing** across 11 test modules.
- Total passing tests: **156 of 156** (100% pass rate).
- Conformance Verdict: **PASSED (100% CONFORMANT)**.
- Research Status: **`TARGET_ENGINE_READY_REAL_DATA_BLOCKED`** (Gate 1 real-data evaluation blocked pending BLK-01, BLK-02, and BLK-04).

---

## 11. Milestone 4 Delivered Artifacts & Requirements-to-Tests Matrix

### 11.1 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module | Exact Pytest Node ID(s) | Status |
|---|---|---|---|---|---|
| **Preregistered Minimum Thresholds** | Enforces purge $\ge 20$d (20d target) / $\ge 60$d (60d target); embargo $\ge 5$d (20d target) / $\ge 10$d (60d target); fail-closed on violations | `phase7/validation/purge_embargo.py`<br/>`phase7/validation/contracts.py` | `tests/phase7/test_purge_embargo.py` | `tests/phase7/test_purge_embargo.py::TestPurgeEmbargo::test_preregistered_minimum_thresholds_validation`<br/>`tests/phase7/test_purge_embargo.py::TestPurgeEmbargo::test_walk_forward_config_threshold_enforcement` | **VERIFIED** |
| **Purge & Embargo Interval Computation** | Stepping in trading sessions (skipping weekends/holidays); interval slicing; deterministic interval hash | `phase7/validation/purge_embargo.py` | `tests/phase7/test_purge_embargo.py` | `tests/phase7/test_purge_embargo.py::TestPurgeEmbargo::test_purge_interval_calculation_skips_weekends`<br/>`tests/phase7/test_purge_embargo.py::TestPurgeEmbargo::test_embargo_interval_calculation`<br/>`tests/phase7/test_purge_embargo.py::TestPurgeEmbargo::test_build_purge_embargo_interval_immutability_and_hash` | **VERIFIED** |
| **Zero Label Leakage Verification** | Mathematical assertion that for all $t_{\text{train}}$, forward return outcome $t_{\text{train}} + H$ never reaches or overlaps any $t_{\text{test}}$ | `phase7/validation/purge_embargo.py` | `tests/phase7/test_purge_embargo.py` | `tests/phase7/test_purge_embargo.py::TestPurgeEmbargo::test_mathematical_zero_label_leakage_verification_20d`<br/>`tests/phase7/test_purge_embargo.py::TestPurgeEmbargo::test_mathematical_zero_label_leakage_verification_60d` | **VERIFIED** |
| **Expanding Walk-Forward Folds ($\ge 10$)** | Generates $\ge 10$ sequential expanding windows; constant initial train start; strictly expanding training sets | `phase7/validation/walk_forward.py` | `tests/phase7/test_walk_forward.py` | `tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_generate_10_expanding_folds_primary_target`<br/>`tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_expanding_window_strictly_monotonic_training`<br/>`tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_test_windows_are_sequential_and_non_overlapping` | **VERIFIED** |
| **Per-Fold Purge and Embargo Enforcement** | Verified purge gap $\ge 20$d (or $\ge 60$d) and embargo $\ge 5$d (or $\ge 10$d) enforced on every generated fold; fail-closed on insufficient sessions | `phase7/validation/walk_forward.py` | `tests/phase7/test_walk_forward.py` | `tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_purge_gap_strictly_enforced_on_every_fold`<br/>`tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_secondary_target_60d_enforces_60d_purge_and_10d_embargo`<br/>`tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_insufficient_calendar_sessions_fails_closed` | **VERIFIED** |
| **DataFrame Splitter & Fold Hashes** | Slices tabular DataFrames into sequential out-of-sample train/test sets; deterministic SHA-256 fold hashing | `phase7/validation/walk_forward.py` | `tests/phase7/test_walk_forward.py` | `tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_deterministic_fold_hashes`<br/>`tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_split_dataframe_generator` | **VERIFIED** |
| **Validation Governance Audit** | Produces immutable `ValidationAuditRecord` asserting expanding property, zero leakage, total folds $\ge 10$, and deterministic audit hash | `phase7/validation/walk_forward.py` | `tests/phase7/test_walk_forward.py` | `tests/phase7/test_walk_forward.py::TestExpandingWalkForward::test_audit_walk_forward_record` | **VERIFIED** |
| **Fold-Local Winsorization** | Fits clipping limits strictly on train fold; test outliers clipped to frozen train percentiles; test distribution does not affect bounds | `phase7/validation/preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py::TestFoldLocalPreprocessing::test_winsorizer_fits_strictly_on_train_slice` | **VERIFIED** |
| **Fold-Local Scaling & Imputation** | Fits mean/std, median/IQR, and imputation statistics strictly on train fold; transforms test data using frozen parameters | `phase7/validation/preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py::TestFoldLocalPreprocessing::test_standard_scaler_fits_strictly_on_train_slice`<br/>`tests/phase7/test_fold_local_preprocessing.py::TestFoldLocalPreprocessing::test_robust_scaler_fits_strictly_on_train_slice`<br/>`tests/phase7/test_fold_local_preprocessing.py::TestFoldLocalPreprocessing::test_imputer_fits_strictly_on_train_slice`<br/>`tests/phase7/test_fold_local_preprocessing.py::TestFoldLocalPreprocessing::test_unfitted_transformer_raises_error` | **VERIFIED** |
| **Anti-Leakage Mathematical Proof** | Proof that global preprocessing leaks test data into train, while fold-local preprocessing strictly isolates train representation | `phase7/validation/preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py::TestFoldLocalPreprocessing::test_anti_leakage_proof_global_vs_fold_local` | **VERIFIED** |
| **Cross-Sectional Ranking** | Percentile ranks calculated strictly per session date without multi-session pooling; centered $[-0.5, 0.5]$ or $[0.0, 1.0]$ | `phase7/validation/preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py::TestFoldLocalPreprocessing::test_cross_sectional_ranker_per_date_partitioning` | **VERIFIED** |
| **Preprocessing Pipeline Provenance** | Sequential chaining of fold-local steps; builds immutable `PreprocessingParameterRecord` with deterministic parameter hash | `phase7/validation/preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py` | `tests/phase7/test_fold_local_preprocessing.py::TestFoldLocalPreprocessing::test_pipeline_provenance_and_parameter_record` | **VERIFIED** |
| **Validation Module Isolation Boundary** | Zero imports of `features`, `models`, `portfolio`, `service`, `scripts.phase6`; zero Phase 6 vault references; no writes to `data/`; clean namespace | `phase7/validation/` | `tests/phase7/test_validation_isolation.py` | `tests/phase7/test_validation_isolation.py::TestValidationIsolation::test_validation_modules_have_no_forbidden_imports`<br/>`tests/phase7/test_validation_isolation.py::TestValidationIsolation::test_validation_modules_have_no_phase6_vault_references`<br/>`tests/phase7/test_validation_isolation.py::TestValidationIsolation::test_no_wildcard_export_leaks_and_clean_validation_namespace`<br/>`tests/phase7/test_validation_isolation.py::TestValidationIsolation::test_validation_code_does_not_write_to_data_directory` | **VERIFIED** |

### 11.2 Milestone 4 Verification Summary:
- Prior test suite passing (Milestones 1-3 + Safeguards): **156 passing**.
- New Milestone 4 walk-forward and validation tests: **28 passing** across 4 new test modules.
- Complete pytest suite: **184 of 184 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -v`).
- Conformance Verdict: **PASSED (100% CONFORMANT)**.
- Research Status: **`VALIDATION_FRAMEWORK_READY_REAL_DATA_BLOCKED`**.
  - Historical Milestone 2 status preserved: `CONTRACT_READY_REAL_DATA_BLOCKED`.
  - Historical Milestone 3 status preserved: `TARGET_ENGINE_READY_REAL_DATA_BLOCKED`.

### 11.3 Validation Boundary Invariants Verification:
1. **Primary Purge Threshold:** Enforced at $\ge 20$ trading observations.
2. **Primary Embargo Threshold:** Enforced at $\ge 5$ trading observations.
3. **Secondary Purge Threshold:** Enforced at $\ge 60$ trading observations.
4. **Secondary Embargo Threshold:** Enforced at $\ge 10$ trading observations.
5. **Ordered Trading Sessions:** Purge and embargo intervals advance strictly using ordered trading sessions (market calendar), skipping weekends and exchange holidays. Calendar days are strictly prohibited.
6. **Zero Label Leakage:** Mathematical verification ensures training-label outcome windows $[t_{\text{train}}+1, t_{\text{train}}+H]$ cannot reach or overlap validation sessions.
7. **Fold-Local Preprocessing:** Scaling (StandardScaler, RobustScaler), winsorization (1st/99th percentiles), and imputation statistics are fitted strictly on training fold rows. Validation observations have zero influence on fitted parameters.
8. **Deterministic Fold Hashing:** All fold hashes include fold boundaries, configuration version, target specification, and dataset-version metadata.
9. **Cross-Sectional Ranking:** Performed separately by session date without multi-session pooling.
10. **Real Data Blocker Guardrail:** No real fold calendar or partition is generated while BLK-01, BLK-02, and BLK-04 remain open. Real-data walk-forward validation remains blocked.

---

## 12. Milestone 4.5 Delivered Documentation & Traceability Matrix

### 12.1 Milestone 4.5 Delivered Documentation Artifacts

| Document / Artifact | Scope & Core Purpose | Target Blockers | Key Standards & Constraints | Status |
|---|---|---|---|---|
| [`docs/PHASE7_DATA_ACQUISITION_SPECIFICATION.md`](file:///c:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_DATA_ACQUISITION_SPECIFICATION.md) | Comprehensive schemas, natural keys, and event coverage for historical research dataset across 2014-01-01 to 2025-09-16 | `BLK-01`<br/>`BLK-02`<br/>`BLK-04` | Covers PIT Nifty 500 membership (Table A), daily OHLCV and turnover (Table B), corporate actions (Table C), PIT sectors (Table D), and identifier master (Table E). Backward constituent projection strictly prohibited. Explicit `DERIVED_FROM_PRICE_VOLUME` provenance required if turnover is derived. | **DELIVERED** |
| [`docs/PHASE7_VENDOR_EVALUATION_MATRIX.md`](file:///c:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_VENDOR_EVALUATION_MATRIX.md) | 30-dimension evaluation across 8 candidate data sources | `BLK-01`<br/>`BLK-02`<br/>`BLK-04` | Evaluates NSE Indices, NSE Data & Analytics, Bloomberg, FactSet, LSEG/Refinitiv, S&P Capital IQ, CMIE Prowess, Approved Internal Warehouse. Uses strictly `VERIFIED`, `UNVERIFIED`, `NOT AVAILABLE`, `REQUIRES VENDOR CONFIRMATION`. No invented ratings. | **DELIVERED** |
| [`docs/PHASE7_GATE1_ACCEPTANCE_PROTOCOL.md`](file:///c:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_GATE1_ACCEPTANCE_PROTOCOL.md) | Quantitative acceptance gates, verification manifests, automated test suites, and outcome definitions | Gate 1 Readiness | Enforces membership coverage $\ge 99.5\%$, session coverage $\ge 99.5\%$, ISIN coverage $100\%$, 0 duplicate keys, 0 contradictory intervals, 0 future timestamps, 0 corporate-action conflicts, missing sector $< 0.5\%$. Formalizes 5 outcomes: `GATE1_PASS`, `GATE1_CONDITIONAL_PASS`, `GATE1_REMEDIATE`, `GATE1_FAIL`, `DATASET_REJECTED`. | **DELIVERED** |
| [`docs/PHASE7_DATA_SOURCE_DUE_DILIGENCE_CHECKLIST.md`](file:///c:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_DATA_SOURCE_DUE_DILIGENCE_CHECKLIST.md) | Engineering inspection checklist for candidate data feeds | Data Pipeline Quality | 13 technical dimensions: sample depth, data dictionary, natural keys, deterministic file naming, compression (Parquet/zstd/gzip), encoding (strict UTF-8 without BOM), ISO 8601 dates/timestamps, null representations, numeric precision, and append-only restatement policies. | **DELIVERED** |
| [`docs/PHASE7_DATA_LICENSING_CHECKLIST.md`](file:///c:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_DATA_LICENSING_CHECKLIST.md) | Legal verification checklist for research and commercial terms | Legal & Compliance | Written verification of internal quant research, ML/AI model training, derived analytics IP ownership, application display, retention rights, audit terms, cloud hosting, and regulatory reporting. Disclaimers rejected as substitutes for licensing. | **DELIVERED** |

### 12.2 Milestone 4.5 Governance & Blocker Invariants
1. **Milestone 5 Strict Non-Commencement:** Milestone 5 remains strictly BLOCKED until real point-in-time data is procured, ingested, and passes Gate 1 acceptance.
2. **Blockers BLK-01, BLK-02, BLK-04:** Remain formally **OPEN** and fail-closed.
3. **Zero Real Target / Fold Generation:** Real historical targets, folds, and feature matrices are prohibited until Gate 1 clearance is attained.
4. **Environment & Safeguard Stability:** Verified runtime Python 3.12.10 (`.venv-phase7`); 184/184 automated tests passing; Phase 6 vaults remain 100% quarantined and untouched.
---

## 13. Milestone 4.7 Existing Connector Audit & Pilot Deliverables

### 13.1 Milestone 4.7 Documentation & Verification Artifacts

| Document / Artifact | Scope & Core Purpose | Target Blockers | Key Standards & Constraints | Status |
|---|---|---|---|---|
| [docs/PHASE7_NSE500_PULL_REPORT.md](file:///C:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_NSE500_PULL_REPORT.md) | Milestone 4.7 execution report and pilot audit | BLK-01<br/>BLK-02<br/>BLK-04 | Pre-flight verification (16 items), Phase A discovery, Phase B safety audit (17 rules), 5-security pilot evaluation, halt of full acquisition. | **DELIVERED** |
| [docs/PHASE7_NSE500_STRUCTURAL_AUDIT.md](file:///C:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_NSE500_STRUCTURAL_AUDIT.md) | Technical structural audit of candidate connectors | Data Pipeline Safety | Field-by-field mapping against DailyPriceRecord, CorporateActionRecord, PITMembershipRecord; safety rule violations; runtime import failures in .venv-phase7. | **DELIVERED** |
| [docs/PHASE7_NSE500_COVERAGE_REPORT.md](file:///C:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_NSE500_COVERAGE_REPORT.md) | Universe and temporal coverage analysis | Survivorship Discipline | 138 surviving tickers vs 500 constituents; 365-day limit vs 10-year window; 0% pilot session coverage; classified as CURRENT_PANEL_HISTORICAL_PRICES_SURVIVORSHIP_BIASED. | **DELIVERED** |
| [docs/PHASE7_NSE500_GAP_ANALYSIS.md](file:///C:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_NSE500_GAP_ANALYSIS.md) | Gap breakdown and technical remediation plan | Governance & Planning | Analysis of 5 architectural gaps; evaluation of Path A (Commercial Vendor) vs Path B (Formal Ingestion Adapter Milestone). | **DELIVERED** |
| [docs/PHASE7_NSE500_MANIFEST_REFERENCE.md](file:///C:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/docs/PHASE7_NSE500_MANIFEST_REFERENCE.md) | External staging directory reference and manifest schemas | Data Provenance | Structure of C:\Users\r_chh\gaurvideep_phase7_staging\nse500\; schemas for ingestion manifests, SHA-256 manifests, rejected record ledgers. | **DELIVERED** |
| [	ests/phase7/test_nse500_structural_audit.py](file:///C:/Users/r_chh/OneDrive%20-%20optgbrc/Apps/GaurviDEEP/tests/phase7/test_nse500_structural_audit.py) | Automated safety and structural audit test suite | Safety Enforcement | 5 tests asserting static universe rejection, retry ceilings, throttling delay thresholds, traded value classification, and survivorship labeling. | **DELIVERED** |

### 13.2 Milestone 4.7 Verification Summary
- Prior test suite passing (Milestones 1-4.5 + Safeguards): **184 passing**.
- New Milestone 4.7 structural audit tests: **5 passing** in `tests/phase7/test_nse500_structural_audit.py`.
- Complete pytest suite: **189 of 189 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -v`).
- Pilot Outcome: **PILOT_FAILED**.
- Research Status: **NSE_CONNECTOR_PILOT_FAILED**.
- Blocker Status: BLK-01, BLK-02, and BLK-04 remain strictly **OPEN** (STILL_BLOCKED).
- Milestone 5 Status: Strictly **BLOCKED**.

---

## 14. Milestone 4.9B NSE Pilot Client Factory Interface Alignment Deliverables

### 14.1 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module | Status |
|---|---|---|---|---|
| **Canonical Factory Interface** | Enforces `create_real_nse_client(download_folder: Path, server: bool = True, timeout: int = 15)`; validates path outside repo; rejects legacy `data_dir` and `server_mode` | `phase7/sources/client_factory.py` | `tests/phase7/test_source_client_factory_contract.py` | **VERIFIED** |
| **Factory Protocol Definition** | `@runtime_checkable class NSEClientFactoryProtocol(Protocol)` defining canonical client factory interface | `phase7/sources/client_protocol.py`<br/>`phase7/sources/__init__.py` | `tests/phase7/test_source_client_factory_contract.py` | **VERIFIED** |
| **Pilot Invocation Alignment** | Calls `client_factory(download_folder=staging/"raw", server=True, timeout=15)` without obsolete args | `phase7/sources/pilot.py` | `tests/phase7/test_source_client_factory_contract.py`<br/>`tests/phase7/test_source_authorization.py` | **VERIFIED** |
| **Sanitized Error Handling** | Converts client-construction `TypeError` into `CLIENT_FACTORY_PARAMETER_MISMATCH_HALT` | `phase7/sources/pilot.py` | `tests/phase7/test_source_client_factory_contract.py` | **VERIFIED** |
| **Regression Verification** | Reproduces legacy parameter mismatch error and proves canonical alignment resolution | `phase7/sources/client_factory.py` | `tests/phase7/test_source_client_factory_contract.py` | **VERIFIED** |

### 14.2 Milestone 4.9B Verification Summary
- Prior approved test baseline: **263 passing**.
- New client factory contract & regression tests: **13 passing** in `tests/phase7/test_source_client_factory_contract.py`.
- Complete pytest suite: **276 of 276 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- Factory Interface Status: **ALIGNED**.
- Research Status: **`NSE_FIVE_STOCK_PILOT_HALTED_ON_SAFETY_CONTROL`** (Attempt 2 halted on upstream `httpx[http2]` missing `h2` defect; factory interface verified aligned).
- Blocker Status: BLK-01, BLK-02, and BLK-04 remain strictly **OPEN** (STILL_BLOCKED).
- Milestone 5 Status: Strictly **BLOCKED**.

---

## 15. Milestone 4.9C HTTP/2 Runtime Dependencies Deliverables & Attempt 3 Outcome

### 15.1 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module | Status |
|---|---|---|---|---|
| **Governed Requirements Update** | `nse[server]==4.0.1` pin; resolves `h2==4.4.1`, `hpack==4.2.0`, `hyperframe==6.1.0` | `requirements-phase7.txt` | `tests/phase7/test_source_runtime_dependencies.py` | **VERIFIED** |
| **HTTP/2 Transport Verification** | HTTPX client and NSE client construct over HTTP/2 without error under mocking | `phase7/sources/client_factory.py` | `tests/phase7/test_source_runtime_dependencies.py` | **VERIFIED** |
| **Regression Verification** | Reproduces missing-`h2` error under simulation and confirms resolution | `phase7/sources/client_factory.py` | `tests/phase7/test_source_runtime_dependencies.py` | **VERIFIED** |

### 15.2 Milestone 4.9 Attempt 3 Execution Summary
- Prior approved test baseline: **276 passing**.
- New runtime dependency tests: **9 passing** in `tests/phase7/test_source_runtime_dependencies.py`.
- Complete pytest suite: **285 of 285 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- Live Pilot Attempt 3 Outcome: **`NSE_FIVE_STOCK_PILOT_FAILED`** (Client initialized over HTTP/2; `pilot.py` exited at Step 14 without invoking symbol retrieval loop; 0/5 symbols completed).
- Blocker Status: BLK-01, BLK-02, and BLK-04 remain strictly **OPEN** (STILL_BLOCKED).
- Milestone 5 Status: Strictly **BLOCKED**.

---

## 16. Milestone 4.9D Governed Historical Retrieval Pipeline Wiring Deliverables

### 16.1 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module | Status |
|---|---|---|---|---|
| **Sequential Retrieval Loop** | Sequential historical retrieval across strictly 5 approved symbols (`RELIANCE`, `TCS`, `HDFCBANK`, `INFY`, `ICICIBANK`) with 2.0s pacing and single active request locking | `phase7/sources/pilot.py` | `tests/phase7/test_source_pilot_execution.py` | **VERIFIED** |
| **External Immutable Persistence** | Atomic write-and-rename of raw JSON to `raw/historical/` and canonical JSONL to `normalized/historical/` outside Git; overwrite strictly prohibited | `phase7/sources/persistence.py` | `tests/phase7/test_source_persistence.py` | **VERIFIED** |
| **RequestManifest Lifecycle** | PENDING written before request; finalized once upon processing; SUCCEEDED requires row count > 0, raw SHA-256, normalized SHA-256 | `phase7/sources/manifest.py` | `tests/phase7/test_source_manifest.py`<br/>`tests/phase7/test_source_persistence.py` | **VERIFIED** |
| **Row Conservation Enforcement** | Enforces `source_row_count = normalized_row_count + rejected_row_count`; halts with `AUDIT_CONSERVATION_FAILURE` on mismatch | `phase7/sources/manifest.py`<br/>`phase7/sources/pilot.py` | `tests/phase7/test_source_pilot_execution.py` | **VERIFIED** |
| **Rejection Ledgers** | Logs malformed rows with sanitized reason codes, source row index, request ID, and non-sensitive row hash; scrubs credentials | `phase7/sources/rejections.py` | `tests/phase7/test_source_rejections.py` | **VERIFIED** |
| **Deterministic Client Cleanup** | Guaranteed client session termination in `finally` block; closure failure produces exit code 9 (`CLIENT_CLOSE_ERROR`) | `phase7/sources/pilot.py` | `tests/phase7/test_source_exit_codes.py`<br/>`tests/phase7/test_source_pilot_execution.py` | **VERIFIED** |
| **Complete Exit Code Contract** | Strict mapping: 0 (success), 2 (args), 3 (auth), 4 (factory), 5 (network), 6 (schema), 7 (persistence), 8 (incomplete), 9 (close), 10 (internal) | `phase7/sources/pilot.py`<br/>`phase7/sources/contracts.py` | `tests/phase7/test_source_exit_codes.py` | **VERIFIED** |
| **False-Success Regression Test** | `test_client_initialization_without_symbol_loop_cannot_succeed` asserts initialization alone never exits 0 | `phase7/sources/pilot.py` | `tests/phase7/test_source_exit_codes.py` | **VERIFIED** |

### 16.2 Milestone 4.9D Verification Summary
- Prior approved test baseline: **285 passing**.
- New Milestone 4.9D tests: **33 passing** across `test_source_persistence.py`, `test_source_exit_codes.py`, `test_source_pilot_execution.py`.
- Complete pytest suite: **318 of 318 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- `pip check`: Clean (no broken requirements).
- `git diff --check`: Clean (zero whitespace errors).
- Retrieval Pipeline Status: **WIRED & GOVERNED**.
- Checkpoint Status: **`NSE_PILOT_RETRIEVAL_PIPELINE_WIRED_LIVE_EXECUTION_NOT_AUTHORIZED`**.
- Blocker Status: BLK-01, BLK-02, and BLK-04 remain strictly **OPEN** (STILL_BLOCKED).
- Milestone 5 Status: Strictly **BLOCKED**.

---

## 17. Milestone 4.9 Attempt 4 Five-Stock NSE Live Pilot Execution Deliverables & Outcome

### 17.1 Runtime Execution Summary

| Capability / Requirement | Technical Description | Source Module | Staging Artifact | Status |
|---|---|---|---|---|
| **Single-Use Authorization Lifecycle** | Marker `860461fd...` created outside Git; atomically renamed to consumed state | `phase7/sources/authorization.py` | `authorization/pilot_authorization.consumed.20261010T081013Z.json` | **VERIFIED** |
| **HTTP/2 Client Bootstrap** | Governed factory instantiated `nse.NSE`; session cookies persisted externally | `phase7/sources/client_factory.py` | `raw/nse_cookies_httpx.json` | **VERIFIED** |
| **Historical Upstream Retrieval** | `fetch_equity_historical_data` called for `RELIANCE` (2024-01-01 to 2024-01-31) | `phase7/sources/pilot.py` | External network call | **VERIFIED (22 ROWS)** |
| **External Raw Persistence** | Raw payload serialized cleanly without credentials; SHA-256 computed | `phase7/sources/persistence.py` | `raw/historical/RELIANCE_2024-01-01_2024-01-31_1d_...json` | **VERIFIED** |
| **Audit Conservation & Safety Halt** | Normalization schema mismatch on `mtimestamp` halted pilot on `PARTIAL` status; remaining symbols safely skipped | `phase7/sources/pilot.py`<br/>`phase7/sources/manifest.py` | `manifests/manifest_RELIANCE_...json` | **VERIFIED** |
| **Deterministic Client Cleanup** | `client.exit()` executed cleanly in `finally` block | `phase7/sources/pilot.py` | Audit counter `client_close_count=1` | **VERIFIED** |

### 17.2 Attempt 4 Verification Summary
- Complete pytest suite: **318 of 318 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- `pip check`: Clean (no broken requirements).
- Live Pilot Attempt 4 Outcome: **`NSE_FIVE_STOCK_PILOT_HALTED_ON_SAFETY_CONTROL`** (Raw retrieval proven; halted on `mtimestamp` key casing in normalization; exit code 6).
- Blocker Status: BLK-01, BLK-02, and BLK-04 remain strictly **OPEN** (STILL_BLOCKED).
- Milestone 5 Status: Strictly **BLOCKED**.

---

## 18. Milestone 4.9E NSE 4.0.1 Historical Payload Schema Alignment & Offline Replay Deliverables

### 18.1 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module | Status |
|---|---|---|---|---|
| **Versioned Schema Mapping** | Explicit mapping for `nse==4.0.1` camelCase payload (`NSE_4_0_1_HISTORICAL_CAMELCASE_V1`) | `phase7/sources/schema_mappings.py` | `tests/phase7/test_source_nse_401_schema.py` | **VERIFIED** |
| **Locale-Independent Date Parsing** | Parses `%d-%b-%Y` (e.g. `'01-Jan-2024'`) deterministically via English month map to ISO `YYYY-MM-DD` | `phase7/sources/schema_mappings.py` | `tests/phase7/test_source_nse_401_schema.py` | **VERIFIED** |
| **Strict Numeric Validation** | Rejects NaN, Infinity, negative prices, and negative quantities across float and integer parsers | `phase7/sources/schema_mappings.py` | `tests/phase7/test_source_nse_401_schema.py` | **VERIFIED** |
| **Normalized EOD Field Alignment** | Maps `mtimestamp`, `chOpeningPrice`, `chClosingPrice`, `chTotTradedQty`, `chTotTradedVal`, `vwap`, etc. | `phase7/sources/normalization.py` | `tests/phase7/test_source_nse_401_schema.py` | **VERIFIED** |
| **Preserved Payload Offline Replay** | Replays preserved RELIANCE raw payload (`59af0e39...`) offline; 22/22 rows normalized with 0 rejections | `tests/phase7/test_source_offline_replay.py` | `tests/phase7/test_source_offline_replay.py` | **VERIFIED** |

### 18.2 Milestone 4.9E Verification Summary
- Prior approved test baseline: **318 passing**.
- New Milestone 4.9E tests: **21 passing** across `test_source_nse_401_schema.py` and `test_source_offline_replay.py`.
- Complete pytest suite: **339 of 339 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- `pip check`: Clean (no broken requirements).
- `git diff --check`: Clean (zero whitespace errors).
- Offline Replay Result: **`OFFLINE_NORMALIZATION_REPLAY`** (22/22 rows normalized, 0 rejected, conserved, 100% Jan 2024 coverage).
- Checkpoint Status: **`NSE_401_SCHEMA_ALIGNED_OFFLINE_REPLAY_PASSED_LIVE_EXECUTION_NOT_AUTHORIZED`**.
- Blocker Status: BLK-01, BLK-02, and BLK-04 remain strictly **OPEN** (STILL_BLOCKED).
- Milestone 5 Status: Strictly **BLOCKED**.

---

## 19. Milestone 4.9 Five-Stock NSE Live Pilot Execution Deliverables & Closure

### 19.1 Runtime Execution Summary (Attempt 5 Live Execution)

| Capability / Requirement | Technical Description | Source Module | Staging Artifact | Status |
|---|---|---|---|---|
| **Single-Use Authorization Lifecycle** | Marker `4cab4671...` created outside Git; atomically renamed to consumed state | `phase7/sources/authorization.py` | `authorization/pilot_authorization.consumed.20261010T084213Z.json` | **VERIFIED** |
| **HTTP/2 Client Bootstrap** | Governed factory instantiated `nse.NSE`; session cookies refreshed externally | `phase7/sources/client_factory.py` | `raw/nse_cookies_httpx.json` | **VERIFIED** |
| **Historical Upstream Retrieval** | `fetch_equity_historical_data` executed sequentially for 5 symbols (Jan 2024, $\ge 2$s pacing) | `phase7/sources/pilot.py` | 5 external network calls (0 retries) | **VERIFIED (110 ROWS)** |
| **External Raw Persistence** | 5 raw JSON payloads serialized cleanly without credentials; SHA-256 computed | `phase7/sources/persistence.py` | `raw/historical/<SYMBOL>_...json` (5 files) | **VERIFIED** |
| **Canonical Normalization** | Mapped via `NSE_4_0_1_HISTORICAL_CAMELCASE_V1`; 110 rows normalized; 0 rejected | `phase7/sources/normalization.py` | `normalized/historical/<SYMBOL>_...jsonl` (5 files) | **VERIFIED** |
| **Audit Conservation & Manifests** | Conservation verified: $110 = 110 + 0$; all 5 manifests finalized with `status: SUCCEEDED` | `phase7/sources/pilot.py`<br/>`phase7/sources/manifest.py` | `manifests/manifest_<SYMBOL>_...json` (5 files) | **VERIFIED** |
| **Deterministic Client Cleanup** | `client.exit()` executed cleanly in `finally` block | `phase7/sources/pilot.py` | Audit counter `client_close_count=1` | **VERIFIED** |

### 19.2 Final Milestone 4.9 Verification Summary
- **Complete Test Baseline:** **339 of 339 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- **`pip check` Result:** Clean (no broken requirements).
- **`git diff --check` Result:** Clean (zero whitespace errors).
- **Process Outcome Code:** `NSE_FIVE_STOCK_PILOT_PASSED` (Exit code 0).
- **Milestone Closure Status:** **`NSE_FIVE_STOCK_PILOT_CLOSED_SUCCESSFULLY`**.
- **Dataset Classification:** **`FIVE_STOCK_LIVE_CAPABILITY_SAMPLE_NOT_RESEARCH_DATASET`**.
- **Negative Governance Declarations:** The pilot data is strictly a technical capability sample; it is NOT survivorship-free, NOT a point-in-time NIFTY 500 panel, DOES NOT pass Gate 1, is NOT production-ready, DOES NOT constitute validated alpha, is NOT suitable for model training, and DOES NOT provide evidence of investment performance.
- **Blocker Status Registry:**
  - `BLK-01` (Point-in-Time NIFTY 500 Constituent Membership History): **`STILL_BLOCKED`**
  - `BLK-02` (Historical OHLCV Prices and Daily Traded Value / Turnover): **`PILOT_CAPABILITY_CONFIRMED_GATE1_NOT_PASSED`**
  - `BLK-04` (Point-in-Time Sector Classification History): **`STILL_BLOCKED`**
- **Next Authorized Milestone:** **`MILESTONE 4.10A: CURRENT NIFTY 500 CONSTITUENT SNAPSHOT PILOT`**.
- **Milestone 5 Quarantine:** Strictly **BLOCKED**.

---

## 20. Milestone 4.10A Current NIFTY 500 Constituent Snapshot Pilot Deliverables & Closure

### 20.1 Runtime Execution & Deliverables Summary

| Capability / Requirement | Technical Description | Source Module | Staging Artifact / Test | Status |
|---|---|---|---|---|
| **Single-Use Snapshot Authorization** | Single-use marker scoped to `CURRENT_NIFTY500_CONSTITUENT_SNAPSHOT_PILOT`; atomic rename on validation | `phase7/sources/constituent_authorization.py` | `authorization/snapshot_authorization.consumed.20261010T102946Z.json` | **VERIFIED** |
| **Governed Constituent Adapter** | Dependency-injected adapter with strict index validation (`NIFTY 500` only) and fail-closed error handling | `phase7/sources/nse_constituents.py` | `tests/phase7/test_source_constituent_contract.py` | **VERIFIED** |
| **Header Row Detection & Conservation** | Recognizes index summary header (`symbol: NIFTY 500`); logs to rejected audit; verifies $501 = 500 + 1$ | `phase7/sources/nse_constituents.py` | `rejected/constituents/NIFTY_500_rejected_...jsonl` | **VERIFIED** |
| **Upstream Network Request** | Single live call to `nse.NSE.listEquityStocksByIndex(index="NIFTY 500")` | `phase7/sources/constituent_pilot.py` | 1 network request (0 retries) | **VERIFIED (501 ROWS)** |
| **External Raw Persistence** | Raw payload saved outside Git; raw SHA-256 computed (`37f6e829...`) | `phase7/sources/constituent_persistence.py` | `raw/constituents/NIFTY_500_snapshot_...json` | **VERIFIED** |
| **Snapshot Normalization & Freeze** | Normalized to `CURRENT_SNAPSHOT_ONLY`; SHA-256 computed (`8f4c439f...`); frozen as `CURRENT_NIFTY500_09Oct2026_8F4C439F` | `phase7/sources/nse_constituents.py`<br/>`phase7/sources/constituent_persistence.py` | `normalized/constituents/NIFTY_500_normalized_...jsonl` | **VERIFIED (500 EQUITIES)** |
| **Manifest Finalization** | Manifest finalized with status `SUCCEEDED`, duration 1.03s, client closed | `phase7/sources/constituent_pilot.py` | `manifests/manifest_NIFTY_500_...json` | **VERIFIED** |

### 20.2 Final Milestone 4.10A Verification Summary
- **Complete Test Baseline:** **389 of 389 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- **`pip check` Result:** Clean (no broken requirements).
- **`git diff --check` Result:** Clean (zero whitespace errors).
- **Process Outcome Code:** `NSE_CURRENT_NIFTY500_SNAPSHOT_PILOT_PASSED` (Exit code 0).
- **Dataset Classification:** `CURRENT_SNAPSHOT_ONLY`.
- **Capability Label:** `CURRENT_NIFTY500_SNAPSHOT_CAPABILITY_CONFIRMED`.
- **Negative Governance Declarations:** The constituent list is strictly a current snapshot as of 2026-10-09. It is NOT historical NIFTY 500 membership, NOT point-in-time membership, NOT survivorship-free, DOES NOT resolve BLK-01, DOES NOT satisfy Gate 1, and DOES NOT authorize model training.
- **Blocker Status Registry:**
  - `BLK-01` (Point-in-Time NIFTY 500 Constituent Membership History): **`STILL_BLOCKED`**
  - `BLK-02` (Historical OHLCV Prices and Daily Traded Value / Turnover): **`PILOT_CAPABILITY_CONFIRMED_GATE1_NOT_PASSED`**
  - `BLK-04` (Point-in-Time Sector Classification History): **`STILL_BLOCKED`**
- **Milestone 5 Quarantine:** Strictly **BLOCKED**.

---

## 21. Milestone 4.10B Governed 20-Stock Historical Batch Harness Deliverables

### 21.1 Delivered Code, Test, and Protocol Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Deterministic 20-Symbol Selection** | SHA256 ranking of snapshot symbols excluding 5 prior pilot equities; frozen outside Git | `phase7/sources/batch_selection.py` | `tests/phase7/test_source_batch_selection.py`<br/>`batch_4_10c/selection/` | **VERIFIED** |
| **Governed Batch Contract** | Binds exact selection hash, Q1 2024 dates, 1d interval, concurrency=1, pacing $\ge 2.0$s | `phase7/sources/batch_contract.py` | `tests/phase7/test_source_batch_contract.py`<br/>`batch_4_10c/contracts/` | **VERIFIED** |
| **Single-Use Batch Authorization** | Milestone 4.10C scope-bound marker validation and atomic consumption logic | `phase7/sources/batch_authorization.py` | `tests/phase7/test_source_batch_authorization.py` | **VERIFIED** |
| **Atomic Checkpointing & Resume Engine** | Tracks per-symbol states; enforces 10-point resume validation before trusting completed symbols | `phase7/sources/batch_checkpoint.py` | `tests/phase7/test_source_batch_checkpoint.py`<br/>`tests/phase7/test_source_batch_resume.py` | **VERIFIED** |
| **Batch Orchestrator & Exit Codes** | Coordinates sequential retrieval with 1-fail halt policy and 12-state exit code contract | `phase7/sources/batch_pilot.py` | `tests/phase7/test_source_batch_execution.py` | **VERIFIED** |
| **Batch Quality & Conservation Audit** | Audits row conservation across batch symbols without computing return/alpha metrics | `phase7/sources/batch_audit.py` | `tests/phase7/test_source_batch_execution.py` | **VERIFIED** |

### 21.2 Verification Summary
- **Complete Test Baseline:** **421 of 421 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- **`pip check` Result:** Clean (no broken requirements).
- **`git diff --check` Result:** Clean (zero whitespace errors).
- **Milestone Outcome Status:** `NSE_20_STOCK_BATCH_HARNESS_READY_LIVE_EXECUTION_NOT_AUTHORIZED`.
- **Classification:** `DETERMINISTIC_CURRENT_PANEL_OPERATIONAL_SAMPLE`.
- **Negative Governance Declarations:** The 20-symbol selection is strictly an operational capability harness sample. It is NOT representative by sector/market cap, NOT survivorship-free, NOT point-in-time, DOES NOT resolve BLK-01, DOES NOT satisfy Gate 1, and DOES NOT authorize model training.
- **Blocker Status Registry:**
  - `BLK-01` (Point-in-Time NIFTY 500 Constituent Membership History): **`STILL_BLOCKED`**
  - `BLK-02` (Historical OHLCV Prices and Daily Traded Value / Turnover): **`PILOT_CAPABILITY_CONFIRMED_GATE1_NOT_PASSED`**
  - `BLK-04` (Point-in-Time Sector Classification History): **`STILL_BLOCKED`**
- **Next Authorized Milestone:** **`MILESTONE 4.10C-2: OFFICIAL LISTING-DATE EVIDENCE PILOT`**.
- **Milestone 5 Quarantine:** Strictly **BLOCKED**.

---

## 23. Milestone 4.10C-2 Official Listing-Date Evidence Pilot Deliverables & Outcome

### 23.1 Delivered Code, Test, and Protocol Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Single-Use Evidence Authorization** | Scoped single-use marker (`OFFICIAL_LISTING_DATE_EVIDENCE_PILOT`) bound to PREMIERENE, NSE, Q1 2024 end, approved domains, max 5 requests | `phase7/sources/listing_evidence_authorization.py` | `tests/phase7/test_source_listing_evidence_authorization.py` | **VERIFIED** |
| **Atomic Evidence Persistence** | Storage layout outside Git (`authorization`, `raw`, `extracted`, `manifests`, `audit`, `logs`); immutable writes; no Git storage | `phase7/sources/listing_evidence_persistence.py` | `tests/phase7/test_source_listing_evidence_persistence.py` | **VERIFIED** |
| **Date-Semantic Classification Engine** | Distinguishes expected vs confirmed actual dates; ancillary prospectus and offer dates; zero date conflation | `phase7/sources/listing_evidence.py` | `tests/phase7/test_source_listing_evidence_semantics.py` | **VERIFIED** |
| **Issuer Identity Matching** | Exact symbol, security name, exchange matching; source-reported ISIN/CIN only; conflict detection | `phase7/sources/listing_evidence_acquisition.py` | `tests/phase7/test_source_listing_evidence_identity.py` | **VERIFIED** |
| **Governed Acquisition Runner & Safety Halt** | Atomic token consumption before request; fail-closed domain check halts on unapproved exact hostnames; zero network leakage | `phase7/sources/listing_evidence_acquisition.py` | `tests/phase7/test_source_listing_evidence_acquisition.py` | **VERIFIED** |

### 23.2 Runtime Execution & Verification Summary
- **Complete Test Baseline:** **496 of 496 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- **`pip check` Result:** Clean (no broken requirements).
- **`git diff --check` Result:** Clean (zero whitespace errors).
- **Execution Outcome:** Halted on fail-closed pre-request domain safety check (`www.sebi.gov.in` vs `sebi.gov.in`). Zero network requests dispatched. Exit code: 5.
- **Marker Status:** Single-use marker consumed atomically (`listing_evidence_authorization.consumed.20261010T120840Z.json`). Cannot be recreated or reused.
- **Retrospective Status:** PREMIERENE listing date remains `LISTING_DATE_UNVERIFIED`; retrospective outcome remains `EMPTY_RESPONSE_UNEXPLAINED`.
- **Milestone Outcome Status:** `PREMIERENE_LISTING_EVIDENCE_PILOT_HALTED_ON_SAFETY_CONTROL`.
- **Blocker Status Registry:**
  - `BLK-01` (Point-in-Time NIFTY 500 Constituent Membership History): **`STILL_BLOCKED`**
  - `BLK-02` (Historical OHLCV Prices and Daily Traded Value / Turnover): **`PILOT_CAPABILITY_CONFIRMED_GATE1_NOT_PASSED`**
  - `BLK-04` (Point-in-Time Sector Classification History): **`STILL_BLOCKED`**
- **Milestone 5 Quarantine:** Strictly **BLOCKED**.

---

## 22. Milestone 4.10C & 4.10C-1 Pre-Listing Interval Classification Deliverables

### 22.1 Delivered Code, Test, and Protocol Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Live Batch Execution & Fail-Closed Halt** | Single-use token consumed; live request for PREMIERENE yielded empty list; halted fail closed with Exit Code 5 | `phase7/sources/batch_pilot.py` | `batch_4_10c/runs/...`<br/>`batch_4_10c/authorization/...` | **VERIFIED** |
| **Listing Evidence Contract & Verification** | Immutable `ListingEvidenceRecord` dataclass; Priority 1–3 source hierarchy; checksum and exact symbol validation | `phase7/sources/listing_evidence.py` | `tests/phase7/test_source_listing_evidence.py` | **VERIFIED** |
| **Governed Pre-Listing Outcome Rules** | Empty response alone never proves listing date; verified $\text{listing\_date} > \text{end\_date}$ required for pre-listing | `phase7/sources/listing_evidence.py` | `tests/phase7/test_source_prelisting_classification.py` | **VERIFIED** |
| **Batch Acceptance Modes (Mode 1 vs Mode 2)** | Mode 1 (`TWENTY_DATA_BEARING_SECURITIES`) vs Mode 2 (`TWENTY_SELECTED_SECURITY_OUTCOMES`); Mode 2 preferred | `phase7/sources/batch_contract.py`<br/>`phase7/sources/batch_checkpoint.py` | `tests/phase7/test_source_batch_outcome_modes.py` | **VERIFIED** |
| **Halted Run Immutability Controls** | Strict verification that halted run, consumed token, and original contract remain 100% immutable | `phase7/sources/batch_checkpoint.py` | `tests/phase7/test_source_halted_run_immutability.py` | **VERIFIED** |
| **Retrospective Classification Record** | Retrospective classification of PREMIERENE as `EMPTY_RESPONSE_UNEXPLAINED` stored externally | N/A (External Staging) | `batch_4_10c/retrospective_classification/` | **VERIFIED** |

### 22.2 Verification Summary
- **Complete Test Baseline:** **447 of 447 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- **`pip check` Result:** Clean (no broken requirements).
- **`git diff --check` Result:** Clean (zero whitespace errors).
- **Milestone Outcome Status:** `NSE_PRELISTING_OUTCOME_POLICY_READY_EVIDENCE_ACQUISITION_NOT_AUTHORIZED`.
- **Classification:** `DETERMINISTIC_CURRENT_PANEL_OPERATIONAL_SAMPLE`.
- **Blocker Status Registry:**
  - `BLK-01` (Point-in-Time NIFTY 500 Constituent Membership History): **`STILL_BLOCKED`**
  - `BLK-02` (Historical OHLCV Prices and Daily Traded Value / Turnover): **`PILOT_CAPABILITY_CONFIRMED_GATE1_NOT_PASSED`**
  - `BLK-04` (Point-in-Time Sector Classification History): **`STILL_BLOCKED`**
- **Recommended Next Decision:** **`AUTHORIZE MILESTONE 4.10C-2: OFFICIAL LISTING-DATE EVIDENCE PILOT`**.
- **Milestone 5 Quarantine:** Strictly **BLOCKED**.

---

## 24. Milestone 4.10C-3 Canonical Official Evidence Host Validation Correction Deliverables & Outcome

### 24.1 Delivered Code, Test, and Protocol Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Canonical Official-Host Policy Engine** | Exact-host allowlist (`nsearchives.nseindia.com`, `nseindia.com`, `sebi.gov.in`, `www.nseindia.com`, `www.sebi.gov.in`); strict normalization; wildcards & suffix-matching rejected | `phase7/sources/official_domain_policy.py` | `tests/phase7/test_source_official_domain_policy.py` | **VERIFIED** |
| **Safe Per-Hop Redirect Policy** | No automatic client redirect (`follow_redirects=False`); max 3 hops; loop detection; protocol downgrade rejection; external targets trigger `ATTACHMENT_HOST_NOT_AUTHORIZED` | `phase7/sources/official_domain_policy.py` | `tests/phase7/test_source_official_domain_policy.py` | **VERIFIED** |
| **Marker Host Binding (`approved_hosts`)** | Authorization marker schema and cryptographic digest bind ordered canonical host list; rejection on unapproved hosts, omissions, or wildcards | `phase7/sources/listing_evidence_authorization.py` | `tests/phase7/test_source_listing_evidence_authorization.py`<br/>`tests/phase7/test_source_official_domain_policy.py` | **VERIFIED** |
| **Governed Acquisition Runner Integration** | Per-hop safe redirect loop; pre-body final host verification; final canonical host and redirect audit trail captured in manifest | `phase7/sources/listing_evidence_acquisition.py` | `tests/phase7/test_source_listing_evidence_acquisition.py` | **VERIFIED** |
| **Security Regression Test Suite** | 48 mocked tests covering all 47 mandated criteria; explicit `test_www_sebi_gov_in_is_an_exact_approved_host` reproducing and resolving previous halt | `tests/phase7/test_source_official_domain_policy.py` | `tests/phase7/test_source_official_domain_policy.py` | **VERIFIED** |

### 24.2 Verification Summary
- **Complete Test Baseline:** **544 of 544 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- **`pip check` Result:** Clean (no broken requirements).
- **`git diff --check` Result:** Clean (zero whitespace errors).
- **Static Candidate Validation:** All 3 candidate URLs validated statically as `ACCEPTED` (0 network requests, 0 sockets opened):
  - `https://nsearchives.nseindia.com/corporate/ADV_INE0BS701011_02SEP2024.pdf`: `nsearchives.nseindia.com` (ACCEPTED)
  - `https://www.sebi.gov.in/filings/public-issues/aug-2024/premier-energies-limited-prospectus_86360.html`: `www.sebi.gov.in` (ACCEPTED)
  - `https://www.sebi.gov.in/filings/public-issues/aug-2024/premier-energies-limited-rhp_86076.html`: `www.sebi.gov.in` (ACCEPTED)
- **Milestone Outcome Status:** `OFFICIAL_EVIDENCE_DOMAIN_VALIDATION_CORRECTED_LIVE_ACQUISITION_NOT_AUTHORIZED`.
- **Classification:** `DETERMINISTIC_CURRENT_PANEL_OPERATIONAL_SAMPLE`.
- **Blocker Status Registry:**
  - `BLK-01` (Point-in-Time NIFTY 500 Constituent Membership History): **`STILL_BLOCKED`**
  - `BLK-02` (Historical OHLCV Prices and Daily Traded Value / Turnover): **`PILOT_CAPABILITY_CONFIRMED_GATE1_NOT_PASSED`**
  - `BLK-04` (Point-in-Time Sector Classification History): **`STILL_BLOCKED`**
- **Recommended Next Decision Phrase:** **`RE-AUTHORIZE MILESTONE 4.10C-2 AFTER DOMAIN VALIDATION FIX`**.
- **Milestone 5 Quarantine:** Strictly **BLOCKED**.

---

## 25. Owner Decision: Defer External NSE/SEBI Evidence Acquisition & Licensing Review Posture

### 25.1 Executive Directives
- **Effective Date:** 2026-10-10
- **Governing Directives:**
  1. The project will continue operating strictly with NSE data and evidence already acquired, verified, and preserved in external staging.
  2. No additional NSE or SEBI evidence acquisition, historical batch execution, full-panel download, or external-source expansion is authorized at this time.
  3. Formal NSE/SEBI permission and commercial licensing review will be pursued when the project reaches the owner's required technical and commercial readiness stage.
  4. Ongoing development remains internal and non-distributed.
  5. Existing external staging evidence, contracts, checksums, and consumed markers remain immutable.
  6. Unresolved listing dates (specifically `PREMIERENE`) remain `LISTING_DATE_UNVERIFIED` and retrospective outcome remains `EMPTY_RESPONSE_UNEXPLAINED`.
  7. Gate 1 Blockers (`BLK-01`, `BLK-02`, and `BLK-04`) remain strictly open and fail-closed.
  8. Quantitative target generation, model training, and performance metrics calculation remain strictly prohibited. Milestone 5 remains quarantined.

### 25.2 Preserved Staging Assets Under Active Invariant
- **Five-Stock Live OHLCV Evidence:** `RELIANCE`, `TCS`, `HDFCBANK`, `INFY`, `ICICIBANK` (January 2024; 110 raw/normalized rows; 0 rejected rows).
- **Frozen Current Snapshot:** `CURRENT_NIFTY500_09Oct2026_8F4C439F` (500 unique valid equities).
- **Frozen 20-Symbol Deterministic Sample:** Checksum `60dd0358...`, ordered-symbol hash `26e4be7c...`.
- **Halted Batch Run:** `BATCH_4_10C_HISTORICAL_20STOCK_2024Q1_20261010T112814Z` (halted fail-closed on Symbol 0 `PREMIERENE`).
- **Consumed Authorization Tokens:** Permanently consumed and non-reusable.

---

## 26. Milestone 4.11 Offline Internal Production-Readiness Hardening Deliverables

### 26.1 Operations and Durability Framework
- Created `phase7/operations/` package containing 11 production-readiness modules:
  - `atomic_io.py`: Atomic writes with flush, fsync, SHA-256 validation, path checks, and overwrite refusal.
  - `file_lock.py`: Inter-process file locking (`.process_lock.raw`), single-writer directory gate, stale lock detection, and single-request gate.
  - `integrity.py`: Checkpoint/manifest integrity verification, mathematical row conservation ($S = N + R$), and contract matching.
  - `recovery.py`: Fail-closed crash recovery inspection, resume prerequisite validator, mandatory active marker enforcement.
  - `backup_restore.py`: Governed offline backup and restore validator with SHA-256 inventory and temporary/session file filtering.
  - `fault_injection.py`: Controlled lifecycle crash framework (20 injection points), disk full (ENOSPC), permission denied (EACCES).
  - `security_validation.py`: Hostile input defense (shell, metacharacters, traversal, UNC, device, NTFS, Unicode bidi/slash, NaN/Inf).
  - `scale_simulation.py`: Synthetic universe generators (20, 100, 500 symbols $\times$ 65, 252, 3000 sessions) and memory tracking.
  - `audit_reconciliation.py`: Structured JSONL audit logging with UTC timestamps, secret redaction, and CRLF escaping.
  - `drill_runner.py`: Executor for DRILL-01 through DRILL-16.
  - `readiness_report.py`: 15-domain engineering scorecard generator.

### 26.2 Automated Test Battery & Operational Drills
- Prior test baseline: **544 passing**.
- New automated tests added: **250 passing** (Target: 200–250).
- Total test suite: **794 of 794 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- Total suite execution time: **~60 seconds**.
- Operational Drill Program: **16 of 16 drills passed (100%)**. Output JSON records written exclusively to `C:\Users\r_chh\gaurvideep_phase7_staging\nse500\production_readiness_4_11\drills\`.
- Network Quarantine: **100% verified** via autouse OS-level socket denial fixture in `tests/phase7/conftest.py`. Zero network calls made.
- Gating Scorecard Classification: **`INTERNAL_NON_DISTRIBUTED_PRODUCTION_LIKE_READINESS_CONFIRMED`** (all 15 domains PASS).
- Blocker Status: `BLK-01`, `BLK-02`, and `BLK-04` remain **STILL_BLOCKED** / **OPEN**.
- Milestone 5 Quarantine: Strictly **BLOCKED**.

---

## 27. Milestone 4.12 Internal Offline Application Integration Deliverables

### 27.1 Unified Operator Console Architecture
- Created `phase7/operator/` package providing a unified, local, offline, read-only operator console:
  - `constants.py`: Mandatory governance banners and readiness classification constants.
  - `network_quarantine.py`: Runtime network denial intercepting `socket.socket.connect`, `socket.create_connection`, `httpx.Client.send`, `urllib.request.urlopen`, and `requests.Session.send`; logs sanitized audit events and displays `NETWORK_OPERATION_BLOCKED_BY_INTERNAL_OFFLINE_POLICY`.
  - `single_instance.py`: Single-instance exclusive filesystem lock (`.process_lock` / `.operator_app.lock`) preventing concurrent application instances.
  - `read_only_guard.py`: Fail-closed immutability guard refusing file mutations, unlinks, overwrites, automatic repairs, and fallback generation on preserved evidence.
  - `core.py`: Coordinating backend implementing all 10 required views and data aggregations.
  - `cli.py`: Standard-library offline CLI/TUI interface supporting `--screen 1..10`, `--all`, `--demo`, `--export`, and interactive menus.
  - `gui.py`: Tkinter desktop GUI featuring bold banner alerts, tabbed notebook navigation (`ttk.Notebook`), Treeview evidence grids, and simulated network quarantine verification.
  - `app.py`: Unified application runner managing network quarantine and single-instance locks.
  - `__main__.py`: Direct module execution entry point (`python -m phase7.operator`).

### 27.2 Implemented Operator Views
1. **Readiness Dashboard:** Classification `INTERNAL_NON_DISTRIBUTED_PRODUCTION_LIKE_READINESS_CONFIRMED`, 811 total passing tests, 16 drills, 15-domain scorecard.
2. **Evidence Inventory:** Indexes 98 preserved evidence assets across staging with SHA-256 digests and immutability flags.
3. **Manifest Verifier:** Cryptographic verification of manifests, checksum validation, and mathematical row conservation ($S = N + R$).
4. **Batch-State Viewer:** Halted batch `batch_4_10c` inspection, checkpoint progress (0 completed, 1 failed, 19 pending), and non-resume enforcement.
5. **Operational-Drill Viewer:** 16 drills loaded with exit-code disambiguation (runner exit 0, SUT exits 1, 28, 13, 9, 0).
6. **Backup and Restore Verifier:** Bit-for-bit SHA-256 archive verification, zero data loss, and temporary file exclusion.
7. **Governance and Blocker View:** Displays DEC-20261010-36, Gate 1 NOT PASSED, Milestone 5 BLOCKED, and blocker statuses.
8. **Authorization Registry:** Verifies consumed markers, confirms 0 active markers, and prohibits marker generation.
9. **Metadata-Only Audit Export:** Exports sanitized JSON bundle; verifies zero trade prices, raw market quotes, or credentials leaked.
10. **Synthetic Demonstration Mode:** Isolated 5-symbol simulation verifying clean generation and fail-closed tamper detection.

### 27.3 Automated Test Suite
- New automated tests added: **17 passing** in `tests/phase7/test_operator_app.py`.
- Total test suite: **811 of 811 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- Network Quarantine: Verified 100% offline. Zero socket/HTTP calls made.

---

## 28. Milestone 4.13 Internal Offline Operator Acceptance Protocol & Framework

### 28.1 Executive Scope & Authorization
- **Authority:** Authorized by Project Owner directive (Start Date: 2026-10-12).
- **Minimum Duration:** 5 working days (`2026-10-12` through `2026-10-16`).
- **Minimum Operational Sessions:** 10 sessions (2 per working day).
- **Minimum Operating Time:** 5 cumulative hours (300 minutes).
- **Operational Mode:** Strictly offline, read-only, internal, non-distributed console.
- **Governing Protocol:** `docs/PHASE7_OPERATOR_ACCEPTANCE_PROTOCOL.md`.
- **Classification Invariant:** `INTERNAL_NON_DISTRIBUTED_PRODUCTION_LIKE_READINESS_CONFIRMED`.

### 28.2 Acceptance Session Matrix
1. **Day 1 (2026-10-12):**
   - `S01`: Application Lifecycle, Startup & Single-Instance Lock Concurrency (30 min)
   - `S02`: Screen 1 Readiness Dashboard & 15-Domain Scorecard Integrity (30 min)
2. **Day 2 (2026-10-13):**
   - `S03`: Screen 2 Evidence Inventory Indexing & Preserved Checksums (30 min)
   - `S04`: Screen 3 Manifest Cryptographic Verification & Row Conservation ($S = N + R$) (30 min)
3. **Day 3 (2026-10-14):**
   - `S05`: Screen 4 Halted-Batch Invariant Inspection & Replay Prohibition (30 min)
   - `S06`: Screen 5 Operational Drill Verification & Exit-Code Separation (30 min)
4. **Day 4 (2026-10-15):**
   - `S07`: Screen 6 Backup & Restore Disaster Recovery Verification (30 min)
   - `S08`: Screen 7 Governance Blockers & Owner Decision Quarantine (30 min)
5. **Day 5 (2026-10-16):**
   - `S09`: Screen 8 Authorization Registry & Zero Active Marker Verification (30 min)
   - `S10`: Screen 9 Metadata Audit Bundle Export & Screen 10 Synthetic Demonstration (30 min)

### 28.3 Acceptance Logging & External Staging Isolation
- Acceptance evidence directory: `C:\Users\r_chh\gaurvideep_phase7_staging\nse500\acceptance_4_13\sessions\`.
- Exactly 0 external network requests across all sessions.
- Exactly 0 evidence modifications or in-place overwrites.
- Exactly 0 active authorization markers generated.
- Exactly 0 market data or session execution records written into Git.
- Phase 6 vaults sealed; Milestone 5 strictly blocked.

---

## 29. Milestone 4.13A Correct Operator Acceptance Evidence Semantics Deliverables

### 29.1 Architecture and Evaluation Engine
- Implemented real-time operator acceptance validation in `phase7/operator/acceptance_runner.py`:
  - `SessionRecordType` enum (`REAL_OPERATOR_SESSION`, `ACCEPTANCE_HARNESS_DRY_RUN`, `SIMULATED_SESSION`).
  - `AcceptanceStatus` enum (`INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_IN_PROGRESS`, `INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_PASSED`, `INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_REJECTED`).
  - `OperatorAcceptanceEvaluator` enforcing real-time evidence semantics:
    1. Measures duration strictly from actual ISO start and end timestamps (`(end_timestamp - start_timestamp).total_seconds()`).
    2. Future timestamps rejected (`FUTURE_TIMESTAMP_REJECTED`).
    3. Caller-declared nominal duration rejected as proof (`DURATION_MISMATCH_REJECTED`).
    4. Dry-run and simulated sessions strictly excluded from acceptance totals.
    5. Overlapping session intervals rejected (`OVERLAPPING_SESSION_REJECTED`).
    6. Duplicate session IDs rejected (`DUPLICATE_SESSION_REJECTED`).
    7. Requires >= 5 distinct actual working calendar dates (`FIVE_DISTINCT_DATES_REQUIRED`).
    8. Requires >= 10 real operator sessions (`TEN_REAL_SESSIONS_REQUIRED`).
    9. Requires >= 18,000 seconds (5.0 cumulative hours) of actual elapsed operating time (`FIVE_HOURS_REQUIRED`).
    10. Requires >= 2 genuine post-restart sessions (`POST_RESTART_SESSIONS_REQUIRED`).
    11. Prohibits premature closure before authorized end date `2026-10-16` (`PREMATURE_CLOSURE_REJECTED`).

### 29.2 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Real-Time Evidence Evaluator** | Validates session typing, ISO timestamps, duration conservation, overlaps, duplicates, dates, restarts, and premature closure | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_acceptance.py` | **VERIFIED** |
| **Session Typing & State Enums** | `SessionRecordType` and `AcceptanceStatus` enums | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_acceptance.py` | **VERIFIED** |
| **Existing Records Reclassification** | Preserves all 10 existing records in external staging, reclassifying future dates as `ACCEPTANCE_HARNESS_DRY_RUN` | External Staging | `acceptance_4_13/sessions/session_s*.json` | **VERIFIED** |
| **Focused Acceptance Test Battery** | 14 focused tests verifying each acceptance rule, edge case, and clean pass | N/A | `tests/phase7/test_operator_acceptance.py` (14 tests) | **VERIFIED** |

### 29.3 Verification and Current Status
- Prior test baseline: **811 passing**.
- New acceptance semantics tests added: **14 passing** in `tests/phase7/test_operator_acceptance.py`.
- Total test suite: **825 of 825 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- `pip check`: Clean (no broken requirements).
- `git diff --check`: Clean (zero whitespace errors).
- External staging master summary status: **`INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_IN_PROGRESS`** (`acceptance_passed: false`, `real_operator_sessions_count: 0`, `dry_run_sessions_count: 10`).
- Final status may become **`INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_PASSED`** strictly on or after `2026-10-16` after genuine real-time execution across 5 working dates.
- Milestone 5 Quarantine: Strictly **BLOCKED**.

---

## 30. Milestone 4.13B Two-Phase Real Operator Session Lifecycle Deliverables

### 30.1 Architecture and Governed CLI Lifecycle
- Implemented stateful, two-phase operator acceptance lifecycle in `phase7/operator/acceptance_runner.py`:
  - `AcceptanceExitCode` enum defining stable exit codes (0: `SUCCESS`, 2: `SCHEMA_VALIDATION_ERROR`, 3: `LIFECYCLE_CONFLICT`, 4: `LOCK_FAILURE`, 5: `TIMESTAMP_OR_DURATION_FAILURE`, 6: `INTEGRITY_FAILURE`, 7: `GOVERNANCE_BOUNDARY_FAILURE`, 8: `SESSION_INCOMPLETE_OR_MINIMUM_DURATION_NOT_MET`, 9: `NETWORK_OR_EVIDENCE_MUTATION_FAILURE`, 10: `UNEXPECTED_INTERNAL_ERROR`).
  - `OperatorRole` enum (`OWNER`, `AUTHORIZED_INTERNAL_OPERATOR`).
  - `InterfaceMode` enum (`CLI`, `GUI`, `CORE`).
  - `AcceptanceWorkflow` enum (10 governed workflows).
  - `GOVERNED_SESSION_WORKFLOW_MAP`: Mandates workflow binding for `REAL-S01` (`READINESS_DASHBOARD_AND_LIFECYCLE`) and `REAL-S02` (`EVIDENCE_INVENTORY_AND_FILE_HEALTH`).
  - `AcceptanceSessionLock`: Process file lock under `<acceptance_root>\locks\<ID>.lock` preventing concurrent sessions.
  - Subcommands:
    1. `start-session`: Validates session ID (`REAL-S[0-9]{2}`), role, mode, workflow binding; acquires lock; records UTC start timestamp, monotonic start time, host identity, boot timestamp (`GetTickCount64`), and Git commit SHA; creates immutable `.active.json`; logs audit record.
    2. `status`: Displays non-mutating governed session metadata, reporting `MINIMUM_REAL_DURATION_NOT_YET_MET` when $< 1,800$s.
    3. `finalize-session`: Validates in-progress checksum and session lock; verifies wall-clock duration and monotonic clock divergence ($\le 5$s); enforces $\ge 1,800$s for `PASS` (exit code 8 if below); validates sanitized observations and defect references (`OPACC-[0-9]{8}-[0-9]{3,}`); enforces zero network requests, evidence mutations, and active markers; writes `.final.json` to `real_sessions/`; cleans in-progress state and lock; updates master summary.
    4. `abort-session`: Finalizes session with `status: ABORTED`, preserving elapsed time and audit history without contributing to passed totals.
    5. `validate-session`: Validates on-disk session record checksums and schema integrity.
    6. `summarize`: Recomputes master summary separating real passed sessions from dry-run, simulated, or aborted records.

### 30.2 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Two-Phase Session Runner & CLI** | Governed CLI entry point supporting `start-session`, `status`, `finalize-session`, `abort-session`, `validate-session`, `summarize` | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_acceptance_lifecycle.py` | **VERIFIED** |
| **Lifecycle Constants & Contracts** | Exit codes, operator roles, interface modes, workflow enums, session/defect ID regexes | `phase7/operator/constants.py`, `phase7/operator/__init__.py` | `tests/phase7/test_operator_acceptance_lifecycle.py` | **VERIFIED** |
| **System Boot & Monotonic Binding** | Hardware tick count boot timestamp and monotonic vs wall-clock divergence checks | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_acceptance_lifecycle.py` | **VERIFIED** |
| **Lock Concurrency & In-Progress State** | Cross-process file locks, atomic write helpers, and `.active.json` state tracking | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_acceptance_lifecycle.py` | **VERIFIED** |
| **Lifecycle Test Battery** | 12 comprehensive unit and integration tests covering all lifecycle transitions and error codes | N/A | `tests/phase7/test_operator_acceptance_lifecycle.py` (12 tests) | **VERIFIED** |

### 30.3 Verification and Current Status
- Prior test baseline: **825 passing**.
- New lifecycle tests added: **12 passing** in `tests/phase7/test_operator_acceptance_lifecycle.py`.
- Total test suite: **837 of 837 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- Focused operator acceptance tests: **43 of 43 passing** (`test_operator_app.py`, `test_operator_acceptance.py`, `test_operator_acceptance_lifecycle.py`).
- `pip check`: Clean (no broken requirements).
- `git diff --check`: Clean (zero whitespace errors).
- Existing 10 dry-run records preserved and unchanged in external staging.
- Real sessions `REAL-S01` and `REAL-S02` NOT executed during implementation checkpoint.
- Acceptance Status: **`INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_IN_PROGRESS`**.
- Milestone 5 Quarantine: Strictly **BLOCKED**.

---

## 31. Milestone 4.13C Governed Operator Active-Operation Accounting & Stale REAL-S01 Remediation

### 31.1 Architecture & Governance Directives
- **Stale Session Abort:** Aborted unattended overnight session `REAL-S01` (`STALE_UNATTENDED_SESSION`), preserving wall-clock interval for audit while crediting 0.0 operating seconds and releasing session lock.
- **Defect OPACC-20261014-001:** Preserved in external acceptance defect register; refreshed Screen 1 readiness dashboard test count baseline to 837 passing tests.
- **Governed Active Check-In Protocol:**
  - Implemented `check-in` subcommand:
    `python -m phase7.operator.acceptance_runner check-in --session-id <SESSION_ID> --acceptance-root "<ACCEPTANCE_ROOT>"`
  - Maximum qualifying gap between checkpoints: 300 seconds.
  - Gaps > 300 seconds excluded (0.0 active seconds added).
  - Minimum qualifying duration for PASS: 1,800 active seconds.
  - Separation of wall-clock duration (`wall_clock_duration_seconds`) and accepted active operating duration (`active_operating_seconds`).
  - Strict offline execution: 0 network calls, 0 evidence mutations.

### 31.2 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Active Check-In Command & Accounting** | Governed `check-in` CLI subcommand, interval bounding ($\le 300$s), and active seconds calculation | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_active_checkins.py` | **VERIFIED** |
| **Active Time Validation & Enforcement** | Finalization rejection when active seconds $< 1,800$s; integrity and monotonic check-in validation | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_active_checkins.py` | **VERIFIED** |
| **Check-In Test Battery** | 10 focused tests covering overnight gaps, interval exclusion, tamper rejection, and network/evidence safety | N/A | `tests/phase7/test_operator_active_checkins.py` (10 tests) | **VERIFIED** |

### 31.3 Verification and Current Status
- Focused operator test suite: **53 of 53 passing** (`test_operator_app.py`, `test_operator_acceptance.py`, `test_operator_acceptance_lifecycle.py`, `test_operator_active_checkins.py`).
- Staged REAL-S01 aborted and validated (0.0 accepted operating seconds).
- Active Operation Accounting Status: **`OPERATOR_ACTIVE_TIME_ACCOUNTING_READY`**.
- Acceptance Status: **`INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_IN_PROGRESS`**.
- Milestone 5: **BLOCKED**.

---

## 32. Milestone 4.13C Reconcile Current Test Baseline and Govern Replacement Session REAL-S11

### 32.1 Architecture & Governance Directives
- **Decoupled Baseline Architecture:** Decoupled Screen 1 from hard-coded test totals. Loaded read-only governed metadata record `readiness_baseline.json` distinguishing Last Qualified Milestone 4.12 Baseline (811/811 at commit `48c5748`), Last Qualified Milestone 4.13B Baseline (837/837 at commit `ee01c25`), and Current Verified Regression Baseline (862/862 at commit `0ee8e1a`).
- **Defect OPACC-20261014-001 Transition:** Transitioned status from `OPEN` to `CORRECTED_PENDING_OPERATOR_RETEST` in external register; designated operator retest session as `REAL-S11`.
- **Governed Replacement Session REAL-S11:**
  - Preserved aborted `REAL-S01` permanently as immutable audit history. Re-starting or reusing `REAL-S01` is strictly prohibited.
  - Authorized `REAL-S11` bound strictly to `READINESS_DASHBOARD_AND_LIFECYCLE` with replacement linkage metadata (`replaces_session_id: REAL-S01`, `replacement_reason: STALE_UNATTENDED_SESSION`, `original_outcome: ABORTED`, `original_accepted_seconds: 0`, `replacement_authorized_by: OWNER`, `replacement_authorization_date: 2026-10-14`, `replacement_reuse_prohibited: true`).
  - Zero inherited time and zero inherited check-ins; overwrite of `REAL-S01.final.json` prohibited; single replacement per aborted session enforced.
  - Mandate remains 10 passed real sessions (`REAL-S11` + `REAL-S02`..`REAL-S10`).
- **Check-In Integrity Reconciliation:** Bounded intervals ($\le 300$s) determine active time; trailing unmonitored time after last check-in is excluded from finalization credit; recommended check-in cadence is ~4 minutes (240s); duplicate timestamps and foreign check-in injections are rejected.

### 32.2 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Governed Readiness Baseline Record** | Cryptographically verified JSON metadata record distinguishing M4.12, M4.13B, and current regression baselines | `phase7/operator/readiness_baseline.json`, `phase7/operator/core.py` | `tests/phase7/test_operator_app.py` | **VERIFIED** |
| **Baseline Distinction & Dynamic Loading** | Read-only loading without runtime pytest invocation; distinct display in CLI and GUI | `phase7/operator/core.py`, `phase7/operator/cli.py`, `phase7/operator/gui.py` | `tests/phase7/test_operator_app.py` | **VERIFIED** |
| **Replacement Governance & Validation** | Session ID pattern, workflow binding, metadata linkage, zero inheritance, single replacement enforcement | `phase7/operator/constants.py`, `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_replacement_session.py` | **VERIFIED** |
| **Check-In Integrity Reconciliation** | Trailing interval exclusion, monotonic timestamp enforcement, duplicate rejection, session ID binding | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_replacement_session.py` | **VERIFIED** |
| **Replacement & Integrity Test Battery** | 13 comprehensive tests covering replacement rules, zero inheritance, audit preservation, and check-in integrity | N/A | `tests/phase7/test_operator_replacement_session.py` (13 tests) | **VERIFIED** |

### 32.3 Verification and Current Status
- Focused operator test suite: **68 of 68 passing** (`test_operator_app.py`, `test_operator_acceptance.py`, `test_operator_acceptance_lifecycle.py`, `test_operator_active_checkins.py`, `test_operator_replacement_session.py`).
- Complete repository test suite: **862 of 862 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- `pip check`: Clean (no broken requirements).
- `git diff --check`: Clean (zero whitespace errors).
- External defect `OPACC-20261014-001` transitioned to `CORRECTED_PENDING_OPERATOR_RETEST`.
- Aborted `REAL-S01` record and checksum intact and untouched.
- Status: **`OPERATOR_ACCEPTANCE_REPLACEMENT_PLAN_READY`**.
- Acceptance Status: **`INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_IN_PROGRESS`**.
- Milestone 5: **BLOCKED**.


---

## 33. Milestone 4.14 Quarantined Paper-Observation Policy and Parameter Integration Deliverables & Closure

### 33.1 Architecture & Governance Directives
- **Quarantined Pure Implementation:** Established `phase7/paper_policy/` containing pure, deterministic, offline evaluation policies and parameter schemas under governed parameter set ID `GOVERNED_PAPER_OBSERVATION_POLICY_V1` (version `1.0.0`).
- **Source Mode Integrity:** Enforced source mode validation distinguishing `SYNTHETIC_LAB`, `RECORDED_FIXTURE_LAB`, and `LIVE_PROD_REJECTED`. Any synthetic payload masquerading as production or missing explicit synthetic/fixture markings is rejected fail-closed.
- **Cryptographic Provenance Contracts:** Verified SHA-256 payload digests and source attribution contracts before policy evaluation.
- **Freshness Bounds:** Rejection of stale quote (>60s) and stale VWAP (>300s) timestamps; rejection of future-dated timestamps (>5s skew).
- **Formula Type Distinction:** True trade-level tick VWAP (`TICK_EXACT_VWAP`) vs candle-aggregated approximations (`CANDLE_TYPICAL_PRICE_APPROXIMATION`). Approximations restricted to display-only and rejected for signal or trigger generation.
- **Opening Range Window Governance:** Explicit evaluation of 09:15–09:30 IST window with 30-second post-interval settlement buffer (earliest evaluation 09:30:30 IST).
- **Price/OI State Quadrants:** Bounded 4-state classification (`LONG_BUILDUP`, `SHORT_BUILDUP`, `SHORT_COVERING`, `LONG_UNWINDING`) with neutral band filtering (0.2% price change, 1.0% OI change). Strictly labeled `PRICE_OI_STATE`; forbidden from outputting "institutional positioning" claims.
- **Options Wall Quality:** Filtered to $\pm 15\%$ spot price strikes, maximum call OI (resistance) and maximum put OI (support), with explicit conflict metadata disclosure when multiple strikes tie.
- **Put-Call Ratio (PCR):** Evaluated strictly on single expiry and single observation date; zero-denominator rejected fail-closed.
- **Paper Risk Position Estimates:** Evaluated paper-only sizing (`PAPER_POSITION_ESTIMATE`) capped at maximum account risk (1.0%) and maximum position limit (5.0%). Strictly forbidden from generating order or broker execution commands.
- **Centralized Gating Engine (G01–G24):** Sequential fail-closed evaluation of 24 distinct gates producing deterministic outcome `POLICY_SIMULATION_COMPLETE` or explicit `PolicyReasonCode`.
- **Operator Integration (Screen 11):** Implemented Paper Policy Lab screen in Operator Core, CLI interactive menu, app launcher, and optional GUI tab (`include_lab=True`).

### 33.2 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Policy Constants & Reason Codes** | Governed parameter set metadata, reason codes, banners, and Gate descriptions G01–G24 | `phase7/paper_policy/constants.py`, `phase7/paper_policy/reason_codes.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Fail-Closed Policy Configurations** | Thresholds, time intervals, strike filters, risk caps, and master configuration dataclasses | `phase7/paper_policy/config.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Source Mode & Masquerade Guard** | Permitted source mode validation; fail-closed rejection of unapproved or disguised sources | `phase7/paper_policy/source_mode.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Cryptographic Provenance Contract** | SHA-256 payload verification, source attribution, and pipeline version contract | `phase7/paper_policy/provenance.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Freshness & Timestamp Policy** | Quote freshness ($\le 60$s), VWAP freshness ($\le 300$s), clock skew detection | `phase7/paper_policy/freshness.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **VWAP Policy & Formula Separation** | Trade-level vs candle approximation distinction; display-only restriction enforcement | `phase7/paper_policy/vwap_policy.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Opening Range Policy** | 09:15–09:30 IST window validation, 30s settlement buffer, break-out/break-down detection | `phase7/paper_policy/opening_range.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Price/OI State Policy** | 4-quadrant state classification with neutral bands; institutional claim prohibition | `phase7/paper_policy/price_oi_state.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Options Wall Quality Policy** | $\pm 15\%$ strike filter, support/resistance identification, conflict disclosure | `phase7/paper_policy/options_quality.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Put-Call Ratio (PCR) Policy** | Single expiry/date validation, zero-denominator guard, bounded PCR evaluation | `phase7/paper_policy/pcr_policy.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Paper Risk Position Estimator** | Paper-only sizing estimate, 1% risk / 5% position caps, order term prohibition | `phase7/paper_policy/paper_risk.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Centralized Eligibility Gate (G01–G24)** | Sequential gate pipeline, fail-closed rejection, deterministic simulation results | `phase7/paper_policy/eligibility_gate.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **View Models & Screen 11 Lab** | Operator presentation, formatted summary, CLI and GUI integration | `phase7/paper_policy/view_models.py`, `phase7/operator/core.py`, `phase7/operator/cli.py`, `phase7/operator/gui.py` | `tests/phase7/test_paper_policy.py` | **VERIFIED** |
| **Focused Test Battery** | 55 comprehensive unit tests covering all gates, policies, configurations, and boundaries | N/A | `tests/phase7/test_paper_policy.py` (55 tests) | **VERIFIED** |

### 33.3 Verification and Current Status
- Focused operator test suite: **123 of 123 passing** (`test_operator_app.py`, `test_operator_acceptance.py`, `test_operator_acceptance_lifecycle.py`, `test_operator_active_checkins.py`, `test_operator_replacement_session.py`, `test_paper_policy.py`).
- Complete repository test suite: **917 of 917 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- `pip check`: Clean (no broken requirements).
- `git diff --check`: Clean (zero whitespace errors).
- Milestone 4.14 Status: **`QUARANTINED_PAPER_POLICY_INTEGRATION_COMPLETE`**.
- Operating Mode: **`SYNTHETIC_AND_GOVERNED_FIXTURE_POLICY_LAB`**.
- Operating Status: **`SYNTHETIC_AND_GOVERNED_FIXTURE_POLICY_LAB_READY`**.
- External Acquisition Mode: **`EXTERNAL_EVIDENCE_ACQUISITION_DEFERRED_BY_OWNER`**.
- Analytical Status: **`ANALYTICAL_EXECUTION_BLOCKED_BY_GATE1`**.
- Modeling Status: **`MODEL_EXECUTION_BLOCKED_BY_MILESTONE5`**.
- Order Status: **`ORDER_EXECUTION_DISABLED`**.
- Operator Acceptance Status: **`INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_IN_PROGRESS`** (Milestone 4.13 acceptance records untouched).
- Milestone 5 Quarantine: Strictly **BLOCKED**.

---

## 34. Milestone 4.13D Second-Generation Acceptance Replacements REAL-S12 and REAL-S13

### 34.1 Architecture & Governance Directives
- **Second-Generation Replacement Governance:** Pre-flight inspection identified aborted sessions `REAL-S02` (aborted 2026-11-02 as `STALE_UNATTENDED_SESSION`) and `REAL-S11` (aborted 2026-10-14 as `STALE_UNATTENDED_SESSION`). Governed authorization establishes:
  - `REAL-S12` directly replacing `REAL-S02` for workflow `EVIDENCE_INVENTORY_AND_FILE_HEALTH`.
  - `REAL-S13` directly replacing `REAL-S11` for workflow `READINESS_DASHBOARD_AND_LIFECYCLE` in replacement chain `REAL-S01 -> REAL-S11 -> REAL-S13`.
  - Predecessor mapping strictly enforces that `REAL-S13` directly replaces `REAL-S11` and must not map directly to `REAL-S01`.
- **Replacement Lineage Validation:** Implemented recursive lineage resolution (`get_replacement_chain`) and cycle/linkage verification (`validate_replacement_chain`) to validate multi-generation replacement hierarchies and enforce single direct replacement per aborted session.
- **Replacement Invariants & Complete Isolation:**
  - Replacements start with strictly `0.0` active operating seconds, 0 inherited check-ins, 0 inherited timestamps, and independent single-session locks.
  - Authorization alone creates zero active sessions, zero lock files, zero accepted seconds, and does not alter master summary totals.
  - Predecessor records (`REAL-S01.final.json`, `REAL-S02.final.json`, `REAL-S11.final.json`) remain bit-for-bit immutable with unchanged SHA-256 cryptographic digests.
  - Aborted session IDs are permanently registered in `PROHIBITED_REUSE_SESSION_IDS` and cannot restart.
  - Replacement cannot replace a session whose outcome is not `ABORTED` (fail-closed check `PREDECESSOR_NOT_ABORTED`).
- **Date Control & Scheduling Invariants:**
  - Current calendar date Sunday, 8 November 2026 is recognized as an unmonitored non-working day.
  - The sole accepted working date recorded in the operator acceptance exercise is **2026-10-20** (Working Date 1, totaling 5,559.32 operating seconds across passed sessions `REAL-S07`, `REAL-S08`, `REAL-S09`). Aborted sessions `REAL-S01`, `REAL-S02`, and `REAL-S11` contributed 0 accepted seconds.
  - Acceptance operations resume on **Monday, 9 November 2026** (Working Date 2) with replacement sessions `REAL-S13` and `REAL-S12`.

### 34.2 Delivered Code and Test Artifacts

| Capability / Requirement | Technical Description | Source Module | Test Module / Artifact | Status |
|---|---|---|---|---|
| **Governed Replacement Mappings** | Registration of `REAL-S12` and `REAL-S13` in workflow and replacement mappings | `phase7/operator/constants.py` | `tests/phase7/test_operator_replacement_session.py` | **VERIFIED** |
| **Replacement Lineage Validation** | Recursive resolution and integrity validation for replacement hierarchies (`get_replacement_chain`, `validate_replacement_chain`) | `phase7/operator/constants.py`, `phase7/operator/__init__.py` | `tests/phase7/test_operator_replacement_session.py` | **VERIFIED** |
| **Permanent Prohibited Reuse Guard** | Permanent prohibition preventing reuse or re-creation of aborted sessions in real acceptance | `phase7/operator/constants.py`, `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_replacement_session.py` | **VERIFIED** |
| **Predecessor Aborted Status Check** | Fail-closed validation ensuring replacements only target sessions with outcome `ABORTED` | `phase7/operator/acceptance_runner.py` | `tests/phase7/test_operator_replacement_session.py` | **VERIFIED** |
| **Replacement Test Battery** | 25 comprehensive unit tests (12 new tests) covering all 20 replacement requirements and edge cases | N/A | `tests/phase7/test_operator_replacement_session.py` (25 tests) | **VERIFIED** |

### 34.3 Verification and Current Status
- Focused operator test suite: **80 of 80 passing** (`test_operator_app.py`, `test_operator_acceptance.py`, `test_operator_acceptance_lifecycle.py`, `test_operator_active_checkins.py`, `test_operator_replacement_session.py`).
- Focused operator & paper policy test suite: **135 of 135 passing** (80 operator + 55 paper policy).
- Complete repository test suite: **929 of 929 passing** (`pytest tests/phase7/ test_phase6_safeguards.py -q`).
- `pip check`: Clean (no broken requirements).
- `git diff --check`: Clean (zero whitespace errors).
- Milestone Status: **`SECOND_GENERATION_REPLACEMENT_GOVERNANCE_READY`**.
- Operating Mode: **`SYNTHETIC_AND_GOVERNED_FIXTURE_POLICY_LAB`**.
- Operator Acceptance Status: **`INTERNAL_OFFLINE_OPERATOR_ACCEPTANCE_IN_PROGRESS`**.
- Next Operating Date: **`Monday, 9 November 2026`**.
- Next Sessions: **`REAL-S13`**, **`REAL-S12`**.
- Milestone 5 Quarantine: Strictly **BLOCKED**.
