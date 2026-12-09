---
id: source-w2-reg-orphanet-2026-cipo-mngie-allgrove-card
ntype: scientific-review
status: active
updated: 2026-12-09
source_kind: controlled-source-card
source_stage: 1
original_immutable: true
selection_mode: full
source_storage: external-private
source_file: "intl-wave2/trials-orphanet/orphadata_orpha_2978.json"
source_url: "https://api.orphadata.com/"
source_sha256: "b8d1cec5028a5215888ad03f4886691c11882f2c75ea10a90dab77e1b128968b"
source_size_bytes: 11230
retrieved: 2026-12-09
organization: "INSERM US14 — Orphanet / Orphadata Science (ELIXIR Core Data Resource)"
authors: "Orphanet / Orphadata Curated Nomenclature, Genes, Epidemiology, Natural History & HPO Phenotypes"
year: 2026
version: "Orphadata REST API v1 snapshots (release 2026-06-23, retrieved 2026-12-09: ORPHA:2978, ORPHA:298, ORPHA:869)"
doi: ""
pmid: ""
isbn: ""
language: "en"
license: "Creative Commons Attribution 4.0 International (CC-BY-4.0, Orphadata Science); неизменяемые JSON-снимки в локальном сейфе"
---

# Orphanet-Orphadata 2026 — номенклатурные паспорта CIPO (ORPHA:2978), MNGIE (ORPHA:298) и синдрома Олгроува (ORPHA:869) — карточка источника

> [!DANGER]
> **ЭТА КАРТОЧКА НЕ ЯВЛЯЕТСЯ ОРИГИНАЛОМ.**
> Неизменяемые официальные JSON-снимки REST API `api.orphadata.com` хранятся без изменений в локальном сейфе `SafeAndrew-Originals`.

## 1. Неизменяемый оригинал

- **Тип хранения:** `external-private`
- **Исходные файлы в локальном сейфе (`api.orphadata.com`, все 5 таблиц API: `cross-referencing`, `associated-genes`, `epidemiology`, `natural_history`, `phenotypes`):**
  1. Основной файл: `intl-wave2/trials-orphanet/orphadata_orpha_2978.json` (*ORPHA:2978 — Chronic intestinal pseudoobstruction syndrome*) — `11230` байт, `SHA-256`: `b8d1cec5028a5215888ad03f4886691c11882f2c75ea10a90dab77e1b128968b`;
  2. Сопутствующий файл: `intl-wave2/trials-orphanet/orphadata_orpha_298.json` (*ORPHA:298 — Mitochondrial neurogastrointestinal encephalomyopathy [MNGIE]*) — `30816` байт, `SHA-256`: `a6ee2659bcdd523f0260754564bbce2f0993e627b31654254984f226b16cdbee`;
  3. Сопутствующий файл: `intl-wave2/trials-orphanet/orphadata_orpha_869.json` (*ORPHA:869 — Triple A syndrome / Allgrove syndrome*) — `25341` байт, `SHA-256`: `f3ba7a28357860031d2866daf41136c748cb74dfdf50e918d12bcde96859c60d`.
- **Точное местоположение / URL:** `https://api.orphadata.com/` (`https://www.orpha.net/en/disease/detail/2978`, `https://www.orpha.net/en/disease/detail/298`, `https://www.orpha.net/en/disease/detail/869`)
- **Дата получения / доступа:** `2026-12-09`
- **Размер основного файла, байт:** `11230` (`+ 30816` и `25341` байт)
- **SHA-256 основного файла:** `b8d1cec5028a5215888ad03f4886691c11882f2c75ea10a90dab77e1b128968b`
- **Проверка целостности:** `совпадает` (все три файла проверены побитово)
- **Полнота полученного источника:** `полный` (полные ответы всех 5 эндпоинтов официального API Orphadata)
- **Язык оригинала:** `en`

## 2. Паспорт источника

- **Полное название:** *Orphanet / Orphadata Official Rare Disease Profiles: ORPHA:2978 (Chronic intestinal pseudoobstruction syndrome), ORPHA:298 (Mitochondrial neurogastrointestinal encephalomyopathy), and ORPHA:869 (Triple A / Allgrove syndrome).*
- **Авторы / редакторы:** Экспертный кураторский консорциум `Orphanet / INSERM US14`
- **Организация:** INSERM US14 — Orphanet / Orphadata Science (`ELIXIR Core Data Resource` & `Global Core Biodata Resource`)
- **Тип источника:** `other` (официальная международная номенклатурно-генетическая и фенотипическая онтология редких болезней)
- **Год:** `2026`
- **Версия / издание:** Релиз базы Orphadata `2026-06-23` (выгружен `2026-12-09`)
- **DOI:** —
- **PMID:** —
- **ISBN:** —
- **Официальная страница публикации:** `https://api.orphadata.com/`
- **Лицензия / режим доступа:** `CC-BY-4.0`

## 3. Режим отбора этапа 1

- **Режим:** `full`
- **Рабочий файл этапа 1:** `intl-wave2/trials-orphanet/orphadata_orpha_2978.json` (+ `orphadata_orpha_298.json`, `orphadata_orpha_869.json`)
- **SHA-256 рабочей версии:** `b8d1cec5028a5215888ad03f4886691c11882f2c75ea10a90dab77e1b128968b`
- **Количество исключённых блоков:** `0`

### Журнал исключений

| Что исключено | Страницы / раздел | Почему заведомо неприменимо | Подтверждающий факт |
|---|---|---|---|
| — | — | Исключения не применялись (`selection_mode: full`) | — |

## 4. Техническое состояние источника

- Три чистых детерминированных UTF-8 JSON-снимка (`11 230`, `30 816` и `25 341` байт) напрямую из официального REST API `api.orphadata.com` (без HTML-заглушек антибот-фильтра веб-витрины `www.orpha.net`).

## 5. Зачем источник добавлен

Обеспечивает точную международную кодировку (`ORPHA`, `ICD-10`, `ICD-11`, `OMIM`, `MONDO`, `GARD`, `UMLS`), частотно-взвешенные фенотипические профили `HPO` и **расширенные списки причинных генов 2026 года**, критически дополняющие старые обзоры: для спектра **`MNGIE (ORPHA:298)`** помимо `TYMP`, `POLG` и `RRM2B` официально включён ген митохондриальной ДНК-лигазы III **`LIG3`** (`OMIM:619780`), а для спектра **синдрома Олгроува / Triple A (`ORPHA:869`)** помимо `AAAS` официально включены фенокопии ахалазии-алакримии-нейродегенерации **`GMPPA`** (`OMIM:615510`) и **`TRAPPC11`**!

## 6. Проверка этапа 1

- [x] канонические оригиналы доступны без изменений;
- [x] исходные имена/URL записаны точно;
- [x] сохранённый текст этапа 1 не переводился, не исправлялся и не перефразировался;
- [x] сокращения не применялись (`full`);
- [x] журнал исключений заполнен (`0` удалений);
- [x] карточка отделена от оригинала;
- [x] SHA-256 реально вычислены и проверены побитово;
- [x] лицензия `CC-BY-4.0` зафиксирована.

## 7. Производные документы этапа 2

- [[07 Научная база/Производные/Orphanet-Orphadata 2026 — номенклатурные паспорта CIPO MNGIE и синдрома Олгроува — русский разбор]]

## 8. Связанные темы этапа 3

- [[07 Научная база/Темы/Мировые реестры Orphanet и ClinicalTrials — карта исследовательских центров, биомаркеров и изучаемых терапий]]
- [[07 Научная база/Темы/Ахалазия и неврологические нарушения — синдром Олгроува]]

## 9. Версии и замены

- **Предыдущая версия:** нет
- **Следующая версия:** релиз Orphadata `2026-06-23`
- **Заменяет / supersedes:** нет
- **Заменена / superseded_by:** нет
