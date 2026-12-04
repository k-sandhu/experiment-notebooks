
"""Generate frozen QoE scenarios from the pinned Halcyon emulator roster."""

import argparse
import json
from datetime import UTC, date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = "75fa6a9ca95fae0285e14f900199f6f992d5258c"
TIERS = ("easy", "medium", "difficult")
CLOSE = "2026-09"
QUESTIONS = {
    "earnings": "What was reported EBITDA for the 12 months through September 2026?",
    "cutoff": "What signed change to LTM EBITDA corrects advance invoice I-ADV? Give a decrease as negative and no error as zero.",
    "renewal": "At September 30, what monthly fee is contractually committed for October by the customer on I-ADV?",
    "concentration": "How much September booked revenue came from the largest economic customer group?",
    "delivery": "What was PROJ-9 September contribution after its direct payroll and contractor costs?",
    "addback": "How much of the seller's legal-cost add-back is supported under the deal policy?",
    "cash": "How much of payout PAY-9 remains unexplained after matching bank settlement through October 3? Give expected net less matched deposits.",
    "working_capital": "What is September closing operating working capital under the deal policy? Apply its related-party treatment.",
    "debt_like": "How much employee transaction bonus should be treated as debt-like at September close?",
    "collectability": "How much of WATCH-9 remained uncollected by November 29? If receipts coverage cannot resolve this, request follow-up."
}
POLICY = (
    "All amounts USD except processor amounts given in cents. Earn retainers evenly by service month and fixed fees at written acceptance. "
    "Reported EBITDA equals sales less payroll, contractors, overhead and legal expense. "
    "Add back documented transaction-specific legal work. Operating and compliance costs stay in earnings. "
    "Operating working capital is trade AR (excluding related-party receivables) plus unbilled work and prepaids, "
    "less trade AP, operating accruals and booked deferred revenue. Use balances as booked for this question. "
    "Cash, loans and transaction bonuses are excluded from working capital. Treat signed, triggered, unpaid transaction bonuses "
    "as debt-like. Expected card payout equals charges less fees and refunds."
)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def emulator_roster():
    from emulators.world.generator import build_world

    anchor = datetime(2026, 10, 16, tzinfo=UTC)
    world = build_world("emulators", anchor)
    return {"commit": COMMIT, "seed": "emulators", "anchor": anchor.date().isoformat(),
            "organization": world.org.name,
            "customers": [{"id": c.id, "name": c.name, "legal_name": c.legal_name, "terms_days": c.payment_terms_days}
                          for c in [x for x in world.clients if x.status == "Active"][:8]]}


def make_case(profile, roster):
    tier = TIERS.index(profile)
    docs, tables, gold = {"POLICY": POLICY}, {}, {}

    def table(source, fields, rows):
        tables[source] = {"fields": fields.split(), "rows": rows}

    def score(key, value, evidence, status="answered"):
        gold[key] = {"status": status, "value": value, "evidence": evidence.split()}

    customers = roster["customers"]
    ids = [c["id"] for c in customers]
    assert len(ids) == 8
    aliases = ["legacy-41", "crm-907", "west-12", *ids[3:]] if tier == 2 else ids
    parents = ids.copy()
    if tier:
        parents[2] = ids[1]
    table("CRM", "billing_id customer_id parent_id legal_name", [
        [alias, uid, parent, client["legal_name"]]
        for alias, uid, parent, client in zip(aliases, ids, parents, customers, strict=True)
    ])
    docs["C-BASE"] = (
        f"Engagement letter for {customers[0]['legal_name']} ({ids[0]}), e-signed by both parties on August 20. "
        "Invoice I-ADV bills USD 120,000 on September 1 for services from September 2026 through August 2027, "
        "at USD 10,000 per service month."
    )
    docs["C-PROJ"] = (
        f"Signed order PROJ-9 for {customers[3]['legal_name']}, fixed fee USD 36,000, "
        "with one acceptance milestone. The customer signed acceptance September 24."
    )
    booked, earned, october = [(120000, 10000, 10000), (10000, 10000, 0), (120000, 7500, 13500)][tier]
    renewal_refs, cutoff_refs = "C-BASE", "C-BASE INVOICES"
    if tier == 1:
        docs["C-TERM"] = ("Termination executed September 21. C-BASE ends September 30. "
                         "September fees remain payable. Refund the unused advance October 15. "
                         "CRM still shows the former renewal estimate.")
        renewal_refs += " C-TERM"
    if tier == 2:
        docs["C-DRAFT"] = ("Unsigned proposal circulated September 26 for C-BASE. "
                          "Draft fee USD 18,000 monthly from September. Procurement requested revisions.")
        docs["C-SEP"] = ("Signed A-2 on September 17 for legacy-41 under C-BASE. Apply USD 2,500 credit "
                        "against September service only. Credit the advance and keep remaining cash on account.")
        docs["C-OCT"] = ("Replacement schedule A-3 signed September 29 for C-BASE. Keep September scope "
                        "and A-2 credits. New monthly fee USD 13,500 from October 1 for weekend coverage. "
                        "Legacy billing tenant legacy-41 moves to a new portal in October.")
        renewal_refs += " C-OCT"
        cutoff_refs += " C-SEP"

    months = [date(2023 + (i + 9) // 12, (i + 9) % 12 + 1, 1).isoformat()[:7] for i in range(36)]
    pnl, ledger, invoices = [], [], []
    deal_legal, operating_legal = [(18000, 0), (14000, 8000), (12500, 17500)][tier]
    for index, month in enumerate(months):
        sales = 0
        for customer, alias in enumerate(aliases):
            invoice_id = f"I{index + 1:02}-{customer + 1}"
            amount = 43500 - 3550 * customer + (index * (customer % 3 + 1) * 45) % 3000 + 800 * (index // 12)
            if customer in (1, 2):
                amount += 4500 * tier
            if tier == 2 and index >= 29:
                amount += (customer % 3 - 1) * (index - 28) * 2000
            if month == CLOSE and customer in (0, 3):
                invoice_id, amount = ("I-ADV", booked) if customer == 0 else ("I-PROJ", 36000)
            invoices.append([invoice_id, month, alias, 120000 if invoice_id == "I-ADV" else amount, amount])
            sales += amount

        legal = deal_legal + operating_legal if month == CLOSE else 3600 + (index % 7) * 700
        accounts = dict(sales=sales, payroll=136000 + 1200 * (index // 6) + index % 3 * 2700,
                        contractors=27000 + index % 4 * 1400, overhead=63700 + index % 6 * 2600,
                        legal=legal, interest=3100, depreciation=5300, tax=7100)
        pnl.append([month, *accounts.values()])
        for account, amount in accounts.items():
            entry = f"J{index + 1:02}-{account}"
            if account == "sales":
                ledger.extend([[entry, month, account, 0, amount], [entry, month, "AR_control", amount, 0]])
            else:
                ledger.extend([[entry, month, account, amount, 0], [entry, month, "expense_offsets", 0, amount]])
    table("INVOICES", "invoice month billing_id billed_usd booked_sales_usd", invoices)
    table("PNL", "month sales payroll contractors overhead legal interest depreciation tax", pnl)
    table("LEDGER", "entry month account debit credit", ledger)
    contractor = (7000, 12000, 16000)[tier]
    table("TIMES", "worker project approved_hours", [["worker-a", "PROJ-9", 80], ["worker-b", "PROJ-9", 35],
                                                    ["worker-a", "PROJ-6", 22]])
    table("RATES", "worker burdened_hourly_usd", [["worker-a", 95], ["worker-b", 80]])
    table("CONTRACTORS", "bill project service_month amount",
          [["VC-9", "PROJ-9", CLOSE, contractor], ["VC-7", "PROJ-6", CLOSE, 3200]])
    table("ADD", "seller_claim vendor spend_booked claim_amount",
          [["ADD-9", "Rook & Finch Legal", deal_legal + operating_legal, deal_legal + operating_legal]])
    docs["LEGAL"] = (
        f"Vendor invoice RF-099. Negotiation of the Halcyon sale agreement USD {deal_legal:,}. "
        f"Annual registration and compliance support USD {operating_legal:,}."
    )
    if tier == 2:
        docs["LEGAL"] = "Vendor invoice RF-099. Flat USD 30,000 for matters L4 and R2. See the approved engagement worksheet for split."
        docs["LEGAL-SCOPE"] = ("Approved matter sheet RF-099. L4 annual operating compliance USD 17,500. "
                               "R2 acquisition agreement negotiation USD 12,500. Both used the 'transaction readiness' billing label.")

    gross, fee, refund, gap = [(27000, 810, 0, 0), (36000, 1080, 2000, 0), (58000, 1740, 6000, 1250)][tier]
    net = gross - fee - refund
    split = (net, 20000, 35000)[tier]
    table("PROCESSOR", "payout batch_line type cents", [
        ["PAY-9", "ch-551", "charge", gross * 100], ["PAY-9", "fee-551", "fee", -fee * 100],
        ["PAY-9", "rf-551", "refund", -refund * 100], ["PAY-8", "ch-521", "charge", 1845700],
    ])
    batch = "S-SEP-C" if tier == 2 else "PAY-9"
    bank = [["B-55", "2026-09-30", batch, split], ["B-57", "2026-10-02", "internal-transfer", 44500]]
    if tier:
        bank.append(["B-63", "2026-10-03", batch, net - split - gap])
    bank.append(["B-47", "2026-09-30", "PAY-8", 18457])
    if tier == 2:
        docs["BANK-MAP"] = "Treasury migration note. PAY-9 appears as S-SEP-C at Northbridge from September 28. PAY-8 kept its original descriptor."
    table("BANK", "line settle_date descriptor usd", bank)

    related, ar, ap, unbilled, prepaid, accrual, regular_deferred, bonus = [
        (0, 261000, 87000, 22500, 13200, 47300, 21000, 0),
        (22000, 312800, 124500, 41500, 15700, 63500, 26000, 15000),
        (45000, 440000, 178000, 66800, 20400, 82500, 45000, 37000),
    ][tier]
    deferred = 120000 - booked + regular_deferred
    balance = [ar, ap, unbilled, prepaid, accrual, deferred, 86000, 215000, bonus]
    table("BALANCE", "month trade_ar trade_ap unbilled prepaids operating_accrual booked_deferred cash term_loan transaction_bonus",
          [[month, *[amount * (75 + index % 15) // 100 for amount in balance[:-1]], 0]
           for index, month in enumerate(months[:-1])] + [[CLOSE, *balance]])
    table("AR", "invoice account outstanding_at_close", [
        ["WATCH-9", aliases[4], 18500], ["O-18", aliases[5], 52500],
        ["O-19", aliases[7], ar - related - 71000], ["DUE-OWNER", "spv-12", related],
    ])
    if tier:
        docs["RELATED"] = "DUE-OWNER is due from a seller-controlled company and is included in the trade receivables export. No other balances here are related-party."
    docs["BONUS"] = (
        "Board confirms no signed or triggered transaction bonus outstanding at close.",
        "Executed September 18. USD 15,000 triggered by exclusivity on September 29 and owed at close.",
        "Board approved USD 60,000 potential incentives. Signed schedules specify USD 37,000 earned on "
        "exclusivity September 29 and unpaid at close. Other USD 23,000 depends on a January employment "
        "milestone. Regular commissions already sit in operating accrual.",
    )[tier]
    docs["COLLECTIONS"] = (
        "All accounts and cash applications through November 29 are included for WATCH-9."
        if tier < 2 else
        "The November legacy bank file and remittance ledger are missing. New-account receipts exclude legacy "
        "payments. WATCH-9 still shows open in CRM, whose cash sync covers the new account only."
    )
    table("RECEIPTS", "receipt received invoice amount", [
        ["R-W9", "2026-10-12", "WATCH-9", (18500, 12500, 4500)[tier]],
        ["R-DECOY", "2026-11-05", "O-18", 6000],
    ])

    groups = {parent: 0 for parent in parents}
    for row, parent in zip(invoices[-8:], parents, strict=True):
        groups[parent] += row[4]
    score("earnings", sum(row[1] - sum(row[2:6]) for row in pnl[-12:]), "PNL")
    score("cutoff", earned - booked, cutoff_refs)
    score("renewal", october, renewal_refs)
    score("concentration", max(groups.values()), "CRM INVOICES")
    score("delivery", 36000 - 10400 - contractor, "C-PROJ TIMES RATES CONTRACTORS")
    score("addback", deal_legal, "ADD LEGAL" + (" LEGAL-SCOPE" if tier == 2 else ""))
    score("cash", gap, "PROCESSOR BANK" + (" BANK-MAP" if tier == 2 else ""))
    score("working_capital", ar - related + unbilled + prepaid - ap - accrual - deferred,
          "BALANCE" + (" AR RELATED" if tier else ""))
    score("debt_like", bonus, "POLICY BONUS")
    score("collectability", (0, 6000, None)[tier], "AR RECEIPTS COLLECTIONS",
          "follow_up" if tier == 2 else "answered")
    assert months[0] == "2023-10" and months[-1] == CLOSE
    assert len({row[0] for row in invoices}) == 288
    assert sum(row[-1] for row in tables["AR"]["rows"]) == ar
    assert all(set(row["evidence"]) <= set(tables) | set(docs) for row in gold.values())
    return {"company": roster["organization"], "close": CLOSE, "tables": tables, "documents": docs}, gold


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-roster", action="store_true", help="Import from the pinned emulator checkout on PYTHONPATH.")
    args = parser.parse_args()
    path = HERE / "emulator_roster.json"
    if args.refresh_roster:
        write_json(path, emulator_roster())
    roster = json.loads(path.read_text(encoding="utf-8"))
    cases, gold = {}, {}
    for tier in TIERS:
        cases[tier], gold[tier] = make_case(tier, roster)
    write_json(HERE / "deal_rooms.json", {"authored": "2026-12-01", "questions": QUESTIONS, "cases": cases})
    write_json(HERE / "answer_key.json", gold)


if __name__ == "__main__":
    main()
