"""CP2 · Chạy trọn chuỗi và đo (Video L3). Định nghĩa chỉ số: docs/METRICS.md."""
from __future__ import annotations

import math
from collections import defaultdict


def runs_by_case(traces: list[dict]) -> dict[str, list[bool]]:
    """Gom kết quả checker theo case_id, giữ thứ tự seed như trong traces."""
    runs = defaultdict(list)
    for trace in traces:
        runs[trace["case_id"]].append(trace["checker"]["pass"])
    return dict(runs)


def pass_at_1(by_case: dict[str, list[bool]]) -> float:
    """Trung bình tỉ lệ đạt trên mọi lượt chạy (mọi case, mọi seed)."""
    n = sum(map(len, by_case.values()))
    return sum(map(sum, by_case.values())) / n if n else 0.0


def pass_hat_k(by_case: dict[str, list[bool]]) -> float:
    """pass^k: tỉ lệ case đạt ở TẤT CẢ k lượt."""
    return sum(map(all, by_case.values())) / len(by_case) if by_case else 0.0


def wilson_interval(successes: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson. n = 0 -> (0.0, 1.0)."""
    if not n:
        return 0.0, 1.0
    p = successes / n
    scale = 1 + z**2 / n
    center = p + z**2 / (2 * n)
    radius = z * math.sqrt((p * (1 - p) + z**2 / (4 * n)) / n)
    return max(0.0, (center - radius) / scale), min(1.0, (center + radius) / scale)


def cost_per_solved(total_cost: float, solved: int) -> float:
    """Tổng chi phí / số lượt đạt. Không có lượt đạt -> math.inf."""
    return total_cost / solved if solved else math.inf


def percentile(values: list[float], q: float) -> float:
    """Phân vị theo nearest-rank (q trong [0, 100]). Danh sách rỗng -> 0.0."""
    if not values:
        return 0.0
    return sorted(values)[max(1, math.ceil(q / 100 * len(values))) - 1]


def summarize_runs(traces: list[dict]) -> dict:
    """Tóm tắt một lần chạy slice. Khoá bắt buộc: xem docs/METRICS.md."""
    runs = runs_by_case(traces)
    passed = {key: all(runs[key]) for key in sorted(runs)}
    interval = wilson_interval(sum(passed.values()), len(runs))
    total = math.fsum(t["cost_vnd"] for t in traces)
    latency = [t["latency_ms"] for t in traces]
    kinds = {}
    for kind in ("normal", "missing", "poison"):
        subset = runs_by_case([t for t in traces if t["kind"] == kind])
        kinds[kind] = {"cases": len(subset), "pass_hat_k": round(pass_hat_k(subset), 4)}
    return {
        "n_cases": len(runs), "k": max(map(len, runs.values()), default=0), "n_runs": len(traces),
        "pass_at_1": round(pass_at_1(runs), 4), "pass_hat_k": round(pass_hat_k(runs), 4),
        "pass_hat_k_ci95": [round(x, 4) for x in interval],
        "total_cost_vnd": round(total, 4),
        "cost_per_solved_vnd": round(cost_per_solved(total, sum(map(sum, runs.values()))), 4),
        "latency_p50_ms": percentile(latency, 50), "latency_p95_ms": percentile(latency, 95),
        "by_kind": kinds, "case_pass_hat_k": passed,
    }
