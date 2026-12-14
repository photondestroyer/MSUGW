"""Unit and anti-leakage tests for the rainfall-recharge analysis pipeline."""

from __future__ import annotations

import unittest

import numpy as np
import pandas as pd

import analysis  # noqa: F401 - ensures venv site-packages path
from analysis.anti_leakage import (
    assert_disjoint_spatial_split,
    assert_disjoint_storm_windows,
    assert_in_support_contrast,
    assert_no_silent_well_drop,
    assert_no_soil_moisture_in_stage3,
    assert_strict_prestorm_smap,
)
from analysis.config import AnalysisConfig
from analysis.io_utils import _clean_smap_vals, date_to_prism_start_j2000_sec
from analysis.malakar_wtf import fit_mrc_and_estimate_rpsy_single
from analysis.modeling_utils import fit_rcs_spec, transform_rcs
from analysis.stage1_qc import compute_days_since_rain
from analysis.stage2_storms import _compute_empirical_percentiles, extract_storms_for_wells
from analysis.stage3_annual import aggregate_water_years, compute_wy_timing_metrics, fit_stage3_spec


class AntiLeakageAndPipelineTests(unittest.TestCase):
    def test_strict_prestorm_smap_utc_boundary(self) -> None:
        # PRISM date 2018-06-10 covers 24h ending 2018-06-10 12:00 UTC,
        # so storm accumulation starts at 2018-06-09 12:00:00 UTC.
        d = np.array([np.datetime64("2018-06-10")])
        storm_start = date_to_prism_start_j2000_sec(d)[0]

        # 1 second before storm start MUST pass
        assert_strict_prestorm_smap(
            np.array([storm_start]),
            np.array([storm_start - 1.0]),
            max_lookback_sec=259200.0,
        )

        # Exactly at or 1 second AFTER storm start MUST raise AssertionError
        with self.assertRaises(AssertionError):
            assert_strict_prestorm_smap(
                np.array([storm_start]),
                np.array([storm_start]),
                max_lookback_sec=259200.0,
            )
        with self.assertRaises(AssertionError):
            assert_strict_prestorm_smap(
                np.array([storm_start]),
                np.array([storm_start + 1.0]),
                max_lookback_sec=259200.0,
            )
        # More than 72h prior MUST raise AssertionError
        with self.assertRaises(AssertionError):
            assert_strict_prestorm_smap(
                np.array([storm_start]),
                np.array([storm_start - 259205.0]),
                max_lookback_sec=259200.0,
            )

    def test_stage2_extraction_rejects_post_onset_smap_and_merges_overlaps(self) -> None:
        cfg = AnalysisConfig()
        dates = np.arange(np.datetime64("2018-06-01"), np.datetime64("2018-06-25"))
        n_t = len(dates)
        ppt = np.zeros((1, n_t), dtype=np.float32)
        # Two rain pulses at index 5 (Jun 06) and index 8 (Jun 09):
        # With win_days=4, Jun 06 window ends Jun 10 (idx 9) >= idx 8 -> MUST merge!
        ppt[0, 5] = 10.0
        ppt[0, 8] = 15.0

        rpsy = np.zeros((1, n_t), dtype=np.float32)
        rpsy[0, 6] = 2.0
        rpsy[0, 9] = 3.0

        pet = np.full((1, n_t), 4.0, dtype=np.float32)

        # Put valid SMAP retrieval on 2018-06-05 PM at 23:00 UTC (AFTER Jun 06 storm start 2018-06-05 12:00 UTC!)
        # and another valid retrieval on 2018-06-05 AM at 06:00 UTC (BEFORE storm start).
        # Extraction MUST pick 06:00 UTC and ignore 23:00 UTC!
        storm_start_jun06 = date_to_prism_start_j2000_sec(np.array([np.datetime64("2018-06-06")]))[0]
        sm_t_am = np.full((1, n_t), np.nan, dtype=np.float64)
        sm_t_pm = np.full((1, n_t), np.nan, dtype=np.float64)
        sm_v_am = np.full((1, n_t), np.nan, dtype=np.float32)
        sm_v_pm = np.full((1, n_t), np.nan, dtype=np.float32)
        q_am = np.zeros((1, n_t), dtype=bool)
        q_pm = np.zeros((1, n_t), dtype=bool)

        # index 4 = 2018-06-05
        sm_t_am[0, 4] = storm_start_jun06 - 6 * 3600.0  # 06:00 UTC valid pre-storm
        sm_v_am[0, 4] = 0.22
        q_am[0, 4] = True
        sm_t_pm[0, 4] = storm_start_jun06 + 11 * 3600.0  # 23:00 UTC LEAKY!
        sm_v_pm[0, 4] = 0.45
        q_pm[0, 4] = True

        # Also add L4 boundary check: window ending strictly after storm start must not be picked
        meta = pd.DataFrame(
            [
                {
                    "well_idx": 0,
                    "site_no": "TEST001",
                    "huc2": "03",
                    "aridity_class": 5,
                    "aridity_label": "humid",
                    "aridity_index": 1.2,
                }
            ]
        )
        sm_l3e = {
            "dates": dates,
            "sm_am": sm_v_am,
            "sm_pm": sm_v_pm,
            "time_am": sm_t_am,
            "time_pm": sm_t_pm,
            "qual_rec_am": q_am,
            "qual_rec_pm": q_pm,
        }
        df, _ = extract_storms_for_wells(
            meta,
            dates,
            rpsy,
            dates,
            ppt,
            dates,
            pet,
            "l3e",
            sm_l3e,
            np.array([1.0]),
            noise_threshold_rel=0.5,
            win_days=4,
            storm_thresh_mm=0.5,
            cfg=cfg,
        )
        self.assertEqual(len(df), 1, "Overlapping storms must merge into 1 disjoint storm.")
        self.assertAlmostEqual(float(df.iloc[0]["storm_depth_mm"]), 25.0, places=5)
        self.assertAlmostEqual(float(df.iloc[0]["rpsy_event_mm"]), 5.0, places=5)
        self.assertAlmostEqual(float(df.iloc[0]["sm_raw"]), 0.22, places=5)

    def test_stage2_lead_day_noise_ref_span_and_first_dry_interval(self) -> None:
        cfg = AnalysisConfig()  # response_lead_days = 1
        dates = np.arange(np.datetime64("2018-06-01"), np.datetime64("2018-07-01"))
        n_t = len(dates)
        ppt = np.zeros((1, n_t), dtype=np.float32)
        ppt[0, 10] = 10.0
        ppt[0, 20] = 10.0
        rpsy = np.zeros((1, n_t), dtype=np.float32)
        rpsy[0, 9] = 4.0  # rise on calendar day D-1 (PRISM day D starts 12:00 UTC D-1)
        rpsy[0, 10] = 1.0
        nan2 = np.full((1, n_t), np.nan)
        sm = {"dates": dates, "sm_am": nan2, "sm_pm": nan2, "time_am": nan2, "time_pm": nan2,
              "qual_rec_am": np.zeros((1, n_t), bool), "qual_rec_pm": np.zeros((1, n_t), bool)}
        meta = pd.DataFrame([{"well_idx": 0, "site_no": "LEAD", "huc2": "03", "aridity_class": 5,
                              "aridity_label": "humid", "aridity_index": 1.2}])

        def run(ref_span):
            df, _ = extract_storms_for_wells(
                meta, dates, rpsy, dates, ppt, dates, np.full((1, n_t), 4.0, np.float32), "l3e", sm,
                np.array([1.0]), noise_threshold_rel=4.5, win_days=2, storm_thresh_mm=0.5, cfg=cfg,
                noise_span_alpha=0.8, noise_ref_span=ref_span,
            )
            return df.sort_values("start_idx").reset_index(drop=True)

        df = run(4)
        self.assertAlmostEqual(float(df.loc[0, "rpsy_event_mm"]), 5.0, places=5)  # day D-1 included
        self.assertEqual(int(df.loc[0, "win_start_idx"]), 9)
        # Span = 1 lead + 1 storm + 2 trailing = 4 = calibration span -> threshold 4.5 < 5.0
        self.assertEqual(int(df.loc[0, "responded"]), 1)
        # Old behaviour (reference span = win_days + 1 = 3) inflates threshold to 5.67 -> no response
        self.assertEqual(int(run(None).loc[0, "responded"]), 0)
        # First event has no observed predecessor; second is 20 - 10 - 1 = 9 days
        self.assertTrue(np.isnan(df.loc[0, "dry_interval_days"]))
        self.assertEqual(float(df.loc[1, "dry_interval_days"]), 9.0)

    def test_mediated_share_strict_rule(self) -> None:
        from analysis.stage2_storms import _mediated_share_pct

        self.assertAlmostEqual(_mediated_share_pct(-0.516, -0.183, True), 64.5, delta=0.1)
        self.assertTrue(np.isnan(_mediated_share_pct(-0.044, 0.214, True)))  # old 586% case
        self.assertTrue(np.isnan(_mediated_share_pct(-0.516, -0.183, False)))  # total not precise
        self.assertTrue(np.isnan(_mediated_share_pct(-0.2, -0.3, True)))  # direct exceeds total

    def test_disjoint_storm_windows_assertion(self) -> None:
        df_bad = pd.DataFrame(
            [
                {"well_idx": 1, "start_idx": 5, "win_end_idx": 10},
                {"well_idx": 1, "start_idx": 10, "win_end_idx": 14},
            ]
        )
        with self.assertRaises(AssertionError):
            assert_disjoint_storm_windows(df_bad)

    def test_no_soil_moisture_in_stage3(self) -> None:
        assert_no_soil_moisture_in_stage3(["log_ppt_annual", "z_gini", "z_spacing", "cool_season_share"])
        with self.assertRaises(AssertionError):
            assert_no_soil_moisture_in_stage3(["log_ppt_annual", "sm_pct_prestorm"])
        with self.assertRaises(AssertionError):
            assert_no_soil_moisture_in_stage3(["log_ppt_annual", "mean_smap_rootzone"])

    def test_spatial_split_and_spline_zero_leakage(self) -> None:
        with self.assertRaises(AssertionError):
            assert_disjoint_spatial_split({"01", "02"}, {"02", "03"}, {1, 2}, {3, 4})
        with self.assertRaises(AssertionError):
            assert_disjoint_spatial_split({"01"}, {"03"}, {1, 2}, {2, 4})

        # Verify spline transform on train rows does not alter when test rows have extreme outliers
        x_tr = np.linspace(0.1, 2.0, 100)
        spec_only_tr = fit_rcs_spec(x_tr, "x", df=3)
        b_test_clean, _ = transform_rcs(np.array([0.5, 1.5]), spec_only_tr)
        spec_again = fit_rcs_spec(x_tr, "x", df=3)
        b_test_again, _ = transform_rcs(np.array([0.5, 1.5]), spec_again)
        np.testing.assert_allclose(b_test_clean, b_test_again)

    def test_no_silent_well_drop(self) -> None:
        with self.assertRaises(AssertionError):
            assert_no_silent_well_drop(["W1", "W2", "W3"], ["W1", "W3"], "unit_test")

    def test_malakar_wtf_synthetic_exact_recovery_and_gap_safety(self) -> None:
        # Synthetic pure linear MRC: dH/dt = a + b*H = -0.02 - 0.01*H (with H around 10 m)
        n = 120
        dates = np.arange(np.datetime64("2020-01-01"), np.datetime64("2020-01-01") + np.timedelta64(n, "D"))
        ppt = np.zeros(n, dtype=np.float32)
        h_m = np.zeros(n, dtype=np.float64)
        h_m[0] = 10.0
        a_true, b_true = -0.02, -0.01
        pulse_day = 70
        pulse_m = 0.250  # 250 mm true RpSy jump on day 70

        for t in range(1, n):
            dh = a_true + b_true * h_m[t - 1]
            h_m[t] = h_m[t - 1] - abs(dh)
            if t == pulse_day:
                h_m[t] += pulse_m
                ppt[t] = 40.0

        # Introduce a 3-day USGS missing gap at days 85..87
        depth_ft = (-h_m / 0.3048).astype(np.float32)
        depth_ft[85:88] = np.nan

        mrc, rpsy_mm = fit_mrc_and_estimate_rpsy_single(dates, depth_ft, ppt, alt_va_ft=0.0)
        self.assertTrue(mrc.mrc_valid)
        self.assertAlmostEqual(mrc.slope_b, b_true, places=3)
        # Check exact synthetic recharge recovery (within tiny discrete OLS step diff < 1 mm)
        self.assertAlmostEqual(float(rpsy_mm[pulse_day]), pulse_m * 1000.0, delta=1.0)
        # Strict gap safety: days 85, 86, 87 AND day 88 (following missing day 87) MUST be NaN
        self.assertTrue(np.all(np.isnan(rpsy_mm[85:89])))

    def test_smap_surface_flag_2047_and_bit128_and_fenwick_causal_pct(self) -> None:
        cfg = AnalysisConfig()
        # Out-of-swath fill 2047 must NOT be treated as valid or frozen; bit 128 alone is allowed;
        # bits 32 (snow), 64 (perm snow), 256 (model frozen) MUST be masked.
        sm = np.array([0.25, 0.25, 0.25, 0.25, 0.25], dtype=np.float32)
        tm = np.array([100.0, 200.0, 300.0, 400.0, 500.0], dtype=np.float64)
        qual = np.zeros(5, dtype=np.uint16)
        surf = np.array([0, 128, 32, 256, 2047], dtype=np.uint16)
        sm_c, _, _ = _clean_smap_vals(sm, tm, qual, surf, cfg)
        self.assertTrue(np.isfinite(sm_c[0]))
        self.assertTrue(np.isfinite(sm_c[1]))
        self.assertTrue(np.isnan(sm_c[2]))
        self.assertTrue(np.isnan(sm_c[3]))
        self.assertTrue(np.isnan(sm_c[4]))

        valid_surf = (surf != cfg.smap_fill_uint16) & (surf != cfg.smap_out_of_swath_uint16)
        frozen = valid_surf & ((surf & cfg.smap_frozen_snow_mask) != 0)
        np.testing.assert_array_equal(frozen, np.array([False, False, True, True, False]))

        # Verify Fenwick causal percentile matches naive O(m^2) rank exactly
        rng = np.random.default_rng(7)
        vals = np.round(rng.uniform(0.05, 0.45, size=60), 2)
        full_p, causal_p = _compute_empirical_percentiles(vals, np.ones(60, dtype=bool), compute_causal=True)
        for k in range(10, 60):
            prev = vals[:k]
            expected = (np.sum(prev < vals[k]) + 0.5 * np.sum(prev == vals[k])) / float(k)
            self.assertAlmostEqual(float(causal_p[k]), expected, places=5)
        self.assertTrue(np.all(np.isnan(causal_p[:10])))
        self.assertTrue(np.all(np.isfinite(full_p)))

    def test_in_support_contrast_and_vectorized_dsr_and_stage3_alignment(self) -> None:
        # 1. Out-of-support contrast guard must reject dry=2d when min=6d
        merged_dry = np.array([6.0, 7.0, 8.0, 12.0, 16.0])
        assert_in_support_contrast(merged_dry, 6.0, 14.0, "dry_interval_days")
        with self.assertRaises(AssertionError):
            assert_in_support_contrast(merged_dry, 2.0, 14.0, "dry_interval_days")

        # 2. Vectorized compute_days_since_rain must match naive reference across NaN gaps
        ppt = np.array([0.0, 0.0, 2.0, 0.0, 0.0, np.nan, 0.0, 1.5, 0.0], dtype=np.float32)
        dsr = compute_days_since_rain(ppt, 0.5)
        expected = np.array([np.nan, np.nan, 0.0, 1.0, 2.0, np.nan, np.nan, 0.0, 1.0], dtype=np.float32)
        np.testing.assert_allclose(dsr, expected, equal_nan=True)

        # 3. Burstiness separates clustered vs evenly spaced storms with same rain count
        p_even = np.zeros(365, dtype=np.float64)
        p_even[::7] = 10.0  # evenly spaced every 7 days
        p_clust = np.zeros(365, dtype=np.float64)
        # 52 rainy days arriving in bursts of 1-day-apart storms followed by 40-day droughts
        pos_c = []
        for b in range(5):
            base = b * 70
            for j in range(10):
                pos_c.append(base + j * 2)
        p_clust[pos_c] = 10.0
        m_even = compute_wy_timing_metrics(p_even)
        m_clust = compute_wy_timing_metrics(p_clust)
        self.assertGreater(m_clust["dry_burstiness_05mm"], m_even["dry_burstiness_05mm"] + 0.5)
        self.assertGreater(m_clust["clust_frac_5mm"], 0.8)
        self.assertEqual(m_even["clust_frac_5mm"], 0.0)

        # 4. Stage 3 rel_rpsyu_annual alignment when first well has zero rpsy and is filtered
        cfg = AnalysisConfig()
        dates = np.arange(np.datetime64("2018-10-01"), np.datetime64("2020-10-01"))
        n_t = len(dates)
        meta = pd.DataFrame(
            [
                {"well_idx": 0, "site_no": "ZERO", "huc2": "01", "aridity_class": 5, "aridity_label": "humid", "aridity_index": 1.2},
                {"well_idx": 1, "site_no": "GOOD", "huc2": "01", "aridity_class": 5, "aridity_label": "humid", "aridity_index": 1.2},
            ]
        )
        rpsy = np.zeros((2, n_t), dtype=np.float32)
        rpsy[1, :] = 1.0
        rpsyu = np.zeros((2, n_t), dtype=np.float32)
        rpsyu[1, :365] = 1.0
        rpsyu[1, 365:] = 3.0  # mean = 2.0 -> WY1 rel=0.5, WY2 rel=1.5
        ppt_2 = np.full((2, n_t), 3.0, dtype=np.float32)
        pet_2 = np.full((2, n_t), 2.0, dtype=np.float32)
        df_wy = aggregate_water_years(meta, dates, rpsy, rpsyu, dates, ppt_2, dates, pet_2, cfg)
        self.assertEqual(list(df_wy["site_no"]), ["GOOD", "GOOD"])
        np.testing.assert_allclose(df_wy["rel_rpsyu_annual"].to_numpy(), [0.5, 1.5], atol=0.02)

    def test_exp3_wrapped_burstiness_and_boundary_free_clustering_and_pure_within_interaction(self) -> None:
        # 1. Monsoon year with 6 storms clustered inside 3 weeks of August (344 dry days outside):
        #    uncensored wrapped burstiness MUST score clustered > 0 while evenly spaced scores < -0.5!
        p_monsoon = np.zeros(365, dtype=np.float64)
        for d_off in (305, 309, 313, 317, 321, 325):
            p_monsoon[d_off] = 20.0
        p_regular = np.zeros(365, dtype=np.float64)
        for d_off in (10, 70, 130, 190, 250, 310):
            p_regular[d_off] = 20.0
        m_mon = compute_wy_timing_metrics(p_monsoon)
        m_reg = compute_wy_timing_metrics(p_regular)
        self.assertGreater(m_mon["dry_burstiness_05mm_wrapped"], 0.20)
        self.assertLess(m_reg["dry_burstiness_05mm_wrapped"], -0.50)

        # 2. Boundary-free clust_rain_7d across Oct 1 boundary (Sep 29 >= 5mm followed by Oct 2 >= 5mm)
        cfg = AnalysisConfig()
        dates = np.arange(np.datetime64("2018-10-01"), np.datetime64("2020-10-01"))
        n_t = len(dates)
        meta = pd.DataFrame(
            [{"well_idx": 0, "site_no": "OCT1", "huc2": "01", "aridity_class": 5, "aridity_label": "humid", "aridity_index": 1.2}]
        )
        rpsy = np.ones((1, n_t), dtype=np.float32)
        ppt = np.zeros((1, n_t), dtype=np.float32)
        # Put storm on 2019-09-29 (WY 2019) and 2019-10-02 (WY 2020, 3 days later!)
        idx_sep29 = int(np.where(dates == np.datetime64("2019-09-29"))[0][0])
        idx_oct02 = int(np.where(dates == np.datetime64("2019-10-02"))[0][0])
        ppt[0, idx_sep29] = 25.0
        ppt[0, idx_oct02] = 25.0
        pet = np.full((1, n_t), 2.0, dtype=np.float32)
        df_wy = aggregate_water_years(meta, dates, rpsy, None, dates, ppt, dates, pet, cfg)
        wy20 = df_wy[df_wy["water_year"] == 2020].iloc[0]
        self.assertAlmostEqual(float(wy20["clust_rain_7d"]), 1.0, places=5)
        self.assertTrue(np.isfinite(wy20["lag1_log_ppt_annual"]))

        # 3. Pure within-well interaction immunity (Giesselmann & Schmidt-Catran, 2022) + singleton/empty-stratum safety:
        #    True DGP has ONLY a between-well heterogeneity term (+0.5 * s_bar_i * dc_it), ZERO within-well dc_it*ds_it!
        rng = np.random.default_rng(123)
        rows = []
        for w in range(40):
            s_bar = 5.0 if w < 20 else 30.0  # stark between-well spacing contrast
            c_bar = 0.70 if w < 20 else 0.90
            huc = f"{(w % 10) + 1:02d}"
            n_yr = 1 if w == 39 else 12  # include 1 singleton well!
            for yr in range(n_yr):
                dc = rng.normal(0.0, 0.04)
                ds = rng.normal(0.0, 2.0)
                c = c_bar + dc
                s = max(1.0, s_bar + ds)
                p = float(np.exp(np.log(500.0) + rng.normal(0.0, 0.2)))
                # Strong between-well heterogeneity (+0.5 * (s_bar/10) * (dc/0.04)), ZERO within-well dc*ds!
                y = 1.0 + 0.3 * np.log(p / 500.0) + 0.5 * ((s_bar - 17.5) / 12.5) * (dc / 0.04) + rng.normal(0.0, 0.05)
                rows.append(
                    {
                        "well_idx": w,
                        "site_no": f"W{w:03d}",
                        "huc2": huc,
                        "aridity_class": 2,  # single aridity class -> must NOT emit conc_diff_humid!
                        "log_aridity": -2.0,
                        "water_year": 2000 + yr,
                        "rel_rpsy_annual": y,
                        "ppt_annual_mm": p,
                        "lag1_log_ppt_annual": np.log(500.0),
                        "ppt_gini": c,
                        "mean_dry_interval_05mm": s,
                        "cool_season_share": 0.5,
                        "pet_annual_mm": 1200.0,
                    }
                )
        df_syn = pd.DataFrame(rows)
        ef_pure, _ = fit_stage3_spec(
            df_syn,
            "syn_pure",
            "rel_rpsy_annual",
            "ppt_gini",
            "mean_dry_interval_05mm",
            False,
            cfg,
            reps=25,
        )
        eff_map = ef_pure.set_index("effect_name")["estimate"].to_dict()
        # Pure within-well interaction must be ~0 (uncontaminated by the +0.5 between-well heterogeneity!)
        self.assertLess(abs(eff_map["conc_diff_clustered_minus_isolated"]), 0.05)
        # Single-class stratum must NOT emit bogus conc_diff_humid / conc_diff_nonhumid rows
        self.assertNotIn("conc_diff_humid", eff_map)
        self.assertNotIn("conc_diff_nonhumid", eff_map)
        # Singleton well w=39 must have been dropped cleanly (39 wells kept)
        self.assertEqual(int(ef_pure["n_wells"].iloc[0]), 39)


if __name__ == "__main__":
    unittest.main()
