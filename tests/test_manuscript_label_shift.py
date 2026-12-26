"""The E11-LS paper figures refuse tables that do not show what the paper says."""

import json

import numpy as np
import pandas as pd
import pytest

from kelvins_conformal import manuscript_label_shift as M
from kelvins_conformal.config import load_config


def _matrix(weighted_hi_cqr_upper: float) -> pd.DataFrame:
    rows = []
    for fam in ("split conformal", "CQR"):
        for sided in ("two", "upper"):
            hi = weighted_hi_cqr_upper if (fam, sided) == ("CQR", "upper") else 0.91
            rows.append({"family": fam, "sided": sided, "nominal": 0.9, "naive_coverage": 0.85, "naive_lo": 0.84,
                         "naive_hi": 0.86, "weighted_coverage": hi - 0.01, "weighted_lo": hi - 0.02, "weighted_hi": hi,
                         "verdict": "RESTORED"})
    return pd.DataFrame(rows)


def test_matrix_figure_builds_and_records_its_source(tmp_path):
    _matrix(0.91).to_csv(tmp_path / "e11ls_e17_coverage_restoration_matrix.csv")
    b = M.Figures(load_config(None), tmp_path, tmp_path / "out")
    M.f11(b)
    assert (tmp_path / "out" / "F11_restoration_matrix.pdf").stat().st_size > 0
    digest = b.sources["F11_restoration_matrix"]["e11ls_e17_coverage_restoration_matrix.csv"]
    assert len(digest) == 64 and json.dumps(b.sources)


def test_matrix_figure_refuses_a_cell_that_is_not_restored(tmp_path):
    _matrix(0.89).to_csv(tmp_path / "e11ls_e17_coverage_restoration_matrix.csv")
    with pytest.raises(ValueError, match="CQR/upper restored"):
        M.f11(M.Figures(load_config(None), tmp_path, tmp_path / "out"))


def test_the_label_shift_bound_is_strictly_increasing():
    """Corollary 1 of the paper: the two-branch bound keeps the order and the ties of the point prediction."""
    p = np.sort(np.random.default_rng(0).uniform(-30, 0, 5000))
    for q_high, q_low in ((8.4, 7.9), (1.1, 1.1), (0.4, -0.3)):
        u = np.where(p + q_high >= -6, p + q_high, p + q_low)
        assert (np.diff(u) > 0).all()
