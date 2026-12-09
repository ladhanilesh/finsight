"""Exact and fuzzy duplicate payment detection."""
import re
import pandas as pd
from rapidfuzz import fuzz

STOP = {"pvt", "ltd", "private", "limited", "llp", "co", "company", "and", "the", "&", "works", "engg",
        "engineering", "services", "traders", "enterprises", "corporation", "corp", "inc"}


def norm_party(s):
    s = re.sub(r"[^a-z0-9 ]", "", str(s).lower().replace(".", ""))
    return " ".join(w for w in s.split() if w not in STOP)


def norm_inv(s):
    return re.sub(r"[^a-z0-9]", "", str(s).lower()).lstrip("0")


def exact(gl):
    g = gl[gl["invoice_no"].astype(str).str.len() > 0]
    key = ["party", "invoice_no", "amount"]
    d = g[g.duplicated(key, keep=False)].sort_values(key + ["posting_datetime"])
    if d.empty:
        return pd.DataFrame()
    d = d.assign(group=d.groupby(key).ngroup() + 1, match_type="Exact (same party, invoice, amount)", similarity=100)
    return d


def fuzzy(gl, name_threshold=80, inv_threshold=90, amount_tol_pct=0.5, window_days=90):
    """Pairs with near-identical amount, similar party name and similar invoice number."""
    g = gl.copy()
    g["_p"] = g["party"].map(norm_party)
    g["_i"] = g["invoice_no"].map(norm_inv)
    g["_bucket"] = (g["amount"] / 1000).round()  # blocking to keep it fast
    pairs = []
    for _, grp in g.groupby("_bucket"):
        if len(grp) < 2:
            continue
        recs = grp.to_dict("records")
        for i in range(len(recs)):
            for j in range(i + 1, len(recs)):
                a, b = recs[i], recs[j]
                if a["party"] == b["party"] and a["invoice_no"] == b["invoice_no"]:
                    continue  # exact duplicates reported separately
                if abs(a["amount"] - b["amount"]) > abs(a["amount"]) * amount_tol_pct / 100:
                    continue
                if abs((a["posting_datetime"] - b["posting_datetime"]).days) > window_days:
                    continue
                ns = fuzz.token_set_ratio(a["_p"], b["_p"]) if a["_p"] and b["_p"] else 0
                is_ = fuzz.ratio(a["_i"], b["_i"]) if a["_i"] and b["_i"] else 0
                if ns >= name_threshold and is_ >= inv_threshold:
                    pairs.append(dict(txn_a=a["txn_id"], date_a=a["posting_datetime"].date(), party_a=a["party"],
                                      invoice_a=a["invoice_no"], txn_b=b["txn_id"], date_b=b["posting_datetime"].date(),
                                      party_b=b["party"], invoice_b=b["invoice_no"], amount=a["amount"],
                                      account=a["account_name"], name_similarity=ns, invoice_similarity=is_,
                                      days_apart=abs((a["posting_datetime"] - b["posting_datetime"]).days)))
    return pd.DataFrame(pairs).sort_values("amount", ascending=False) if pairs else pd.DataFrame()


def summary(gl):
    ex = exact(gl)
    fz = fuzzy(gl)
    exact_amt = 0.0
    if not ex.empty:
        exact_amt = float(ex.groupby("group")["amount"].apply(lambda s: s.sum() - s.iloc[0]).sum())
    fuzzy_amt = float(fz["amount"].sum()) if not fz.empty else 0.0
    return dict(exact=ex, fuzzy=fz, exact_groups=0 if ex.empty else ex["group"].nunique(),
                fuzzy_pairs=len(fz), amount_at_risk=exact_amt + fuzzy_amt)
