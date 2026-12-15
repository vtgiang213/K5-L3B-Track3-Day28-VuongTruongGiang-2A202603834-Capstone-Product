"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    table = dict(both_pass=0, both_fail=0, fixed=0, broken=0)
    for case in before.keys() & after.keys():
        if before[case]:
            key = "both_pass" if after[case] else "broken"
        else:
            key = "fixed" if after[case] else "both_fail"
        table[key] += 1
    return table


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    tail = sum(comb(n, i) for i in range(min(fixed, broken) + 1))
    return min(1.0, 2 * tail / 2**n)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    return bool(frozen_sha.strip()) and sha_before.strip() == sha_after.strip() == frozen_sha.strip()


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    old, new = before["case_pass_hat_k"], after["case_pass_hat_k"]
    table = paired_table(old, new)
    p = mcnemar_exact_p(table["fixed"], table["broken"])
    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": table, "mcnemar_p": p if p < 1e-6 else round(p, 6),
        "delta_cost_per_solved_vnd": round(after["cost_per_solved_vnd"] - before["cost_per_solved_vnd"], 4),
        "delta_pass_hat_k": round(after["pass_hat_k"] - before["pass_hat_k"], 4),
        "regressed_cases": sorted(c for c in old.keys() & new.keys() if old[c] and not new[c]),
    }
