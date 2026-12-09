---
id: derived-w2-reg-orphanet-2026-snn-canvas-rfc1-ru
ntype: scientific-review
status: active
updated: 2026-12-09
source_kind: derived-structured-extract
source_stage: 2
derived_from:
  - source-w2-reg-orphanet-2026-snn-canvas-rfc1-card
language: ru
confidence: orphadata-api-verified
tags:
  - Orphanet
  - Orphadata
  - ORPHA-504476
  - ORPHA-208984
  - ORPHA-208989
  - ORPHA-208999
  - CANVAS
  - RFC1
  - sensory-ganglionopathy
  - nomenclature-audit
---

# Orphanet-Orphadata 2026 — официальные паспорта спектра CANVAS-RFC1 (ORPHA:504476) и приобретённых сенсорных ганглионопатий (ORPHA:208984 / 208989 / 208999) с исправлением ошибочных кодов — русский разбор

> [!IMPORTANT]
> **Этап 2: структурированный авторский русский разбор официальных JSON-снимков `api.orphadata.com`, не оригинал.**
> Карточка первоисточника этапа 1: [[07 Научная база/Источники/Orphanet-Orphadata 2026 — номенклатурные паспорта сенсорных ганглионопатий и спектра CANVAS-RFC1 — карточка источника]].
> Разбор выполнен `2026-12-09` по неизменяемым файлам `orphadata_orpha_504476.json` (`15 275` байт), `orphadata_orpha_208984.json` (`2 695` байт), `orphadata_orpha_208989.json` (`3 351` байт), `orphadata_orpha_208999.json` (`10 722` байта), `orphadata_orpha_36388.json` (`6 259` байт), а также контрольным снимкам `orphadata_orpha_97355.json` (`14 909` байт) и `orphadata_orpha_567548.json` (`14 587` байт).

## 1. Критическая верификация кодов Orphanet (защита от ошибок кодирования во врачебных документах и ИИ-запросах)

Прямой запрос к официальному REST API `api.orphadata.com` выявил и устранил **две критические номенклатурные коллизии**, которые часто встречаются в предварительных списках и ответах языковых моделей:

| Проверявшийся код `ORPHA` | Что ошибочно предполагалось в предварительном запросе | Что РЕАЛЬНО находится под этим кодом в `Orphadata (2026-06-23)` | ИСТИННЫЙ официальный код `Orphanet` для целевой болезни |
|---|---|---|---|
| `ORPHA:97355` | *Acquired / idiopathic sensory neuronopathy* | **`Caribbean parkinsonism`** (*Atypical parkinsonism in the Caribbean / Guadeloupe*, `ICD-10: G20+ / F02.3*`, `27` признаков `HPO` паркинсонизма и деменции!) | **`ORPHA:208984`** (*Acquired sensory ganglionopathy*, син. *Acquired sensory neuronopathy*), включающая **`ORPHA:208989`** (*Non-paraneoplastic sensory ganglionopathy*) и **`ORPHA:208999`** (*Paraneoplastic sensory ganglionopathy*) |
| `ORPHA:567548` | *CANVAS / RFC1 spectrum* | **`Idiopathic steroid-resistant nephrotic syndrome`** (*Idiopathic SRNS*, `ICD-10: N04.8`, `ICD-11: GB41`, протеинурия и фокально-сегментарный гломерулосклероз!) | **`ORPHA:504476`** (*Cerebellar ataxia with neuropathy and bilateral vestibular areflexia syndrome — CANVAS*, ген **`RFC1`**, `OMIM: 614575`) |

> [!CAUTION]
> **Практическое правило для всех документов `SafeAndrew`:** в любых направлениях в референс-центры, генетические лаборатории и `ERN` (`EURO-NMD`, `ERN-RND`) никогда не использовать `ORPHA:97355` или `ORPHA:567548`; указывать строго верифицированные коды **`ORPHA:208984` / `ORPHA:208989` / `ORPHA:208999`** и **`ORPHA:504476`**!

## 2. Паспорт `ORPHA:504476` (*CANVAS / RFC1*)

- **Официальное название и синонимы:** *Cerebellar ataxia with neuropathy and bilateral vestibular areflexia syndrome* (`CANVAS`, `CABV syndrome`, *Cerebellar ataxia with bilateral vestibulopathy syndrome*).
- **Коды и ген:** `ICD-10: G11.2`, `OMIM: 614575`, `MONDO: 0044720`, `UMLS: C3281223`, `MeSH: C000726747`, `MedDRA: 10078216`; единственный курированный ген в карточке — **`RFC1`** (*Disease-causing germline mutation(s) in*); наследование **аутосомно-рецессивное**, дебют **`Adult, Elderly`**, распространённость в старой оценке `< 1 / 1 000 000` (фактически по геномным когортам 2019–2026 гг. — одна из самых частых причин взрослой атактической ганглионопатии).
- **Клиническое определение и 16 признаков `HPO` в Orphadata:** триада поздно дебютирующей мозжечковой дисфункции, двусторонней вестибулярной арефлексии (нарушение вестибулоокулярного рефлекса `VOR`) и сенсорной нейропатии/ганглионопатии, с **вариабельными признаками хронического спастического кашля и вегетативной дисфункции (*autonomic dysfunction*)** — включая ортостатические, урологические и гастроинтестинальные проявления. В профиле `HPO` частыми (`79–30%`) указаны атаксия походки, прогрессирующая атаксия, дисметрия, арефлексия, дизартрия и нарушения вибрационной/проприоцептивной чувствительности.

## 3. Ветвь приобретённых сенсорных ганглионопатий (`ORPHA:208984` → `208989` и `208999`)

1. **`ORPHA:208984` (*Acquired sensory ganglionopathy*, син. *Acquired sensory neuronopathy*, `MONDO:0016172`, `UMLS:C5679794`):** зонтичная категория всех приобретённых поражений первичных чувствительных нейронов `DRG`.
2. **`ORPHA:208989` (*Non-paraneoplastic sensory ganglionopathy*, заменила устаревший код `ORPHA:208994`):** охватывает дизиммунные (при болезни Шегрена, аутоиммунном гепатите, целиакии, `anti-AGO / anti-FGFR3`), идиопатические воспалительные, токсические (платина, пиридоксин/B6) и поствирусные ганглионопатии; примечательно, что при поиске в Orphadata по термину *Autoimmune autonomic ganglionopathy* база устанавливает перекрёстную ассоциацию `Referred to` именно с `ORPHA:208989`.
3. **`ORPHA:208999` (*Paraneoplastic sensory ganglionopathy*, син. *Paraneoplastic sensory neuronopathy*, `ICD-10: G60.8`, **`ICD-11: 8E4A.1`**, `MONDO:0016174`, `UMLS:C5679792`, входит в группу `ORPHA:36388` *Paraneoplastic neurologic syndrome*, где рецензентами Orphanet выступали **Pr Jean-Christophe Antoine и Pr Jérôme Honnorat**):** содержит `22` фенотипических признака `HPO` частоты `79–30%` — атаксия походки, положительный симптом Ромберга, дисметрия, дисдиадохокинез, дискоординация, выпадение сухожильных рефлексов, нарушение вибрационной и температурной чувствительности, парестезии и нейропатическая боль; в описании `ORPHA:36388` прямо отмечено частое сочетание паранеопластической **сенсорной нейронопатии (`SSN`)** и **хронической гастроинтестинальной псевдообструкции (`CGP`)** (классический синдром `anti-Hu`)!
