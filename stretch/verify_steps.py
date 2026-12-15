"""Chạy python -m stretch.verify_steps từ thư mục gốc. Không ghi vào results/."""
from pathlib import Path

from logix.gen import load_slice
from logix.harness import load_parts, run_slice
from starter.attribution import failure_table, tag_failure
from starter.compare import mcnemar_exact_p, paired_table
from starter.full_chain import summarize_runs
from stretch import decide_before_st2


def main():
    pack = load_slice(Path(__file__).resolve().parents[1] / "data/my_slice")
    parts = load_parts("baseline.product_v0")
    final = load_parts("product")
    steps = [
        ("v0", {}),
        ("B5", {"receipt": final["receipt"]}),
        ("B3", {"knowledge": final["knowledge"]}),
        ("B1", {"voice": final["voice"]}),
        ("B4", {"act": final["act"]}),
        ("B2", {"decide": decide_before_st2}),
        ("memory", {"memory": final["memory"]}),
        ("ST2", {"decide": final["decide"]}),
    ]
    previous = None
    for name, changes in steps:
        parts.update(changes)
        traces = run_slice(pack, parts)
        stats = summarize_runs(traces)
        passed = stats["case_pass_hat_k"]
        print(name, sum(passed.values()), "/", len(passed), failure_table(traces))
        case = next(t for t in traces if t["case_id"] == "C-030" and t["seed"] == 33)
        print("  C-030 s33:", tag_failure(case), "VND/solved:", stats["cost_per_solved_vnd"])
        if previous is not None:
            pairs = paired_table(previous, passed)
            print(" ", pairs, "p =", mcnemar_exact_p(pairs["fixed"], pairs["broken"]))
        previous = passed


if __name__ == "__main__":
    main()
