#!/usr/bin/env python3
"""
SafeAndrew 2.0 — Локальный сборщик неизменяемых научных оригиналов и радар Erratum/Retraction.

Работает исключительно на стандартной библиотеке Python 3 (0 внешних pip-зависимостей)
плюс системный pdftotext (/mingw64/bin/pdftotext), если он установлен на ПК.

Функции:
1. Обходит карточки в `07 Научная база/Источники/*.md` (либо точечно скачивает переданный
   `--pmid` / `--doi` / `--pmcid` / `--url` для субагентов Волн 1–5).
2. Пакетно скачивает канонические записи PubMed XML через NCBI E-utilities (`efetch.fcgi`),
   автоматически извлекая недостающие PMCID, типы публикаций и все записи
   `<CommentsCorrections>` (`ErratumIn`, `RetractionIn`, `ExpressionOfConcernIn`,
   `CommentIn`, `UpdateIn`, `RepublishedIn`).
3. Для всех статей с PMCID забирает полнотекстовый JATS XML через `efetch.fcgi?db=pmc`
   (без браузерных капч) и проверяет наличие полного тела `<body>`, таблиц и приложений.
4. Для открытых руководств и статей без полного тела в PMC опрашивает Unpaywall API и
   прямые официальные ссылки (NICE, TGA и др.), сохраняет неизменяемые PDF/HTML с проверкой
   заголовков (отсекая антибот-заглушки), вычисляет SHA-256 и создаёт текстовую выжимку
   `pdf-text/*.txt` через `pdftotext -layout` (не изменяя сам PDF).
5. Записывает `originals-manifest.json` и `errata-radar/errata-report.{json,md}` в локальный
   сейф `D:/Codex+opencode_new/Proect_C_O/SafeAndrew-Originals` (вне публичного Git).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

DEFAULT_VAULT = Path(r"D:\Codex+opencode_new\Proect_C_O\SafeAndrew")
DEFAULT_ORIGINALS = Path(r"D:\Codex+opencode_new\Proect_C_O\SafeAndrew-Originals")
CONTACT_EMAIL = "andrew.verhoturov@mail.ru"
API_UA = f"SafeAndrew-EvidenceHarvester/2.0 (mailto:{CONTACT_EMAIL})"
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"

IMPORTANT_REF_TYPES = {
    "RetractionIn",
    "RetractionOf",
    "ErratumIn",
    "ErratumFor",
    "ExpressionOfConcernIn",
    "CommentIn",
    "CommentOn",
    "UpdateIn",
    "UpdateOf",
    "RepublishedIn",
    "RepublishedFrom",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}
    fm: dict[str, str] = {}
    for line in parts[1].splitlines():
        m = re.match(r"^([A-Za-z0-9_]+)\s*:\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return fm


def extract_card_metadata(card_path: Path) -> dict[str, Any]:
    text = card_path.read_text(encoding="utf-8", errors="replace")
    fm = parse_frontmatter(text)

    card_id = fm.get("id") or card_path.stem
    doi = fm.get("doi", "").strip()
    if not doi:
        m_doi = re.search(r"\b(10\.\d{4,9}/[^\s\"'<>\]\)]+)", text)
        if m_doi:
            doi = m_doi.group(1).rstrip(".,;")

    pmid = re.sub(r"\D", "", fm.get("pmid", ""))
    if not pmid:
        m_pmid = re.search(r"PMID[:\s\*]+(\d{5,9})\b", text, re.I)
        if m_pmid:
            pmid = m_pmid.group(1)

    pmcids = sorted(set(re.findall(r"\bPMC\d{5,9}\b", text, re.I)))
    pmcid = pmcids[0].upper() if pmcids else ""

    nbks = sorted(set(re.findall(r"\bNBK\d{4,9}\b", text, re.I)))
    nbk_id = nbks[0].upper() if nbks else ""

    urls = re.findall(r"https?://[^\s\"'<>\]\)]+", text)
    clean_urls = []
    for u in urls:
        cu = u.rstrip(".,;:")
        if cu not in clean_urls:
            clean_urls.append(cu)

    return {
        "card_file": card_path.name,
        "id": card_id,
        "doi": doi,
        "pmid": pmid,
        "pmcid": pmcid,
        "nbk_id": nbk_id,
        "source_url": fm.get("source_url", ""),
        "urls": clean_urls,
        "year": fm.get("year", ""),
        "language": fm.get("language", "en"),
    }


def http_get(url: str, timeout: int = 18, browser_ua: bool = False, max_bytes: int = 35_000_000) -> tuple[int, str, bytes]:
    headers = {
        "User-Agent": BROWSER_UA if browser_ua else API_UA,
        "Accept": "application/pdf,application/xml,text/xml,text/html,application/json,*/*",
    }
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        status = resp.status
        ctype = resp.headers.get("Content-Type", "")
        chunks = []
        total = 0
        while True:
            buf = resp.read(65536)
            if not buf:
                break
            chunks.append(buf)
            total += len(buf)
            if total > max_bytes:
                raise ValueError(f"Response exceeded {max_bytes} bytes")
        return status, ctype, b"".join(chunks)


def is_bot_challenge(data: bytes) -> bool:
    head = data[:4096].decode("utf-8", errors="ignore").lower()
    markers = [
        "just a moment...",
        "cf-browser-verification",
        "client challenge",
        "checking your browser",
        "attention required! | cloudflare",
        "access denied",
        "<title>403 forbidden</title>",
    ]
    return any(m in head for m in markers) and len(data) < 60000


def ensure_dirs(originals_dir: Path) -> dict[str, Path]:
    subdirs = {
        "root": originals_dir,
        "jats_xml": originals_dir / "jats-xml",
        "pdf": originals_dir / "pdf",
        "pdf_text": originals_dir / "pdf-text",
        "html": originals_dir / "html",
        "supplements": originals_dir / "supplements",
        "pubmed_xml": originals_dir / "pubmed-xml",
        "errata": originals_dir / "errata-radar",
        "recovered": originals_dir / "recovered-cache-20261107",
    }
    for d in subdirs.values():
        d.mkdir(parents=True, exist_ok=True)
    return subdirs


def run_pdftotext(pdf_path: Path, txt_path: Path) -> bool:
    exe = shutil.which("pdftotext") or r"C:\Program Files\Git\mingw64\bin\pdftotext.exe"
    if not exe or not os.path.exists(exe):
        return False
    try:
        r = subprocess.run(
            [exe, "-layout", "-enc", "UTF-8", str(pdf_path), str(txt_path)],
            capture_output=True,
            timeout=30,
        )
        return r.returncode == 0 and txt_path.exists() and txt_path.stat().st_size > 100
    except Exception:
        return False


def fetch_pubmed_batches(pmids: list[str], dirs: dict[str, Path]) -> dict[str, dict[str, Any]]:
    results: dict[str, dict[str, Any]] = {}
    unique_pmids = sorted({p for p in pmids if p})
    batch_size = 45

    for i in range(0, len(unique_pmids), batch_size):
        batch = unique_pmids[i : i + batch_size]
        url = (
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
            f"?db=pubmed&id={','.join(batch)}&retmode=xml&email={urllib.parse.quote(CONTACT_EMAIL)}"
        )
        try:
            _, _, xml_bytes = http_get(url, timeout=25)
        except Exception as exc:
            print(f"[WARN] PubMed batch {i} failed: {exc}", file=sys.stderr)
            continue

        root = ET.fromstring(xml_bytes)
        for art in root.findall(".//PubmedArticle"):
            pmid_el = art.find("./MedlineCitation/PMID")
            if pmid_el is None or not pmid_el.text:
                continue
            pmid = pmid_el.text.strip()
            single_bytes = ET.tostring(art, encoding="utf-8", xml_declaration=True)
            out_file = dirs["pubmed_xml"] / f"PMID_{pmid}.xml"
            out_file.write_bytes(single_bytes)

            pmcid = ""
            doi = ""
            for aid in art.findall("./PubmedData/ArticleIdList/ArticleId"):
                id_type = aid.attrib.get("IdType", "")
                val = (aid.text or "").strip()
                if id_type == "pmc" and val:
                    pmcid = val if val.upper().startswith("PMC") else f"PMC{val}"
                elif id_type == "doi" and val:
                    doi = val

            title_el = art.find("./MedlineCitation/Article/ArticleTitle")
            title = "".join(title_el.itertext()).strip() if title_el is not None else ""

            pub_types = [
                (pt.text or "").strip()
                for pt in art.findall("./MedlineCitation/Article/PublicationTypeList/PublicationType")
                if (pt.text or "").strip()
            ]

            comments_corrections = []
            for cc in art.findall("./MedlineCitation/CommentsCorrectionsList/CommentsCorrections"):
                rtype = cc.attrib.get("RefType", "")
                if rtype in IMPORTANT_REF_TYPES:
                    ref_src = (cc.findtext("RefSource") or "").strip()
                    ref_pmid = (cc.findtext("PMID") or "").strip()
                    note = (cc.findtext("Note") or "").strip()
                    comments_corrections.append(
                        {
                            "ref_type": rtype,
                            "ref_pmid": ref_pmid,
                            "ref_source": ref_src,
                            "note": note,
                        }
                    )

            results[pmid] = {
                "pmid": pmid,
                "pmcid": pmcid.upper(),
                "doi": doi,
                "title": title,
                "pub_types": pub_types,
                "comments_corrections": comments_corrections,
                "pubmed_xml_file": str(out_file.relative_to(dirs["root"])).replace("\\", "/"),
                "pubmed_xml_sha256": sha256_bytes(single_bytes),
                "pubmed_xml_bytes": len(single_bytes),
            }
        time.sleep(0.4)

    return results


def inspect_jats_xml(xml_bytes: bytes) -> dict[str, Any]:
    try:
        root = ET.fromstring(xml_bytes)
    except Exception:
        return {"valid_xml": False, "has_body": False, "body_chars": 0, "tables": 0, "supplements": []}
    bodies = root.findall(".//body")
    body_text = " ".join("".join(b.itertext()) for b in bodies)
    tables = len(root.findall(".//table-wrap"))
    supps = []
    for sm in root.findall(".//supplementary-material"):
        for attr_k, attr_v in sm.attrib.items():
            if attr_k.endswith("href") and attr_v:
                supps.append(attr_v)
        for media in sm.findall(".//media"):
            for attr_k, attr_v in media.attrib.items():
                if attr_k.endswith("href") and attr_v:
                    supps.append(attr_v)
    return {
        "valid_xml": True,
        "has_body": len(body_text.strip()) > 800,
        "body_chars": len(body_text.strip()),
        "tables": tables,
        "supplements": sorted(set(supps)),
    }


def fetch_pmc_jats(pmcid: str, dirs: dict[str, Path]) -> dict[str, Any] | None:
    num = re.sub(r"\D", "", pmcid)
    if not num:
        return None
    out_path = dirs["jats_xml"] / f"PMC{num}.xml"
    if out_path.exists() and out_path.stat().st_size > 1500:
        data = out_path.read_bytes()
        info = inspect_jats_xml(data)
        if info["valid_xml"]:
            return {
                "file": str(out_path.relative_to(dirs["root"])).replace("\\", "/"),
                "sha256": sha256_bytes(data),
                "size_bytes": len(data),
                **info,
            }

    url = (
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
        f"?db=pmc&id={num}&retmode=xml&email={urllib.parse.quote(CONTACT_EMAIL)}"
    )
    try:
        _, _, data = http_get(url, timeout=20)
        info = inspect_jats_xml(data)
        if info["valid_xml"] and len(data) > 1000:
            out_path.write_bytes(data)
            time.sleep(0.38)
            return {
                "file": str(out_path.relative_to(dirs["root"])).replace("\\", "/"),
                "sha256": sha256_bytes(data),
                "size_bytes": len(data),
                **info,
            }
    except Exception:
        time.sleep(0.38)
    return None


def query_unpaywall(doi: str) -> dict[str, Any] | None:
    if not doi:
        return None
    clean_doi = urllib.parse.quote(doi, safe="")
    url = f"https://api.unpaywall.org/v2/{clean_doi}?email={urllib.parse.quote(CONTACT_EMAIL)}"
    try:
        _, _, raw = http_get(url, timeout=10)
        data = json.loads(raw.decode("utf-8", errors="replace"))
        if not data.get("is_oa"):
            return None
        best = data.get("best_oa_location") or {}
        pdf_url = best.get("url_for_pdf")
        landing_url = best.get("url")
        for loc in data.get("oa_locations") or []:
            if not pdf_url and loc.get("url_for_pdf"):
                pdf_url = loc.get("url_for_pdf")
        return {
            "is_oa": True,
            "oa_status": data.get("oa_status", ""),
            "license": best.get("license") or "",
            "version": best.get("version") or "",
            "pdf_url": pdf_url or "",
            "url": landing_url or "",
        }
    except Exception:
        return None


def try_download_direct(slug: str, urls_to_try: list[str], dirs: dict[str, Path]) -> dict[str, Any] | None:
    for u in urls_to_try:
        if not u:
            continue
        # Skip plain pubmed abstract pages or raw doi.org redirects that routinely 403 without OA
        if "pubmed.ncbi.nlm.nih.gov" in u:
            continue
        try:
            _, ctype, data = http_get(u, timeout=15, browser_ua=True)
        except Exception:
            continue

        if data.startswith(b"%PDF-") and len(data) > 5000:
            pdf_file = dirs["pdf"] / f"{slug}.pdf"
            pdf_file.write_bytes(data)
            txt_file = dirs["pdf_text"] / f"{slug}.txt"
            has_txt = run_pdftotext(pdf_file, txt_file)
            return {
                "format": "pdf",
                "file": str(pdf_file.relative_to(dirs["root"])).replace("\\", "/"),
                "text_extract_file": str(txt_file.relative_to(dirs["root"])).replace("\\", "/") if has_txt else "",
                "sha256": sha256_bytes(data),
                "size_bytes": len(data),
                "downloaded_from": u,
            }

        if not is_bot_challenge(data) and len(data) > 12000 and (b"<html" in data[:1000].lower() or b"<!doctype html" in data[:1000].lower() or b"<article" in data[:1000].lower()):
            ext = "xml" if b"<article" in data[:1500].lower() and b"<html" not in data[:1000].lower() else "html"
            target_dir = dirs["jats_xml"] if ext == "xml" else dirs["html"]
            out_file = target_dir / f"{slug}.{ext}"
            out_file.write_bytes(data)
            return {
                "format": ext,
                "file": str(out_file.relative_to(dirs["root"])).replace("\\", "/"),
                "sha256": sha256_bytes(data),
                "size_bytes": len(data),
                "downloaded_from": u,
            }
    return None


def match_recovered_cache(card_meta: dict[str, Any], dirs: dict[str, Path]) -> dict[str, Any] | None:
    rec = dirs["recovered"]
    if not rec.exists():
        return None
    mapping = {
        "efsa": "research-cache-c/efsa.html",
        "ng20": "research-cache/nice-ng20-recommendations-20261107.html",
        "fisher-2017": "research-cache/fisher-pmc-full.xml",
    }
    cid = card_meta["id"].lower()
    for key, rel in mapping.items():
        if key in cid:
            cand = rec / rel
            if cand.exists() and cand.stat().st_size > 1000:
                return {
                    "format": "recovered_cache",
                    "file": str(cand.relative_to(dirs["root"])).replace("\\", "/"),
                    "sha256": sha256_file(cand),
                    "size_bytes": cand.stat().st_size,
                }
    return None


def harvest_all(vault_dir: Path, originals_dir: Path, only_filter: str = "") -> dict[str, Any]:
    dirs = ensure_dirs(originals_dir)
    src_dir = vault_dir / "07 Научная база" / "Источники"
    cards = sorted(src_dir.glob("*.md"))
    if only_filter:
        cards = [c for c in cards if only_filter.lower() in c.name.lower()]

    metas = [extract_card_metadata(c) for c in cards]
    print(f"[1/4] Extracted metadata from {len(metas)} cards. Fetching PubMed XML batches...")
    pm_map = fetch_pubmed_batches([m["pmid"] for m in metas if m["pmid"]], dirs)
    print(f"      Retrieved {len(pm_map)} canonical PubMed XML records.")

    manifest_items: list[dict[str, Any]] = []
    errata_alerts: list[dict[str, Any]] = []

    full_body_jats_count = 0
    pdf_count = 0
    html_count = 0

    print("[2/4] Harvesting full-text PMC JATS XML, Unpaywall OA PDFs, and official regulator docs...")
    for idx, m in enumerate(metas, 1):
        cid = m["id"]
        slug = re.sub(r"[^A-Za-z0-9_-]+", "_", cid).strip("_")[:80]
        pmid = m["pmid"]
        pm_info = pm_map.get(pmid, {})

        pmcid = m["pmcid"] or pm_info.get("pmcid", "")
        doi = m["doi"] or pm_info.get("doi", "")

        # Record errata / retractions / comments
        ccs = pm_info.get("comments_corrections") or []
        if ccs:
            errata_alerts.append(
                {
                    "id": cid,
                    "card_file": m["card_file"],
                    "pmid": pmid,
                    "doi": doi,
                    "events": ccs,
                }
            )

        best_original: dict[str, Any] | None = None

        # 1. Try PMC JATS XML first whenever PMCID exists
        if pmcid:
            jats = fetch_pmc_jats(pmcid, dirs)
            if jats and jats.get("has_body"):
                best_original = {
                    "storage_kind": "jats_xml_full_body",
                    "pmcid": pmcid,
                    **jats,
                }
                full_body_jats_count += 1

        # 2. Check recovered cache if still no full text
        if not best_original:
            rec_hit = match_recovered_cache(m, dirs)
            if rec_hit:
                best_original = {
                    "storage_kind": "recovered_full_original",
                    **rec_hit,
                }
                html_count += 1

        # 3. Try official PDF/HTML URLs (NICE, TGA, Bookshelf, etc.) or Unpaywall OA PDF
        oa_info = None
        if not best_original:
            candidate_urls: list[str] = []
            # Prioritize explicit PDF links in card (e.g., NICE evidence PDF, regulator pages)
            for u in m["urls"]:
                ul = u.lower()
                if any(dom in ul for dom in ["nice.org.uk", "tga.gov.au", "ncbi.nlm.nih.gov/books/", "bsg.org.uk", ".pdf"]):
                    candidate_urls.append(u)

            oa_info = query_unpaywall(doi) if doi else None
            if oa_info:
                if oa_info.get("pdf_url"):
                    candidate_urls.insert(0, oa_info["pdf_url"])
                if oa_info.get("url") and oa_info["url"] not in candidate_urls:
                    candidate_urls.append(oa_info["url"])

            if candidate_urls:
                dl = try_download_direct(slug, candidate_urls[:3], dirs)
                if dl:
                    if dl["format"] == "pdf":
                        best_original = {"storage_kind": "pdf_with_text" if dl.get("text_extract_file") else "pdf_raw", **dl}
                        pdf_count += 1
                    else:
                        best_original = {"storage_kind": f"official_{dl['format']}", **dl}
                        html_count += 1

        entry = {
            "id": cid,
            "card_file": m["card_file"],
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "nbk_id": m["nbk_id"],
            "pubmed_xml": pm_info.get("pubmed_xml_file", ""),
            "pubmed_xml_sha256": pm_info.get("pubmed_xml_sha256", ""),
            "pub_types": pm_info.get("pub_types", []),
            "unpaywall_oa": oa_info,
            "full_original": best_original,
            "comments_corrections": ccs,
        }
        manifest_items.append(entry)
        if idx % 20 == 0 or idx == len(metas):
            print(f"      Processed {idx}/{len(metas)} cards (JATS={full_body_jats_count}, PDF={pdf_count}, HTML/Cache={html_count})")

    manifest = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_cards": len(manifest_items),
        "summary": {
            "pubmed_xml_saved": len(pm_map),
            "full_body_jats_xml": full_body_jats_count,
            "open_pdfs_saved": pdf_count,
            "official_html_or_cache_saved": html_count,
            "total_with_full_local_original": full_body_jats_count + pdf_count + html_count,
            "cards_with_errata_or_comments": len(errata_alerts),
        },
        "items": manifest_items,
    }

    manifest_path = dirs["root"] / "originals-manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    # Write Errata & Comment-in Radar report
    errata_json_path = dirs["errata"] / "errata-report.json"
    errata_json_path.write_text(json.dumps(errata_alerts, ensure_ascii=False, indent=2), encoding="utf-8")

    md_lines = [
        "# Радар исправлений, ретракций и писем редактору (PubMed CommentsCorrections)",
        "",
        f"- Всего проверено карточек: **{len(manifest_items)}** (с PMID: **{len(pm_map)}**)",
        f"- Карточек с отметками `ErratumIn` / `RetractionIn` / `CommentIn` / `UpdateIn`: **{len(errata_alerts)}**",
        "",
        "| Карточка | PMID | Тип события | Источник ссылки | PMID события |",
        "|---|---|---|---|---|",
    ]
    for al in errata_alerts:
        for ev in al["events"]:
            md_lines.append(
                f"| `{al['card_file']}` | `{al['pmid']}` | **{ev['ref_type']}** | {ev['ref_source']} | `{ev['ref_pmid'] or '—'}` |"
            )
    (dirs["errata"] / "errata-report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print("[3/4] Saved originals-manifest.json and errata-radar/errata-report.md")
    print("[4/4] Summary:", json.dumps(manifest["summary"], ensure_ascii=False))
    return manifest


def fetch_single_ad_hoc(args: argparse.Namespace) -> None:
    dirs = ensure_dirs(Path(args.originals_dir))
    if args.pmid:
        pm = fetch_pubmed_batches([args.pmid], dirs)
        info = pm.get(args.pmid, {})
        print("PubMed XML:", json.dumps(info, ensure_ascii=False, indent=2))
        pmcid = args.pmcid or info.get("pmcid", "")
        if pmcid:
            jats = fetch_pmc_jats(pmcid, dirs)
            print("PMC JATS:", json.dumps(jats, ensure_ascii=False, indent=2))
    elif args.pmcid:
        jats = fetch_pmc_jats(args.pmcid, dirs)
        print("PMC JATS:", json.dumps(jats, ensure_ascii=False, indent=2))
    if args.url:
        slug = re.sub(r"[^A-Za-z0-9_-]+", "_", args.slug or args.pmid or args.doi or "adhoc")[:80]
        dl = try_download_direct(slug, [args.url], dirs)
        print("Direct download:", json.dumps(dl, ensure_ascii=False, indent=2))


def main() -> None:
    ap = argparse.ArgumentParser(description="SafeAndrew 2.0 Evidence Harvester & Errata Radar")
    ap.add_argument("--vault-dir", default=str(DEFAULT_VAULT))
    ap.add_argument("--originals-dir", default=str(DEFAULT_ORIGINALS))
    ap.add_argument("--filter", default="", help="Substring filter on card filename")
    ap.add_argument("--pmid", default="", help="Ad-hoc single PMID fetch for subagents")
    ap.add_argument("--pmcid", default="", help="Ad-hoc single PMCID fetch for subagents")
    ap.add_argument("--doi", default="", help="Ad-hoc single DOI lookup")
    ap.add_argument("--url", default="", help="Ad-hoc direct PDF/HTML URL download")
    ap.add_argument("--slug", default="", help="Filename slug for ad-hoc download")
    args = ap.parse_args()

    if args.pmid or args.pmcid or args.url:
        fetch_single_ad_hoc(args)
    else:
        harvest_all(Path(args.vault_dir), Path(args.originals_dir), only_filter=args.filter)


if __name__ == "__main__":
    main()
