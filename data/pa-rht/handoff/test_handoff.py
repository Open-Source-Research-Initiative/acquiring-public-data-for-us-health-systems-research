"""Public readback checks and invented cash examples. No project adjudications."""
from collections import Counter
from datetime import date
from decimal import Decimal
from operator import itemgetter
import unittest

from build_handoff import HERE, PAYEE_HEADER, comparison_project, index, issues, project_index, read


class SourceChecks(unittest.TestCase):
    def test_crosswalk(self):
        selections = index(read("frame/projects.csv"), itemgetter("record_key"))
        projects = index(read("frame/reconciled-projects-2026-12-03.csv"), itemgetter("project_id"))
        register = read("handoff/register.csv")
        self.assertEqual(len(index(register, itemgetter("edition_key"))), 210)
        self.assertEqual([int(r["source_row"]) for r in register], list(range(1, 211)))
        self.assertEqual(Counter(r["frozen_key"] for r in register if r["frozen_key"]),
                         Counter(selections.keys()))
        self.assertEqual({r["comparison_project_id"] for r in register} - {""}, set(projects))
        self.assertEqual(len(projects), 197)
        july = index(read("reports/use_of_funds.csv"), itemgetter("obligation_id"))
        scores = index(read("snapshots/december-2026-scores.csv"), itemgetter("project_id"))
        self.assertEqual(scores.keys(), projects.keys())
        differences = {}
        mapped = []
        pending = {r["obligation_id"] for r in read("frame/outside-register-2026-12-03.csv")
                   if r["status"].startswith("unresolved_")}
        unassigned = []
        for row in register:
            cents = Decimal(row["amount_as_published"].strip("$").replace(",", "")) * 100
            self.assertEqual(cents, int(row["listed_cents"]))
            target = row["comparison_project_id"]
            lines = row["july_scope_ids"].split("|") if row["july_scope_ids"] else []
            for line in lines:
                self.assertIn(line, july)
                if target:
                    self.assertIn(line, scores[target]["july_obligation_ids"].split("|"))
                    mapped.append(line)
                else:
                    unassigned.append(line)
            self.assertEqual(bool(row["frozen_row"]), bool(row["frozen_key"]))
            if row["frozen_key"]:
                self.assertIn(row["frozen_key"], projects[target]["frozen_register_keys"].split("|"))
                old = selections[row["frozen_key"]]
                self.assertEqual(row["frozen_row"], old["source_row"])
                delta = cents - int(old["listed_amount_usd_cents"])
                if delta:
                    differences[old["source_row"]] = delta
        self.assertCountEqual(unassigned, pending)
        self.assertCountEqual(mapped, [k for r in scores.values()
                                       for k in r["july_obligation_ids"].split("|") if k])
        self.assertEqual(len(mapped), 127)
        self.assertEqual(len(set(mapped)), 127)
        self.assertEqual(sum(r["edition_key"] == r["frozen_key"] for r in register), 26)
        self.assertEqual(Counter(r["disposition"] for r in register[:179]),
                         {"amount_changed": 2, "relisted": 152, "description_changed": 25})
        self.assertEqual(differences, {"99": -89688, "165": -1000000})
        self.assertEqual(sum(int(r["listed_cents"]) for r in register[:179]), 12009586379)
        self.assertEqual(sum(int(r["listed_cents"]) for r in register) - 19329405400, 10589)
        self.assertEqual(register[188]["july_scope_ids"], "PA29")
        self.assertFalse(register[188]["comparison_project_id"])
        self.assertEqual(sum(int(r["listed_cents"]) for r in register[180:194] + [register[209]]),
                         400000000)

    def test_component_conflicts(self):
        lines = {"PA36": "LIFE", "PA37": "LIFE"}
        self.assertEqual(comparison_project("", "PA36|PA37", {}, lines), "LIFE")
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            comparison_project("", "PA36|PA37", {}, {"PA36": "LIFE"})
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            comparison_project("", "PA36|PA37", {}, {"PA36": "LIFE", "PA37": "other"})
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            comparison_project("selection", "PA36", {"selection": "other"}, lines)
        with self.assertRaisesRegex(ValueError, "Repeated"):
            project_index([{"project_id": "LIFE", "lines": "PA36|PA37"},
                           {"project_id": "other", "lines": "PA37"}], "lines")
        for invalid in ("PA36|PA36", "PA36||PA37"):
            with self.subTest(lines=invalid), self.assertRaises(ValueError):
                comparison_project("", invalid, {}, lines)
            with self.subTest(score=invalid), self.assertRaises(ValueError):
                project_index([{"project_id": "LIFE", "lines": invalid}], "lines")

    def test_replay_issuer_matching(self):
        # Replay the public fields without a session or the private source HTML.
        events = read("handoff/events.csv")
        table = [PAYEE_HEADER]
        for r in events:
            day = date.fromisoformat(r["event_date"]).strftime("%m/%d/%Y")
            table.append(["", "", r["appropriation_year"], r["fund_source"], day,
                          f"${int(r['displayed_dollars']):,}", r["payee"], r["category"], r["subcategory"]])
        replay = [{k: str(v) for k, v in row.items()} for row in issues(table)]
        self.assertEqual(replay, events)
        with self.assertRaisesRegex(ValueError, "Ambiguous"):
            list(issues(table[:-1] + [table[1]]))
        table[1][-1] = "Different subcategory"
        with self.assertRaisesRegex(ValueError, "lacks a unique counterpart"):
            list(issues(table))

    def test_issuer_lineage_and_controls(self):
        sources = index(read("handoff/sources.csv"), itemgetter("source_id"))
        self.assertEqual(sources["pw-detail"]["sha256"], sources["pwalt-detail"]["sha256"])
        authority = index(read("handoff/authorities.csv"), itemgetter("authority_id"))
        self.assertTrue(all(a["source_id"] in sources for a in authority.values()))
        prior = index(read("issuer/public-issuer-search-2026-12-03.csv"), itemgetter("appropriation_body_row"))
        events = read("handoff/events.csv")
        self.assertEqual(len(index(events, itemgetter("event_id"))), 61)
        self.assertEqual(len(index(events, itemgetter("source_id", "source_row"))), 61)
        self.assertEqual(len({r["payee"] for r in events}), 57)
        reviewed = index(read("issuer/pennwatch-payment-review.csv"), itemgetter("pennwatch_row_id"))
        new = {}
        display = Counter()
        for event in events:
            self.assertEqual(event["source_id"], "pw-detail")
            self.assertEqual(event["stage"], authority[event["authority_id"]]["stage"])
            self.assertEqual((event["currency"], event["fund_source"]), ("USD", "Federal"))
            display[event["appropriation_year"]] += int(event["displayed_dollars"])
            if event["prior_body_row"]:
                source = prior.pop(event["prior_body_row"])
                self.assertEqual(event["event_id"], f"{source['original_source_id']}#row-{source['original_body_row']}")
                row = reviewed.pop(event["event_id"])
                self.assertEqual((event["payee"], event["event_date"], event["displayed_dollars"]),
                                 (row["payee_name"], row["issued_on"], row["displayed_payment_usd"]))
                self.assertEqual(event["allocation_status"], "unresolved")
                self.assertFalse(row["verified_allocated_usd_cents"])
            else:
                self.assertEqual(event["allocation_status"], "awaiting_review")
                self.assertTrue(event["event_date"].startswith("2026-11-"))
                new[event["event_id"]] = int(event["displayed_dollars"])
        self.assertFalse(prior)
        self.assertFalse(reviewed)
        self.assertEqual(len(new), 15)
        self.assertEqual(sum(new.values()), 12126834)
        leads = read("handoff/november-leads.csv")
        self.assertEqual({r["event_id"] for r in leads}, new.keys())
        self.assertEqual(len(index(leads, itemgetter("event_id", "candidate_project_id"))), 21)
        projects = {r["project_id"] for r in read("snapshots/december-2026-scores.csv")}
        self.assertTrue(all(r["candidate_project_id"] in projects for r in leads))
        self.assertEqual((HERE / "assignments.csv").read_text(encoding="utf-8").splitlines(),
                         ["observation_id,event_id,project_id,component_key,evidence_id,"
                          "review_reference,share_status,signed_share_cents"])
        self.assertEqual(display, {"2025": 8156550, "2026": 29220470})
        control = {r["appropriation_year"]: int(r["payments_cents"])
                   for r in read("issuer/treasury-controls.csv")
                   if r["snapshot_date"] == "2026-11-30" and r["fund_symbol"] == "71175"}
        self.assertEqual({y: display[y] * 100 - control[y] for y in control},
                         {"2025": -1536161195, "2026": 1536161357})

    def test_exposed_cases(self):
        events = index(read("handoff/events.csv"), itemgetter("source_row"))
        july = index(read("reports/use_of_funds.csv"), itemgetter("obligation_id"))
        register = index(read("handoff/register.csv"), itemgetter("source_row"))
        first_round = {n: sum(int(july[k]["obligation_cents"]) for k in row["july_scope_ids"].split("|"))
                       for n, row in register.items() if row["route"].endswith("Round 1")}
        self.assertEqual(len(first_round), 66)
        self.assertEqual(sum(first_round.values()), 4219830980)
        self.assertEqual({n for n, total in first_round.items() if total != int(register[n]["listed_cents"])},
                         {"54", "58"})
        for row, issue, obligation, listed in [("62", "5", 8806872, 8806872),
                                               ("54", "8", 18516600, 41523200),
                                               ("58", "16", 41523200, 18516600)]:
            lines = [july[k] for k in register[row]["july_scope_ids"].split("|")]
            self.assertEqual(sum(int(r["obligation_cents"]) for r in lines), obligation)
            self.assertTrue(all(r["disbursed_cents"] == "0" for r in lines))
            self.assertEqual(int(register[row]["listed_cents"]), listed)
            self.assertEqual(int(events[issue]["displayed_dollars"]) * 100 - obligation,
                             28 if issue == "5" else 0)
        self.assertEqual(events["5"]["event_id"], "pennwatch-category-details.html#row-6")
        self.assertEqual(events["5"]["prior_body_row"], "18")


def worked_example(events, shares, stage):
    """One invented cohort and period. Evidence copies refer to one movement ID."""
    awards = {"A": 10000, "B": 8000, "C": 5000}
    stages = {"state", "onward"}
    if stage not in stages:
        raise ValueError("Unknown reporting stage")
    movements = {}
    for key, leg, amount, refund_of in events:
        if not isinstance(key, str) or not key.strip() or leg not in stages:
            raise ValueError("Each movement needs an identifier and a known stage")
        if type(amount) is not int or not amount or (amount < 0) != bool(refund_of):
            raise ValueError("Expected signed nonzero cents and a parent for every refund")
        if movements.setdefault(key, (leg, amount, refund_of)) != (leg, amount, refund_of):
            raise ValueError("Conflicting evidence for one movement")
    for leg, _, parent in movements.values():
        if parent and (parent not in movements or movements[parent][0] != leg or movements[parent][1] <= 0):
            raise ValueError("Refund must reference a positive transfer at this stage")
    used = Counter()
    undisclosed = Counter()
    verified = set()
    unknown = set()
    by_pair = index(shares, itemgetter(0, 1))
    returned = Counter()
    for (key, project), (_, _, cents) in by_pair.items():
        if key not in movements:
            raise ValueError("Unknown movement")
        leg, _, parent = movements[key]
        if project not in awards or (cents is not None and type(cents) is not int):
            raise ValueError("Invalid project or share precision")
        if parent:
            original = by_pair.get((parent, project))
            if not original or original[2] is None or cents is None or cents >= 0:
                raise ValueError("Refund needs a measured original share")
            returned[parent, project] -= cents
            if returned[parent, project] > original[2]:
                raise ValueError("Excess refund")
        elif cents is not None and cents <= 0:
            raise ValueError("A verified share must be positive")
        else:
            if cents is None:
                undisclosed[key] += 1
            if leg == stage:
                verified.add(project)
                if cents is None:
                    unknown.add(project)
        if cents is not None:
            used[key] += cents
    gross = refunds = unallocated = 0
    for key, (leg, amount, parent) in movements.items():
        if parent and used[key] != amount:
            raise ValueError("Worked refunds require complete allocations")
        # Each documented positive share needs at least one cent in these exact examples.
        if used[key] + undisclosed[key] > amount:
            raise ValueError("Shares exceed transfer")
        if leg != stage:
            continue
        if parent:
            refunds -= used[key]
        else:
            gross += used[key]
            unallocated += amount - used[key]
    return (len(verified), sum(awards[p] for p in verified), gross, refunds, unallocated, len(unknown))


class WorkedChecks(unittest.TestCase):
    def test_distinct_movements(self):
        advance = ("E1", "state", 3000, "")
        events = [advance, advance, ("E2", "onward", 3000, ""), ("E3", "state", 6000, ""),
                  ("E4", "state", -500, "E1"), ("E5", "state", 700, "")]
        shares = [("E1", "A", 3000), ("E2", "A", 3000), ("E3", "B", None),
                  ("E3", "C", None), ("E4", "A", -500)]
        self.assertEqual(worked_example(events, shares, "state"), (3, 23000, 3000, 500, 6700, 2))
        self.assertEqual(worked_example(events, shares, "onward"), (1, 10000, 3000, 0, 0, 0))
        self.assertEqual(worked_example(events[:3], shares[:2], "state"), (1, 10000, 3000, 0, 0, 0))
        split = [("E3", "A", 4000), ("E3", "B", 2000)]
        self.assertEqual(worked_example(events[:4], shares[:2] + split, "state"),
                         (2, 18000, 9000, 0, 0, 0))

    def test_reject_double_count_and_overallocation(self):
        events = [("E1", "state", 3000, "")]
        share = ("E1", "A", 3000)
        for bad in [share, ("E1", "B", 1), ("E1", "B", 0), ("E1", "B", None)]:
            with self.assertRaises(ValueError):
                worked_example(events, [share, bad], "state")
        with self.assertRaises(ValueError):
            worked_example(events + [("E1", "state", 6000, "")], [share], "state")
        with self.assertRaises(ValueError):
            worked_example(events + [("R", "state", -3001, "E1")],
                           [share, ("R", "A", -3001)], "state")

    def test_validate_before_combining_evidence(self):
        issue = ("E1", "state", 500, "")
        for key in ("", " "):
            unnamed = (key, "state", 500, "")
            with self.subTest(key=key), self.assertRaises(ValueError):
                worked_example([unnamed, unnamed], [(key, "A", 500)], "state")
        with self.assertRaises(ValueError):
            worked_example([issue, ("E1", "state", 500.0, "")], [], "state")
        with self.assertRaises(ValueError):
            worked_example([("E1", "", 500, "")], [], "state")
        with self.assertRaises(ValueError):
            worked_example([issue], [], "unknown")

    def test_unknown_shares_and_refund_history(self):
        issue = ("E", "state", 500, "")
        refund = ("R", "state", -500, "E")
        shares = [("E", "A", 500), ("R", "A", -500)]
        self.assertEqual(worked_example([issue, refund], shares, "state"), (1, 10000, 500, 500, 0, 0))
        with self.assertRaises(ValueError):
            worked_example([("E", "state", 0, "")], [("E", "A", None)], "state")
        with self.assertRaises(ValueError):
            worked_example([refund], [], "state")
        with self.assertRaises(ValueError):
            worked_example([issue, refund], shares[:1], "state")
        with self.assertRaises(ValueError):
            worked_example([issue, refund], [("E", "A", None), shares[1]], "state")


if __name__ == "__main__":
    unittest.main()
