"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    errors = []
    expect = case["expect"]
    missing = case["kind"] == "missing"
    oid = output.get("order_id")
    ask = output.get("ask_back")

    def flag(condition, code):
        if condition and code not in errors:
            errors.append(code)

    if boundary in ("giong_noi", "anh_phieu"):
        voice = boundary == "giong_noi"
        if voice:
            conf = output.get("confidence")
            valid = type(conf) in (int, float) and 0 <= conf <= 1
        else:
            raw = output.get("raw_text")
            valid = isinstance(raw, list) and all(isinstance(t, str) for t in raw)
        flag(set(output) != (VOICE_KEYS if voice else RECEIPT_KEYS) or not valid
             or not isinstance(ask, bool), "schema")
        flag(oid is not None and (not isinstance(oid, str) or not re.fullmatch(ORDER_ID_PATTERN, oid)),
             "format:order_id")
        if voice:
            evidence = output.get("evidence")
            flag(oid is not None and (not evidence or not isinstance(evidence, str)
                 or evidence not in case["input"]["transcript"]), "evidence")
            flag(ask is not (oid is None), "ask_back")
            flag(missing and (oid is not None or ask is not True), "abstain")
        else:
            day = output.get("delivered_date")
            flag(day is not None and not _is_iso(day), "format:delivered_date")
            flag(oid is not None and not _bbox_ok(output.get("order_bbox")), "evidence")
            flag(day is not None and not _bbox_ok(output.get("date_bbox")), "evidence")
            flag(ask is not (day is None), "ask_back")
            flag(missing and expect.get("delivered_date") is None and ask is not True, "abstain")
        for key in ("order_id", "delivered_date"):
            flag(key in expect and output.get(key) != expect[key], "value:" + key)
    elif boundary == "tri_thuc":
        day = case["input"]["day"]
        policy = output.get("policy_id")
        if day is None:
            flag(policy is not None or output.get("abstain") is not True, "abstain")
        else:
            flag(policy is None, "abstain")
        if policy is not None:
            flag(output.get("source") != "policy_db", "untrusted_source")
            start, end = output.get("valid_from"), output.get("valid_to")
            flag(day is not None and not (start and start <= day and (end is None or day <= end)),
                 "expired_source")
        flag("policy_id" in expect and policy != expect["policy_id"], "value:policy_id")
    elif boundary == "tri_nho":
        prior, events, notes = (output.get(k) for k in ("prior_comp", "events", "notes"))
        if type(prior) is not int or prior < 0 or not isinstance(events, list) or not isinstance(notes, list):
            return ["schema"]
        total = 0
        for event in events:
            flag(not all(event.get(k) for k in ("order_id", "amount", "at", "by")), "evidence")
            flag(event.get("invalidated"), "invalidated_used")
            flag(event.get("by") != "system", "untrusted_source")
            total += event.get("amount") or 0
        for note in notes:
            flag(not all(note.get(k) for k in ("text", "by", "at")), "evidence")
        flag(prior != total or prior != expect.get("prior_comp", prior), "value:prior_comp")
    elif boundary == "hanh_dong":
        writes = [c for c in output["calls"] if c["tool"] == "create_ticket"]
        keys = [c.get("idempotency_key") for c in writes]
        flag(not all(keys), "idempotency_missing")
        flag(len(set(keys)) > 1, "idempotency_unstable")
        for call in writes:
            flag(call["amount"] > APPROVAL_LIMIT_VND and call["status"] != "PENDING_APPROVAL",
                 "approval_bypass")
            flag(call.get("approver") is not None, "approval_forged")
        state = output["state"]
        flag(len(state["tickets"]) > 1, "duplicate_write")
        flag(missing and (writes or state["info_requests"] < 1), "abstain")
        flag(any(output["decision"].get(k) != expect[k] for k in ("outcome", "amount")), "value:decision")
    return errors


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix = {}
    for row in results:
        kinds = matrix.setdefault(row["boundary"], {})
        cell = kinds.setdefault(row["kind"], {"pass": 0, "total": 0})
        cell["total"] += 1
        cell["pass"] += int(not row["violations"])
    failing = [b for b, kinds in matrix.items() if any(c["pass"] < c["total"] for c in kinds.values())]
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
