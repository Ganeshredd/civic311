"""Proof-of-concept: adjudicate a single closure rule from event evidence.

This is not a finding generator for the existing Chicago snapshot. A reviewer
must establish policy applicability, timing precision, event/association
coverage, and the exception decision before entering evidence. No case data
are shipped. Outcome describes this one documented closure rule, not physical
repair or fraud.
"""
from datetime import datetime, timezone

def instant(value):
    t=datetime.fromisoformat(value)
    if t.tzinfo is None or t.utcoffset() is None:
        raise ValueError("A timezone-aware timestamp is required")
    return t.astimezone(timezone.utc)

def verify(case):
    def outcome(label, reason, refs=()):
        return {"outcome":label,"reason":reason,"evidence_refs":sorted(set(refs))}
    unknown="indeterminate"
    if case.get("policy_applicable") is not True or not case.get("policy_ref"):
        return outcome(unknown,"Applicable closure rule not established")
    if case.get("complete_history_and_linkage") is not True:
        return outcome(unknown,"Event history or historical linkage is incomplete")
    if case.get("timestamps_comparable") is not True or not case.get("closure_ref"):
        return outcome(unknown,"Timestamp ordering or closure evidence unavailable")
    refs=[case["policy_ref"],case["closure_ref"]]
    try:
        closed=instant(case["closed_at"])
        terminal=set(case["terminal_statuses"])
        nonterminal=set(case["nonterminal_statuses"])
        if not terminal or not nonterminal or terminal & nonterminal:
            return outcome(unknown,"Policy status vocabulary is missing or ambiguous",refs)
        states=[]
        seen=set()
        for order in case["orders"]:
            if not order.get("order_id") or order["order_id"] in seen:
                return outcome(unknown,"Duplicate or missing order evidence",refs)
            seen.add(order["order_id"])
            linked=instant(order["linked_at"])
            if not order.get("link_ref"):
                return outcome(unknown,"Order linkage not traceable",refs)
            if linked==closed:
                return outcome(unknown,"Order linkage tied with closure; sequence unknown",refs)
            # A subsequent order is not evidence that the prior closure violated
            # this at-closure rule. It may require a separate reopening analysis.
            if linked>closed:
                continue
            refs.append(order["link_ref"])
            # Only an explicitly verified historical link history without
            # unlink/relink ambiguity is supported by this prototype.
            prior=[]
            for event in order["events"]:
                event_at=instant(event["at"])
                if event_at==closed:
                    return outcome(unknown,"Status event tied with closure; sequence unknown",refs)
                if event_at<closed:
                    prior.append((event_at,event["status"],event.get("ref")))
            if not prior:
                return outcome(unknown,"No order state established before closure",refs)
            latest=max(t for t,_,_ in prior)
            tied=[(status,ref) for t,status,ref in prior if t==latest]
            if len({s for s,_ in tied})!=1 or not all(ref for _,ref in tied):
                return outcome(unknown,"Latest order state ambiguous or lacks evidence",refs)
            status=tied[0][0]
            refs.extend(ref for _,ref in tied)
            if status not in terminal|nonterminal:
                return outcome(unknown,"Unmapped order status",refs)
            states.append(status)
        if not states:
            return outcome(unknown,"No applicable linked order; separate disposition rule required",refs)
        if all(s in terminal for s in states):
            return outcome("rule_consistent","All applicable orders terminal before recorded closure",refs)
        exception=case.get("exception")
        if not case.get("exception_ref"):
            return outcome(unknown,"Exception decision lacks documented evidence",refs)
        refs.append(case["exception_ref"])
        if exception=="applicable":
            return outcome("rule_consistent","Documented exception permits closure",refs)
        if exception=="not_applicable":
            return outcome("rule_inconsistent","Applicable order nonterminal at closure; exception excluded",refs)
        return outcome(unknown,"Exception applicability unresolved",refs)
    except (KeyError,TypeError,ValueError,AttributeError):
        return outcome(unknown,"Input evidence or timestamp malformed",refs)
