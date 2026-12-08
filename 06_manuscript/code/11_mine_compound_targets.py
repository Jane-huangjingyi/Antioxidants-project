"""Retrieve exact-identity ChEMBL activities and RCSB structures for the 11 candidates."""

import csv
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from time import sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "06_manuscript/result/table/evidence"
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/"
RCSB = "https://search.rcsb.org/rcsbsearch/v2/query"
IDS = tuple(f"AFF-{i:04d}" for i in (9, 1, 31, 52, 36, 11, 71, 76, 60, 64, 104))


def get_json(url):
    if sys.platform == "win32" and url.startswith(RCSB):
        result = subprocess.run(
            ["curl.exe", "--fail", "--silent", "--show-error", "--max-time", "25", url],
            check=True, capture_output=True,
        )
        return json.loads(result.stdout) if result.stdout else {}
    request = Request(url, headers={"Accept": "application/json", "User-Agent": "AntioxidantsProject/1.0"})
    for delay in (0, 1, 3):
        sleep(delay)
        try:
            with urlopen(request, timeout=18) as response:
                return json.load(response) if response.status != 204 else {}
        except HTTPError as error:
            if delay == 3 or error.code not in {429, 500, 502, 503, 504}:
                raise
        except (URLError, TimeoutError):
            if delay == 3:
                raise


def chembl_url(entity, **params):
    return CHEMBL + entity + ".json?" + urlencode(params)


def iterate_chembl(entity, **params):
    url = chembl_url(entity, limit=100, **params)
    while url:
        response = get_json(url)
        yield from response["activities" if entity == "activity" else "molecules"]
        next_page = response["page_meta"]["next"]
        url = urljoin(CHEMBL, next_page) if next_page else None


def rcsb_search(key):
    query = {
        "query": {
            "type": "terminal", "service": "text_chem",
            "parameters": {
                "attribute": "rcsb_chem_comp_descriptor.InChIKey",
                "operator": "exact_match", "value": key,
            },
        },
        "return_type": "mol_definition", "request_options": {"return_all_hits": True},
    }
    matches = get_json(RCSB + "?" + urlencode({"json": json.dumps(query)}))
    ccds = [r["identifier"] for r in matches.get("result_set", [])]
    if not ccds:
        return {"ccd_ids": [], "pdb_ids": []}
    query["return_type"] = "entry"
    query["request_options"]["results_content_type"] = ["experimental"]
    structures = set()
    for ccd in ccds:
        query["query"]["parameters"] = {
            "attribute": "rcsb_chem_comp_container_identifiers.comp_id",
            "operator": "exact_match", "value": ccd,
        }
        matches = get_json(RCSB + "?" + urlencode({"json": json.dumps(query)}))
        structures.update(r["identifier"] for r in matches.get("result_set", []))
    return {"ccd_ids": ccds, "pdb_ids": sorted(structures)}


def retrieve(row, previous):
    key = row["inchi_key"]
    result = {
        "candidate_id": row["candidate_id"], "compound": row["compound_name"],
        "pubchem_cid": row["pubchem_cid"], "full_inchikey": key,
    }
    cached = previous.get("chembl", {})
    try:
        if (cached.get("status") == "MATCH" and "activities" in cached
                and all(record.get("assay_type") in {"B", "F"} for record in cached["activities"])):
            result["chembl"] = cached
        else:
            result["chembl"] = chembl_candidate(key)
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError) as error:
        result["chembl"] = {"status": "ERROR", "reason": str(error)}
    try:
        if previous.get("rcsb", {}).get("status") in {"MATCH", "NO_EXACT_MATCH"}:
            result["rcsb"] = previous["rcsb"]
        else:
            fits = rcsb_search(key)
            result["rcsb"] = {"status": "MATCH" if fits["ccd_ids"] else "NO_EXACT_MATCH", **fits}
    except subprocess.CalledProcessError as error:
        result["rcsb"] = {"status": "ERROR", "reason": error.stderr.decode(errors="replace").strip()}
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError) as error:
        result["rcsb"] = {"status": "ERROR", "reason": str(error)}
    return result


def chembl_candidate(key):
    molecules = list(iterate_chembl("molecule", molecule_structures__standard_inchi_key=key))
    ids = [m["molecule_chembl_id"] for m in molecules]
    result = {
        "matching_molecules": ids,
        "status": "MATCH" if ids else "NO_EXACT_MATCH",
    }
    if ids:
        activities = []
        failed = []
        for molecule in ids:
            for assay_type in ("B", "F"):
                try:
                    activities.extend(iterate_chembl(
                        "activity", molecule_chembl_id=molecule, assay_type=assay_type,
                        only="activity_id,assay_chembl_id,target_chembl_id,target_pref_name,target_organism,"
                             "assay_type,assay_description,standard_type,standard_relation,standard_value,"
                             "standard_units,document_chembl_id,data_validity_comment,activity_comment,potential_duplicate",
                    ))
                except (HTTPError, URLError, TimeoutError, ValueError, KeyError) as error:
                    failed.append({"molecule": molecule, "assay_type": assay_type, "reason": str(error)})
        result["activities"] = list({row["activity_id"]: row for row in activities}.values())
        if failed:
            result.update(status="PARTIAL", failed_queries=failed)
    return result


def main():
    with (EVIDENCE / "candidate_evidence_profiles.csv").open(encoding="utf-8-sig", newline="") as f:
        records = {row["candidate_id"]: row for row in csv.DictReader(f)}
    output = EVIDENCE / "audit/Target_Database_Discovery_2026-12-07.json"
    previous = {}
    if "--resume" in sys.argv and output.exists():
        previous = {r["candidate_id"]: r for r in json.loads(output.read_text(encoding="utf-8"))["records"]}
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(retrieve, [records[i] for i in IDS], [previous.get(i, {}) for i in IDS]))
    output.write_text(json.dumps({
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "Exact full InChIKey; ChEMBL B/F activities and RCSB experimental entry hits. Discovery only.",
        "records": results,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for row in results:
        chembl, pdb = row["chembl"], row["rcsb"]
        print(row["candidate_id"], row["compound"], chembl["status"], len(chembl.get("activities", [])),
              pdb["status"], len(pdb.get("pdb_ids", [])))


if __name__ == "__main__":
    main()
