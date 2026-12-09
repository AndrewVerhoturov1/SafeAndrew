---
id: source-w2-reg-clinicaltrials-2026-mngie-mitochondrial-card
ntype: scientific-review
status: active
updated: 2026-12-09
source_kind: controlled-source-card
source_stage: 1
original_immutable: true
selection_mode: full
source_storage: external-private
source_file: "intl-wave2/trials-orphanet/clinicaltrials_mngie_mitochondrial_gi.json"
source_url: "https://clinicaltrials.gov/api/v2/studies"
source_sha256: "e0bed3a5aca35b7c9c60894f90e5e889b71832923d306e69477342738083eb6a"
source_size_bytes: 368939
retrieved: 2026-12-09
organization: "U.S. National Library of Medicine (NLM / NIH) — ClinicalTrials.gov Registry API v2"
authors: "ClinicalTrials.gov API v2 Registry Snapshot (16 NCT protocols from MNGIE / mitochondrial GI search)"
year: 2026
version: "ClinicalTrials.gov API v2 immutable JSON snapshot (2026-12-09, 16 studies)"
doi: ""
pmid: ""
isbn: ""
language: "en"
license: "Public domain / NLM ClinicalTrials.gov Terms and Conditions; неизменяемый JSON-снимок в локальном сейфе"
---

# ClinicalTrials.gov 2026 — срез клинических испытаний при MNGIE и митохондриальных синдромах — карточка источника

> [!DANGER]
> **ЭТА КАРТОЧКА НЕ ЯВЛЯЕТСЯ ОРИГИНАЛОМ.**
> Неизменяемый JSON-снимок `ClinicalTrials.gov API v2` (`16` протоколов) хранится без изменений в локальном сейфе `SafeAndrew-Originals`. Регистрация протокола в реестре не доказывает клиническую эффективность изучаемого вмешательства.

## 1. Неизменяемый оригинал

- **Тип хранения:** `external-private`
- **Исходное имя файла:** `intl-wave2/trials-orphanet/clinicaltrials_mngie_mitochondrial_gi.json`
- **Точное местоположение / URL:** `https://clinicaltrials.gov/api/v2/studies`
- **Дата получения / доступа:** `2026-12-09`
- **Размер, байт:** `368939`
- **SHA-256:** `e0bed3a5aca35b7c9c60894f90e5e889b71832923d306e69477342738083eb6a`
- **Проверка целостности:** `совпадает`
- **Полнота полученного источника:** `полный` (все `16` протоколов поискового среза, включая `resultsSection` для `NCT02023866`, `NCT02473445`, `NCT01280643` и причины закрытия `whyStopped`)
- **Язык оригинала:** `en`

## 2. Паспорт источника

- **Полное название:** *ClinicalTrials.gov API v2 Snapshot — Mitochondrial Neurogastrointestinal Encephalomyopathy (MNGIE) and Mitochondrial GI Disorders (`16` registered clinical studies).*
- **Авторы / редакторы:** Спонсоры и исследовательские центры: Columbia University (`Michio Hirano / NAMDC`), University of Cambridge, IRCCS Bologna, Hospital Universitari Vall d'Hebron, LMU Klinikum Munich (`GENOMIT`), St George's University of London, University of Minnesota, Entrada Therapeutics, Amgen и др.
- **Организация:** U.S. National Library of Medicine (`ClinicalTrials.gov`)
- **Тип источника:** `other` (контролируемый снимок международного реестра клинических испытаний)
- **Год:** `2026`
- **Версия / издание:** API v2 snapshot от `2026-12-09` (`16` исследований)
- **DOI:** —
- **PMID:** —
- **ISBN:** —
- **Официальная страница публикации:** `https://clinicaltrials.gov/`
- **Лицензия / режим доступа:** Открытый государственный реестр NLM/NIH

## 3. Режим отбора этапа 1

- **Режим:** `full`
- **Рабочий файл этапа 1:** `intl-wave2/trials-orphanet/clinicaltrials_mngie_mitochondrial_gi.json`
- **SHA-256 рабочей версии:** `e0bed3a5aca35b7c9c60894f90e5e889b71832923d306e69477342738083eb6a`
- **Количество исключённых блоков:** `0`

### Журнал исключений

| Что исключено | Страницы / раздел | Почему заведомо неприменимо | Подтверждающий факт |
|---|---|---|---|
| — | — | Исключения в исходном JSON не применялись (`selection_mode: full`); `3` онкологических испытания экспрессии опухолевой тимидинфосфорилазы (`NCT00156312`, `NCT00264446`, `NCT01280643`), попавшие в API-поиск по ключевому ферменту `Thymidine Phosphorylase`, сохранены в оригинале и явно отмаркированы как нерелевантный поисковый шум на этапе 2 | — |

## 4. Техническое состояние источника

- Валидный UTF-8 JSON (`368 939` байт) со всеми `16` протоколами.

## 5. Зачем источник добавлен

Документирует реальное состояние мировых клинических разработок при `MNGIE` и наследственных митохондриальных болезнях: почему были отозваны/остановлены протоколы эритроцит-инкапсулированной тимидинфосфорилазы (`EE-TP`, `NCT03866954` — *WITHDRAWN*, коммерческий партнёр), аллогенной ТГСК у М. Хирано (`NCT02427178` — *WITHDRAWN*, слабый набор), когорты Entrada (`NCT04245917` — *SUSPENDED*) и цистеамина битартрата `RP103` (`NCT02473445` — *TERMINATED due to lack of efficacy in RP103-MITO-001*), а также какие центры сегодня активно ведут естественную историю `MNGIE` и глобальные митохондриальные регистры (Кембридж, Колумбийский университет, Болонья, Барселона, Мюнхен `GENOMIT`).

## 6. Проверка этапа 1

- [x] канонический оригинал доступен без изменений;
- [x] исходное имя/URL записаны точно;
- [x] сохранённый текст этапа 1 не переводился, не исправлялся и не перефразировался;
- [x] сокращения не применялись (`full`);
- [x] журнал исключений заполнен (`0` удалений);
- [x] остановленные испытания и причины `whyStopped` сохранены полностью;
- [x] карточка отделена от оригинала;
- [x] SHA-256 реально вычислен и проверен побитово;
- [x] права на хранение соблюдены.

## 7. Производные документы этапа 2

- [[07 Научная база/Производные/ClinicalTrials.gov 2026 — срез клинических испытаний при MNGIE и митохондриальных синдромах — русский разбор]]

## 8. Связанные темы этапа 3

- [[07 Научная база/Темы/Мировые реестры Orphanet и ClinicalTrials — карта исследовательских центров, биомаркеров и изучаемых терапий]]

## 9. Версии и замены

- **Предыдущая версия:** нет
- **Следующая версия:** неизменяемый срез на `2026-12-09`
- **Заменяет / supersedes:** нет
- **Заменена / superseded_by:** нет
