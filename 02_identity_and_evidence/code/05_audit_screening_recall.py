"""Offline recall-risk audit for the archived title/abstract triage.

The archived intake, original dispositions and model remain unchanged. Identifier
clusters are review units only. All non-aggregate outputs except the already public
model DOI controls stay under download_raw.
"""
from collections import Counter, defaultdict
from html import unescape
from importlib import import_module
import csv
import json
import re
from urllib.parse import unquote

screen = import_module("02_screen_public_snapshot")
LOCAL, AUDIT = screen.LOCAL, screen.AUDIT
rows, save = screen.rows, screen.save
HIGH = "HIGH_PRIORITY_ORAC_FULLTEXT"
LOW = "LOW_PRIORITY_OR_UNRESOLVED"
HELD = {"RETRACTION_RECORD_HOLD", "IDENTIFIER_OR_CORRECTION_HOLD"}
PENDING = dict(human_review_status="NOT_REVIEWED", final_eligibility="PENDING", change_applied="NO")


def canon_doi(value):
    return re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "",
                  unquote(value or "").casefold().strip())


def identifiers(row):
    """Namespace each identifier. An empty DOI or PMID never links records."""
    doi, pmid = canon_doi(row.get("doi")), (row.get("pmid") or "").strip()
    if doi.startswith("10."):
        yield "DOI:" + doi
    if pmid.isdecimal():
        yield "PMID:" + pmid


def group_identifiers(reports):
    """Connect by exact DOI or PMID and quarantine collisions, never merge study data."""
    index = defaultdict(set)
    for key, row in reports.items():
        for identifier in identifiers(row):
            index[identifier].add(key)
    groups, seen = {}, set()
    for key in sorted(reports):
        if key in seen:
            continue
        todo, keys = [key], set()
        while todo:
            k = todo.pop()
            if k in keys:
                continue
            keys.add(k)
            for identifier in identifiers(reports[k]):
                todo.extend(index[identifier] - keys)
        groups[key] = sorted(keys)
        seen.update(keys)
    assert seen == reports.keys()
    return groups, index


def title_key(title):
    plain = re.sub(r"<[^>]+>", " ", unescape(title or ""))
    return re.sub(r"\W+", "", screen.normalized(plain))


def cached_abstracts(reports, index):
    """Search only local Europe PMC core exports for missing abstracts.

    A new abstract requires a unique record match, concordant title and no
    contradictory identifiers. A non-DOI source key like AGR:... is admissible.
    Reject multiple text versions rather than picking the first or the longest.
    """
    texts, issues = defaultdict(dict), defaultdict(set)
    inputs = screen.CACHE.parent.parent
    files = 0
    for folder in ("minimum20_abstracts", "minimum20_body_queries"):
        for path in sorted((inputs / folder).glob("*.json")):
            files += 1
            for i, item in enumerate(json.loads(path.read_text(encoding="utf-8-sig"))["records"]):
                text = (item.get("abstractText") or "").strip()
                if not text:
                    continue
                src = f"{item['source']}:{item['id']}"
                hits = {src} if src in reports else set()
                for identifier in identifiers(item):
                    hits.update(index.get(identifier, ()))
                for k in hits:
                    original = reports[k]
                    if original["abstract_checked"] != "NO":
                        continue
                    if len(hits) > 1:
                        issues[k].add("NONUNIQUE_IDENTIFIER")
                    elif any(original[f] and item.get(f) and normalize(original[f]) != normalize(item[f])
                             for f, normalize in (("doi", canon_doi), ("pmid", str))):
                        issues[k].add("ID_CONFLICT")
                    elif not title_key(original["title"]) or title_key(original["title"]) != title_key(item.get("title")):
                        issues[k].add("TITLE_MISMATCH")
                    else:
                        texts[k].setdefault(text, f"{folder}/{path.name}#records[{i}]")
    assert files, "Missing the archived local Europe PMC core JSON files"
    verified = {}
    for k, versions in texts.items():
        if len(versions) > 1:
            issues[k].add("TEXT_VERSION_CONFLICT")
        elif k not in issues:
            verified[k] = next(iter(versions.items()))
    return verified, issues, files


def compare_archive(reports, archived):
    original = rows(archived / "Report_Screening.csv")
    assert len(original) == len(reports) == 76383
    assert {r["article_key"] for r in original} == reports.keys()
    changed = set()
    for old in original:
        key = old["article_key"]
        new = reports[key]
        assert {c for c in old if old[c] != new[c]} <= {"candidate_name_hits", "screen_version"}, key
        if old["candidate_name_hits"] != new["candidate_name_hits"]:
            changed.add(key)
    for file in ("Candidate_Report_Links.csv", "ORAC_Fulltext_Review_Queue.csv", "ORAC_Fulltext_Batches.csv"):
        assert rows(LOCAL / file) == rows(archived / file), f"Archived snapshot changed: {file}"
    return changed, dict(
        corrected_direct_hit_counts=len(changed),
        earlier_positive_count=sum(int(r["candidate_name_hits"]) > 0 for r in original),
        corrected_positive_count=sum(int(r["candidate_name_hits"]) > 0 for r in reports.values()),
        disposition_changes=0, candidate_links_unchanged=True, priority_queue_and_batches_unchanged=True)


def extra_action(row, cues, collisions):
    if row["article_key"] in collisions or row["disposition"] in HELD:
        return "KEEP_HOLD_OR_RECONCILE_IDENTIFIERS"
    if row["disposition"] == HIGH:
        return "PRIORITY_QUEUE"
    if row["disposition"] == LOW or row["abstract_checked"] == "NO":
        if cues & {"ORAC_TEXT", "PROBE_AND_INITIATOR"}:
            return "CHECK_ORAC_OR_PROBE"
        if "ASSAY_COMPARISON_TITLE" in cues:
            return "CHECK_ASSAY_COMPARISON"
    if row["abstract_checked"] == "NO":
        return "TITLE_ONLY_FOLLOWUP"
    if row["disposition"] == LOW:
        return "LOW_NO_NEW_SIGNAL"
    return "EXISTING_OTHER_ROUTE"


def model_dates(dois):
    """Trace the control dates back to Europe PMC metadata by raw file and row."""
    dates, files = {}, {}
    supplement = screen.CACHE.parents[2]
    with (supplement / "Master_Article_Register.csv").open(encoding="utf-8-sig", newline="") as f:
        for record in csv.DictReader(f):
            doi = canon_doi(record["doi"])
            if doi not in dois:
                continue
            path = supplement / record["metadata_source_file"]
            if path not in files:
                files[path] = json.loads(path.read_text(encoding="utf-8-sig"))["records"]
            item = files[path][int(record["source_record_index"])]
            assert canon_doi(item["doi"]) == doi and str(item["pubYear"]) == record["year"]
            dates[doi] = dict(europe_pmc_pub_year=item["pubYear"],
                              europe_pmc_first_publication=item.get("firstPublicationDate", ""),
                              europe_pmc_first_index=item.get("firstIndexDate", ""))
    assert dates.keys() == dois.keys()
    return dates


def evidence_overlap(index, reports):
    """Match public DOI strings for the combined panel without disclosing licensed metadata."""
    folder = screen.TABLE / "panel_24_v1/audit/all_24"
    sets = {}
    for label, prefix in (("model", "03"), ("organism", "04"), ("eligible_pathway_cells", "07"),
                          ("mechanism", "12"), ("pairs", "18")):
        path, = folder.glob(prefix + "_*.csv")
        sets[label] = {canon_doi(x) for r in rows(path)
                       if prefix != "07" or r["solid_included"] == "YES"
                       for x in r.get("doi", r.get("dois", "")).split(";")
                       if canon_doi(x).startswith("10.")}
    sets["union"] = set.union(*sets.values())
    assert list(map(len, sets.values())) == [14, 42, 84, 105, 15, 197]
    summary = {}
    for label, dois in sets.items():
        hits = {doi: index["DOI:" + doi] for doi in dois if "DOI:" + doi in index}
        summary[label] = dict(source_dois=len(dois), matched_directly=len(hits),
                              no_direct_doi_match=len(dois)-len(hits),
                              repeated_intake_identifiers=sum(len(group) > 1 for group in hits.values()),
                              with_priority_record=sum(any(reports[k]["disposition"] == HIGH for k in group)
                                                       for group in hits.values()))
    assert summary["union"]["matched_directly"] == 28
    return summary


def controls(reports, index, actions):
    # Compute controls only after the supplemental routes. These known papers
    # are positive controls for the regression test, not independent validation.
    base = screen.TABLE.parent / "selection"
    fit = rows(base / "01_connected_model_input.csv")
    fit.extend(r for r in rows(base / "02_harmonized_observations.csv") if r["usage"] == "CONDITIONAL")
    dois = Counter(canon_doi(r["doi"]) for r in fit)
    assert len(fit) == 125 and len(dois) == 14
    dates = model_dates(dois)
    # The legacy/public register year is a bibliographic field. Check it independently of first-public dates.
    years, pmids = defaultdict(set), defaultdict(set)
    with (screen.STAGE / "Deduplicated_Article_Register.csv").open(encoding="utf-8-sig", newline="") as f:
        for source in csv.DictReader(f):
            doi = canon_doi(source["doi"])
            if doi in dois:
                years[doi].add(int(source["year"]))
                if source["PMID"]:
                    pmids[doi].add(source["PMID"])
    control = []
    for doi, observations in sorted(dois.items()):
        ids = sorted(index.get("DOI:" + doi, set()))
        assert len(ids) <= 1, f"Model DOI unresolved across multiple report keys: {doi}"
        row = reports[ids[0]] if ids else None
        assert len(years[doi]) == 1 and len(pmids[doi]) <= 1
        for pmid in pmids[doi]:
            assert sorted(index.get("PMID:" + pmid, set())) == ids
        year = next(iter(years[doi]))
        stamp = dates[doi]["europe_pmc_first_publication"]
        assert stamp and int(dates[doi]["europe_pmc_pub_year"]) == year
        assert (stamp < "2020-01-01") == (row is None) and stamp <= "2026-11-17"
        control.append(dict(doi=doi, **dates[doi], model_observations=observations,
                            original_route=row["disposition"] if row else "NO_DIRECT_DOI_MATCH",
                            audit_route=actions[ids[0]] if row else "PRE_2020_HISTORICAL_REFERENCE",
                            **PENDING))
    routes = Counter(r["audit_route"] for r in control)
    assert routes == {
        "PRIORITY_QUEUE": 7, "PRE_2020_HISTORICAL_REFERENCE": 5,
        "CHECK_ASSAY_COMPARISON": 1, "CHECK_ORAC_OR_PROBE": 1}
    observations = Counter()
    for r in control:
        observations[r["audit_route"]] += r["model_observations"]
    save(AUDIT / "Model_DOI_Recall_Audit.csv", control)
    return dict(unique_model_dois=len(control), matched_by_doi=sum(r["original_route"] != "NO_DIRECT_DOI_MATCH"
                for r in control), original_routes=dict(Counter(r["original_route"] for r in control)),
                audit_routes=dict(routes), observations_by_route=dict(observations), independent_validation=False)


def main():
    archive = screen.source_dir("stage2_machine_screening")
    reports = {r["article_key"]: r for r in rows(LOCAL / "Report_Screening.csv")}
    changed, snapshot = compare_archive(reports, archive)
    sample = rows(LOCAL / "Recall_Audit_Sample.csv")
    assert [r["article_key"] for r in sample] == [r["article_key"] for r in rows(archive / "Recall_Audit_Sample.csv")]
    assert all(r["audit_outcome"] == "PENDING" for r in sample)
    assert len({r["article_key"] for r in sample}) == len(sample) == 175
    assert set(Counter(r["disposition"] for r in sample).values()) == {25}
    groups, index = group_identifiers(reports)
    collisions = {key for keys in groups.values() if len(keys) > 1 for key in keys}
    collision_rows = [dict(cluster=k, article_key=x, doi=reports[x]["doi"], pmid=reports[x]["pmid"],
                           original_route=reports[x]["disposition"], **PENDING)
                      for k, keys in groups.items() if len(keys) > 1 for x in keys]
    assert not any(reports[k]["disposition"] == HIGH for k in collisions)
    save(LOCAL / "Identifier_Review.csv", collision_rows)
    cached, issues, file_count = cached_abstracts(reports, index)
    aliases, pattern = screen.matcher(rows(screen.PROFILE_FILE))
    signals = {r["article_key"]: r["extra_signals"] for r in rows(LOCAL / "Recall_Signals.csv")}
    assert signals.keys() == reports.keys()
    actions, details, gaps, queue = {}, {}, [], []
    held_count = Counter()
    for k, row in reports.items():
        original = set(filter(None, signals[k].split(";")))
        extra = set()
        extra_names = set()
        if k in cached:
            text = screen.normalized(unescape(cached[k][0]))
            extra = set(filter(None, screen.recall_signals("", text).split(";")))
            for match in pattern.finditer(text):
                candidates = aliases[match.group()]
                if len(candidates) == 1:
                    extra_names.update(candidates)
        actions[k] = action = extra_action(row, original | extra, collisions)
        details[k] = dict(article_key=k, original_route=row["disposition"],
                          original_name_count_corrected="YES" if k in changed else "NO",
                          direct_name_hits=row["candidate_name_hits"], abstract_checked=row["abstract_checked"],
                          original_signals=signals[k], supplement_locator=cached[k][1] if k in cached else "",
                          supplement_issues=";".join(sorted(issues.get(k, ()))),
                          supplemental_signals=";".join(sorted(extra)),
                          supplemental_name_ids=";".join(sorted(extra_names)),
                          review_route=action, **PENDING)
        if row["abstract_checked"] == "NO":
            gaps.append(details[k])
        if action.startswith("CHECK_"):
            queue.append(details[k])
        if action == "KEEP_HOLD_OR_RECONCILE_IDENTIFIERS" and original | extra:
            held_count[row["disposition"]] += 1
    assert len(gaps) == 10959 and len(queue) == len({r["article_key"] for r in queue})
    assert not collisions & {r["article_key"] for r in queue}
    sample_rows = [details[r["article_key"]] for r in sample]
    save(LOCAL / "Recall_Sample_Machine_Review.csv", sample_rows)
    save(LOCAL / "Title_Only_Gap.csv", gaps)
    save(LOCAL / "Supplemental_Review_Queue.csv", sorted(queue, key=lambda x:
        (x["review_route"] != "CHECK_ORAC_OR_PROBE", not bool(x["supplemental_name_ids"]), x["article_key"])))
    positive = controls(reports, index, actions)
    summary = dict(screen_version=screen.VERSION, archive_comparison=snapshot,
        identifier_check=dict(provisional_records=len(reports),
            repeated_doi_keys=sum(i.startswith("DOI:") and len(keys) > 1 for i, keys in index.items()),
            repeated_pmid_keys=sum(i.startswith("PMID:") and len(keys) > 1 for i, keys in index.items()),
            flagged_groups=sum(len(keys) > 1 for keys in groups.values()), flagged_rows=len(collisions),
            provisional_groups_including_flagged=len(groups),
            no_doi_or_pmid=sum(not list(identifiers(r)) for r in reports.values()),
            priority_rows_in_collisions=0, independent_studies_counted=False),
        machine_sample=dict(rows=len(sample_rows), rows_per_original_stratum=25,
            corrected_name_counts=sum(r["original_name_count_corrected"] == "YES" for r in sample_rows),
            review_routes=dict(Counter(r["review_route"] for r in sample_rows)), human_decisions=0),
        original_title_only=dict(rows=len(gaps), sources=dict(Counter(reports[r["article_key"]]["databases"] for r in gaps)),
            core_files_scanned=file_count, cached_abstracts_rescreened=len(cached),
            with_identifier_or_title_or_text_conflict=len(issues), remaining_without_accepted_abstract=len(gaps)-len(cached),
            new_signal_rows=sum(bool(r["supplemental_signals"] and not r["original_signals"]) for r in gaps),
            supplemental_named_ORAC_leads=sum("ORAC_TEXT" in r["supplemental_signals"] and
                bool(r["supplemental_name_ids"]) for r in gaps)),
        supplemental_review=dict(queued=len(queue), by_signal=dict(Counter(r["review_route"] for r in queue)),
            by_original_route=dict(Counter(r["original_route"] for r in queue)),
            title_only_rows=sum(r["abstract_checked"] == "NO" for r in queue),
            signals_kept_on_hold_outside_queue=dict(held_count)),
        model_controls=positive, combined_panel_doi_overlap=evidence_overlap(index, reports),
        automatic_exclusions=0, new_model_inclusions=0,
        final_systematic_inclusion_completed=False)
    text = json.dumps(summary, indent=2, sort_keys=True)
    (AUDIT / "Screening_Recall_Audit.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()
