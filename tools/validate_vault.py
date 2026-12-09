#!/usr/bin/env python3
"""
SafeAndrew 2.0 — Автоматический валидатор целостности хранилища и сборщик evidence-index.json.

Проверяет (0 внешних pip-зависимостей, стандартная библиотека Python 3):
1. Наличие и корректность YAML-свойств (`id`, `ntype`, `status`, `updated`) во всех активных документах базы.
2. Глобальную уникальность машинных `id` по всему репозиторию.
3. Целостность внутренних ссылок Obsidian `[[Файл#Якорь|Текст]]` и стандартных относительных
   Markdown-ссылок `[Текст](путь.md)` (для веб-витрины GitHub), а также изоляцию исторического контура
   `99 Архив/` от активных боевых разделов (`ARCHIVE_LEAK`).
4. При флаге `--include-archive` — валидность YAML frontmatter, глобальную уникальность `id`,
   строгий статус `status: archived` и наличие баннера `> [!WARNING]` во всех файлах `99 Архив/`.
5. Отсутствие случайных дублей `DOI` и `PMID` среди карточек `07 Научная база/Источники/`.
6. Собирает (при флаге `--write-index`) единый машиночитаемый граф `07 Научная база/evidence-index.json`,
   индексирующий исключительно активный боевой контур (без `99 Архив/`).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any

DEFAULT_VAULT = Path(r"D:\Codex+opencode_new\Proect_C_O\SafeAndrew")
DEFAULT_ORIGINALS = Path(r"D:\Codex+opencode_new\Proect_C_O\SafeAndrew-Originals")

ARCHIVE_DIR_NAME = "99 Архив"

SKIP_YAML_PREFIXES = (
    ".agents/",
    "docs/",
    "tools/",
    "templates/",
)
SKIP_YAML_ROOT_FILES = {
    "AGENTS.md",
    "README.md",
}

ARCHIVE_LINK_ALLOWLIST = {
    "README.md",
    "00 Главная.md",
    "AGENTS.md",
    "system/AI_AGENT_ENTRYPOINT.md",
    ".agents/skills/research-medical-hypothesis/SKILL.md",
}


def is_immutable_historical_record(rel: str) -> bool:
    return (
        (rel.startswith("02 Первичные документы/") and rel != "02 Первичные документы/README.md")
        or (rel.startswith("01 Медицинская картина/") and "со слов пациента" in rel)
        or rel.startswith("09 Ежедневный контроль/")
        or rel.startswith("07 Научная база/Источники/")
        or (rel.startswith("07 Научная база/Производные/") and rel != "07 Научная база/Производные/README.md")
    )


def _is_within(path: Path, root: Path) -> bool:
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def parse_frontmatter(text: str) -> tuple[bool, dict[str, Any]]:
    if not text.startswith("---"):
        return False, {}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return False, {}
    fm: dict[str, Any] = {}
    current_list_key: str | None = None
    for line in parts[1].splitlines():
        if not line.strip() or line.strip().startswith("#"):
            continue
        m_list = re.match(r"^\s*-\s+(.*)$", line)
        if m_list and current_list_key:
            if not isinstance(fm.get(current_list_key), list):
                fm[current_list_key] = []
            fm[current_list_key].append(m_list.group(1).strip().strip('"').strip("'"))
            continue
        m_kv = re.match(r"^([A-Za-z0-9_]+)\s*:\s*(.*)$", line)
        if m_kv:
            k, v = m_kv.group(1), m_kv.group(2).strip()
            if v == "":
                fm[k] = ""
                current_list_key = k
            else:
                fm[k] = v.strip('"').strip("'")
                current_list_key = None
    return True, fm


def strip_code_fences(text: str) -> str:
    # Remove fenced code blocks and inline code so example [[Файл]] templates don't trigger false alarms
    no_fences = re.sub(r"```.*?```", "", text, flags=re.S)
    no_inline = re.sub(r"`[^`\n]+`", "", no_fences)
    return no_inline


def classify_reading_depth(card_name: str, text: str, fm: dict[str, Any] | None = None) -> str:
    if "выдержки.md" in card_name:
        return "legacy_extract"
    if fm:
        rd = str(fm.get("reading_depth", "")).strip().lower()
        if rd in ("full_text", "targeted_sections", "full_or_sections"):
            return "full_or_sections"
        if rd in ("abstract_only", "abstract_or_snippets", "abstract"):
            return "abstract_or_snippets"
    low = text.lower()
    m_comp = re.search(r"полнота[^:\n]*:\*\*\s*([^\n]+)", low)
    cline = m_comp.group(1) if m_comp else ""
    if any(w in cline for w in ["фрагмент", "аннотац", "abstract", "частичн", "неполн", "индексирован", "ограничен"]) or any(
        w in low
        for w in [
            "только аннотац",
            "только abstract",
            "abstract-only",
            "abstract only",
            "ограничен аннотац",
            "pubmed abstract",
            "по аннотации",
            "abstract/highlights",
            "только метаданные и аннотац",
            "полный текст недоступен",
            "полный текст не получен",
            "не получен полный",
            "полный текст не прочитан",
            "403",
            "проверка браузера",
            "проверку браузера",
            "не заявляется как изученный",
        ]
    ):
        return "abstract_or_snippets"
    return "full_or_sections"


def validate_and_index(
    vault_dir: Path,
    originals_dir: Path,
    write_index: bool = False,
    include_archive: bool = False,
) -> tuple[int, dict[str, Any]]:
    vault_dir = vault_dir.resolve()
    archive_dir = vault_dir / ARCHIVE_DIR_NAME
    archive_root = archive_dir.resolve()

    md_files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(vault_dir):
        dirnames[:] = [
            d
            for d in dirnames
            if d not in (".git", ".obsidian", "__pycache__", ".workpack", ARCHIVE_DIR_NAME)
        ]
        for fn in filenames:
            if fn.endswith(".md"):
                md_files.append(Path(dirpath) / fn)
    md_files.sort()

    archive_md_files: list[Path] = []
    if archive_dir.exists():
        for dirpath, dirnames, filenames in os.walk(archive_dir):
            dirnames[:] = [d for d in dirnames if d not in (".git", ".obsidian", "__pycache__", ".workpack")]
            for fn in filenames:
                if fn.endswith(".md"):
                    archive_md_files.append(Path(dirpath) / fn)
        archive_md_files.sort()

    # Build lookup maps for active Obsidian WikiLink resolution
    rel_no_ext_set: set[str] = set()
    rel_exact_set: set[str] = set()
    stem_map: dict[str, list[str]] = {}
    for p in md_files:
        rel = str(p.relative_to(vault_dir)).replace("\\", "/")
        rel_exact_set.add(rel)
        rel_no_ext = rel[:-3] if rel.endswith(".md") else rel
        rel_no_ext_set.add(rel_no_ext)
        rel_no_ext_set.add(rel_no_ext.lower())
        stem_map.setdefault(p.stem, []).append(rel)
        stem_map.setdefault(p.stem.lower(), []).append(rel)

    # Build lookup maps for isolated 99 Архив/ files
    archive_rel_set: set[str] = set()
    archive_no_ext_set: set[str] = set()
    archive_stem_map: dict[str, list[str]] = {}
    for p in archive_md_files:
        rel = str(p.relative_to(vault_dir)).replace("\\", "/")
        archive_rel_set.add(rel)
        archive_rel_set.add(rel.lower())
        rel_no_ext = rel[:-3] if rel.endswith(".md") else rel
        archive_no_ext_set.add(rel_no_ext)
        archive_no_ext_set.add(rel_no_ext.lower())
        if p.stem.lower() != "readme":
            archive_stem_map.setdefault(p.stem.lower(), []).append(rel)

    id_seen: dict[str, str] = {}
    duplicate_ids: list[tuple[str, str, str]] = []
    yaml_warnings: list[str] = []
    broken_wikilinks: list[tuple[str, str]] = []
    broken_mdlinks: list[tuple[str, str]] = []
    archive_leaks: list[tuple[str, str]] = []
    archive_errors: list[str] = []

    file_frontmatters: dict[str, dict[str, Any]] = {}
    file_texts: dict[str, str] = {}

    for p in md_files:
        rel = str(p.relative_to(vault_dir)).replace("\\", "/")
        txt = p.read_text(encoding="utf-8", errors="replace")
        file_texts[rel] = txt
        has_fm, fm = parse_frontmatter(txt)
        file_frontmatters[rel] = fm

        skip_yaml = rel in SKIP_YAML_ROOT_FILES or any(rel.startswith(pref) for pref in SKIP_YAML_PREFIXES) or rel.endswith("/README.md")
        if not skip_yaml:
            if not has_fm:
                yaml_warnings.append(f"{rel}: отсутствует YAML frontmatter")
            else:
                for req_k in ("id", "ntype", "status", "updated"):
                    if not fm.get(req_k):
                        yaml_warnings.append(f"{rel}: пустое или отсутствующее поле YAML '{req_k}'")

        doc_id = str(fm.get("id", "")).strip()
        if doc_id and not rel.startswith("templates/"):
            if doc_id in id_seen:
                duplicate_ids.append((doc_id, id_seen[doc_id], rel))
            else:
                id_seen[doc_id] = rel

        # Check WikiLinks (supporting Vault-root, stem-only, and relative-to-parent Obsidian paths)
        clean_txt = strip_code_fences(txt)
        for raw_wl in re.findall(r"\[\[([^\[\]\n]+)\]\]", clean_txt):
            target = raw_wl.split("|", 1)[0].split("#", 1)[0].strip()
            if not target:
                continue
            target_norm = target.replace("\\", "/")
            if target_norm.endswith(".md"):
                target_norm = target_norm[:-3]
            rel_candidate = (p.parent / (target_norm + ".md")).resolve()
            cand_in_archive = _is_within(rel_candidate, archive_root)
            explicit_archive_wl = (
                cand_in_archive
                or target_norm.lower() == ARCHIVE_DIR_NAME.lower()
                or target_norm.lower().startswith(ARCHIVE_DIR_NAME.lower() + "/")
                or ("/" + ARCHIVE_DIR_NAME.lower() + "/") in ("/" + target_norm.lower())
            )

            if explicit_archive_wl:
                exists_in_archive = (
                    (cand_in_archive and rel_candidate.is_file())
                    or target_norm in archive_no_ext_set
                    or target_norm.lower() in archive_no_ext_set
                    or any(
                        r.endswith("/" + target_norm) or r.endswith("/" + target_norm.lower())
                        for r in archive_no_ext_set
                    )
                )
                if not exists_in_archive:
                    broken_wikilinks.append((rel, raw_wl))
                elif rel not in ARCHIVE_LINK_ALLOWLIST:
                    archive_leaks.append((rel, f"[[{raw_wl}]]"))
                continue

            found_rel = rel_candidate.is_file() and not cand_in_archive
            found_suffix = any(r.endswith("/" + target_norm) or r.endswith("/" + target_norm.lower()) for r in rel_no_ext_set)
            if (
                not found_rel
                and not found_suffix
                and target_norm not in rel_no_ext_set
                and target_norm.lower() not in rel_no_ext_set
                and target_norm not in stem_map
                and target_norm.lower() not in stem_map
            ):
                stem_key = Path(target_norm).name.lower()
                if stem_key in archive_stem_map:
                    if not is_immutable_historical_record(rel):
                        archive_leaks.append((rel, f"[[{raw_wl}]]"))
                else:
                    broken_wikilinks.append((rel, raw_wl))

        # Check relative Markdown links [label](path.md)
        for m_md in re.finditer(r"(?<!!)\[[^\]]+\]\(([^)\n]+)\)", clean_txt):
            href = m_md.group(1).strip()
            if not href or href.startswith(("#", "http://", "https://", "mailto:", "file:")):
                continue
            href_path = urllib.parse.unquote(href.split("#", 1)[0]).strip()
            if not href_path:
                continue
            resolved = (p.parent / href_path).resolve()
            href_norm_low = href_path.replace("\\", "/").lower()
            res_in_archive = _is_within(resolved, archive_root)
            explicit_archive_md = (
                res_in_archive
                or href_norm_low == ARCHIVE_DIR_NAME.lower()
                or href_norm_low.startswith(ARCHIVE_DIR_NAME.lower() + "/")
                or ("/" + ARCHIVE_DIR_NAME.lower() + "/") in ("/" + href_norm_low + "/")
            )
            if explicit_archive_md:
                if not (res_in_archive and resolved.is_file()):
                    broken_mdlinks.append((rel, href))
                elif rel not in ARCHIVE_LINK_ALLOWLIST:
                    archive_leaks.append((rel, href))
                continue

            if not resolved.exists():
                broken_mdlinks.append((rel, href))

    if include_archive:
        for p in archive_md_files:
            arch_rel = str(p.relative_to(vault_dir)).replace("\\", "/")
            arch_txt = p.read_text(encoding="utf-8", errors="replace")
            has_fm, fm = parse_frontmatter(arch_txt)
            if not has_fm:
                archive_errors.append(f"{arch_rel}: отсутствует валидный YAML frontmatter")
            else:
                for req_k in ("id", "ntype", "status", "updated"):
                    if not str(fm.get(req_k, "")).strip():
                        archive_errors.append(f"{arch_rel}: пустое или отсутствующее поле YAML '{req_k}'")
                if fm.get("status") != "archived":
                    archive_errors.append(
                        f"{arch_rel}: статус YAML должен быть 'archived' (получено: '{fm.get('status')}')"
                    )
                arch_id = str(fm.get("id", "")).strip()
                if arch_id:
                    if arch_id in id_seen:
                        duplicate_ids.append((arch_id, id_seen[arch_id], arch_rel))
                        archive_errors.append(
                            f"{arch_rel}: дублирующийся YAML id '{arch_id}' (уже занят в {id_seen[arch_id]})"
                        )
                    else:
                        id_seen[arch_id] = arch_rel
            if "> [!WARNING]" not in arch_txt:
                archive_errors.append(f"{arch_rel}: отсутствует предупреждающий баннер '> [!WARNING]'")

    # Load SafeAndrew-Originals manifest if present
    orig_by_id: dict[str, dict[str, Any]] = {}
    orig_manifest_path = originals_dir / "originals-manifest.json"
    if orig_manifest_path.exists():
        try:
            om = json.loads(orig_manifest_path.read_text(encoding="utf-8"))
            for it in om.get("items", []):
                orig_by_id[it["id"]] = it
        except Exception as exc:
            print(f"[WARN] Could not parse originals-manifest.json: {exc}", file=sys.stderr)

    # Map Derived (Stage 2) and Topics (Stage 3) links back to Source Cards (Stage 1)
    src_rel_list = sorted([r for r in file_texts if r.startswith("07 Научная база/Источники/")])
    deriv_rel_list = sorted([r for r in file_texts if r.startswith("07 Научная база/Производные/") and not r.endswith("/README.md")])
    topic_rel_list = sorted([r for r in file_texts if r.startswith("07 Научная база/Темы/") and not r.endswith("/README.md")])

    card_by_stem: dict[str, str] = {Path(r).stem: r for r in src_rel_list}
    card_by_id: dict[str, str] = {}
    for r in src_rel_list:
        cid = str(file_frontmatters[r].get("id", "")).strip()
        if cid:
            card_by_id[cid] = r

    derived_for_card: dict[str, list[str]] = {r: [] for r in src_rel_list}
    deriv_to_cards: dict[str, list[str]] = {d: [] for d in deriv_rel_list}

    for d_rel in deriv_rel_list:
        d_txt = file_texts[d_rel]
        d_fm = file_frontmatters[d_rel]
        df_id = str(d_fm.get("derived_from", "")).strip()
        if df_id and df_id in card_by_id:
            c_rel = card_by_id[df_id]
            derived_for_card[c_rel].append(d_rel)
            deriv_to_cards[d_rel].append(c_rel)
        for wl in re.findall(r"\[\[([^\[\]\n]+)\]\]", d_txt):
            tgt = wl.split("|", 1)[0].split("#", 1)[0].strip().replace("\\", "/")
            if tgt.endswith(".md"):
                tgt = tgt[:-3]
            stem = Path(tgt).name
            if stem in card_by_stem:
                c_rel = card_by_stem[stem]
                if d_rel not in derived_for_card[c_rel]:
                    derived_for_card[c_rel].append(d_rel)
                if c_rel not in deriv_to_cards[d_rel]:
                    deriv_to_cards[d_rel].append(c_rel)

    topics_for_card: dict[str, list[str]] = {r: [] for r in src_rel_list}
    deriv_by_stem: dict[str, str] = {Path(d).stem: d for d in deriv_rel_list}
    for t_rel in topic_rel_list:
        t_txt = file_texts[t_rel]
        for wl in re.findall(r"\[\[([^\[\]\n]+)\]\]", t_txt):
            tgt = wl.split("|", 1)[0].split("#", 1)[0].strip().replace("\\", "/")
            if tgt.endswith(".md"):
                tgt = tgt[:-3]
            stem = Path(tgt).name
            if stem in card_by_stem:
                c_rel = card_by_stem[stem]
                if t_rel not in topics_for_card[c_rel]:
                    topics_for_card[c_rel].append(t_rel)
            elif stem in deriv_by_stem:
                d_rel = deriv_by_stem[stem]
                for c_rel in deriv_to_cards.get(d_rel, []):
                    if t_rel not in topics_for_card[c_rel]:
                        topics_for_card[c_rel].append(t_rel)

    # Check DOI & PMID duplicates and assemble evidence-index.json
    doi_seen: dict[str, list[str]] = {}
    pmid_seen: dict[str, list[str]] = {}
    index_records: list[dict[str, Any]] = []

    for c_rel in src_rel_list:
        txt = file_texts[c_rel]
        fm = file_frontmatters[c_rel]
        cid = str(fm.get("id") or Path(c_rel).stem)
        orig = orig_by_id.get(cid, {})

        doi = str(fm.get("doi") or orig.get("doi") or "").strip()
        if not doi:
            m_doi = re.search(r"\b(10\.\d{4,9}/[^\s\"'<>\]\)]+)", txt)
            if m_doi:
                doi = m_doi.group(1).rstrip(".,;")
        pmid = re.sub(r"\D", "", str(fm.get("pmid") or orig.get("pmid") or ""))
        if not pmid:
            m_pmid = re.search(r"PMID[:\s\*]+(\d{5,9})\b", txt, re.I)
            if m_pmid:
                pmid = m_pmid.group(1)

        if doi:
            doi_seen.setdefault(doi.lower(), []).append(c_rel)
        if pmid:
            pmid_seen.setdefault(pmid, []).append(c_rel)

        pmcid_list = re.findall(r"\bPMC\d{5,9}\b", txt, re.I)
        pmcid = orig.get("pmcid") or (pmcid_list[0].upper() if pmcid_list else "")
        nbk_list = re.findall(r"\bNBK\d{4,9}\b", txt, re.I)
        nbk_id = orig.get("nbk_id") or (nbk_list[0].upper() if nbk_list else "")

        depth = classify_reading_depth(Path(c_rel).name, txt, fm)
        full_orig = orig.get("full_original") or None

        card_sha_match = re.search(r"\b([0-9a-fA-F]{64})\b", txt)
        sha256_val = (full_orig or {}).get("sha256") or (card_sha_match.group(1).lower() if card_sha_match else "")
        size_val = (full_orig or {}).get("size_bytes") or None
        local_kind = (full_orig or {}).get("storage_kind") or ("pubmed_xml_only" if orig.get("pubmed_xml") else "none")

        upgrade_ready = bool(depth == "abstract_or_snippets" and full_orig is not None)
        ccs = orig.get("comments_corrections") or []

        m_h1 = re.search(r"^#\s+(.+)$", txt, re.M)
        title = m_h1.group(1).strip() if m_h1 else Path(c_rel).stem

        rec = {
            "id": cid,
            "card_path": c_rel,
            "title": title,
            "authors": str(fm.get("authors", "")),
            "organization": str(fm.get("organization", "")),
            "year": str(fm.get("year", "")),
            "language": str(fm.get("language", "en")) or "en",
            "doi": doi,
            "pmid": pmid,
            "pmcid": pmcid,
            "nbk_id": nbk_id,
            "source_url": str(fm.get("source_url", "")),
            "card_reading_depth": depth,
            "local_original_available": full_orig is not None,
            "local_original_format": local_kind,
            "original_sha256": sha256_val,
            "original_size_bytes": size_val,
            "upgrade_ready_from_local_vault": upgrade_ready,
            "errata_and_comments": ccs,
            "derived_paths": sorted(derived_for_card[c_rel]),
            "topic_paths": sorted(topics_for_card[c_rel]),
        }
        index_records.append(rec)

    dup_dois = {k: v for k, v in doi_seen.items() if len(v) > 1}
    dup_pmids = {k: v for k, v in pmid_seen.items() if len(v) > 1}

    index_payload = {
        "schema_version": 2,
        "repository": "AndrewVerhoturov1/SafeAndrew",
        "stats": {
            "total_vault_markdown_files": len(md_files),
            "source_cards": len(src_rel_list),
            "derived_reviews": len(deriv_rel_list),
            "topic_syntheses": len(topic_rel_list),
            "reading_depth_full_or_sections": sum(1 for r in index_records if r["card_reading_depth"] == "full_or_sections"),
            "reading_depth_abstract_or_snippets": sum(1 for r in index_records if r["card_reading_depth"] == "abstract_or_snippets"),
            "local_full_originals_verified_sha256": sum(1 for r in index_records if r["local_original_available"]),
            "abstract_cards_now_upgrade_ready": sum(1 for r in index_records if r["upgrade_ready_from_local_vault"]),
            "cards_with_pubmed_errata_or_comments": sum(1 for r in index_records if r["errata_and_comments"]),
        },
        "sources": sorted(index_records, key=lambda x: x["id"]),
    }

    if write_index:
        out_idx = vault_dir / "07 Научная база" / "evidence-index.json"
        out_idx.write_text(json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[WRITE] Wrote {out_idx} ({len(index_records)} sources)")

    print("=== SafeAndrew Vault Validation Report ===")
    print(f"Markdown files scanned : {len(md_files)}")
    if include_archive:
        print(f"Archive MD files       : {len(archive_md_files)} (errors: {len(archive_errors)})")
    else:
        print(f"Archive MD files       : {len(archive_md_files)} (isolated; pass --include-archive to validate)")
    print(f"Unique IDs             : {len(id_seen)} (duplicates: {len(duplicate_ids)})")
    print(f"YAML warnings          : {len(yaml_warnings)}")
    print(f"Broken [[WikiLinks]]   : {len(broken_wikilinks)}")
    print(f"Broken Markdown links  : {len(broken_mdlinks)}")
    print(f"Archive leaks          : {len(archive_leaks)}")
    print(f"Duplicate DOIs         : {len(dup_dois)}")
    print(f"Duplicate PMIDs        : {len(dup_pmids)}")
    print("Index stats            :", json.dumps(index_payload["stats"], ensure_ascii=False))

    for did, f1, f2 in duplicate_ids[:15]:
        print(f"  [DUP ID] {did}: {f1} <-> {f2}")
    for w in yaml_warnings[:15]:
        print(f"  [YAML] {w}")
    for src_f, wl in broken_wikilinks[:20]:
        print(f"  [BROKEN WIKILINK] {src_f} -> [[{wl}]]")
    for src_f, ml in broken_mdlinks[:20]:
        print(f"  [BROKEN MDLINK]   {src_f} -> ({ml})")
    for src_f, lnk in archive_leaks[:20]:
        print(f"  [ARCHIVE_LEAK] {src_f} -> {lnk}")
    for ae in archive_errors[:20]:
        print(f"  [ARCHIVE_ERROR] {ae}")
    for d, fls in dup_dois.items():
        print(f"  [DUP DOI]  {d}: {fls}")
    for p, fls in dup_pmids.items():
        print(f"  [DUP PMID] {p}: {fls}")

    hard_errors = (
        len(duplicate_ids)
        + len(broken_wikilinks)
        + len(broken_mdlinks)
        + len(archive_leaks)
        + len(dup_dois)
        + len(dup_pmids)
        + len(archive_errors)
    )
    return (1 if hard_errors > 0 else 0), index_payload


def main() -> None:
    ap = argparse.ArgumentParser(description="SafeAndrew 2.0 Vault Validator & Evidence Index Builder")
    ap.add_argument("--vault-dir", default=str(DEFAULT_VAULT))
    ap.add_argument("--originals-dir", default=str(DEFAULT_ORIGINALS))
    ap.add_argument("--write-index", action="store_true", help="Write 07 Научная база/evidence-index.json")
    ap.add_argument("--strict", action="store_true", help="Return non-zero exit code on broken links or duplicate IDs")
    ap.add_argument(
        "--include-archive",
        action="store_true",
        help="Also validate YAML frontmatter, unique IDs, status: archived, and warning banner in 99 Архив/",
    )
    args = ap.parse_args()

    code, _ = validate_and_index(
        Path(args.vault_dir),
        Path(args.originals_dir),
        write_index=args.write_index,
        include_archive=args.include_archive,
    )
    if args.strict and code != 0:
        sys.exit(code)


if __name__ == "__main__":
    main()
