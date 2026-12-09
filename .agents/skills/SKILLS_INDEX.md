# Указатель инструкций агентов SafeAndrew

## Начальный маршрут

1. Прочитать `AGENTS.md`.
2. Для короткой capture-only записи питания/питья/стомы/симптомов/самочувствия без запроса анализа использовать специальный короткий маршрут из `AGENTS.md` и `system/voice-food-stoma-capture-contract.md`.
3. Для остальных задач прочитать `system/repo-context.yaml`, `00 Главная.md` и `system/medical-domains.yaml`.
4. Открыть нужный `STATUS.md`, если задача относится к медицинскому направлению.
5. Выбрать профильную действующую инструкцию (`SKILL.md` + проверочные сценарии `ACCEPTANCE.md`) по виду задачи ниже.

## Действующие инструкции

| Задача | Операционная инструкция (`SKILL.md`) | Проверочные сценарии (`ACCEPTANCE.md`) |
|---|---|---|
| Быстрая capture-only запись питания, стомы, симптомов и самочувствия | `.agents/skills/capture-food-stoma-entry/SKILL.md` | `.agents/skills/capture-food-stoma-entry/ACCEPTANCE.md` |
| Добавление научного источника, производного разбора и тематического синтеза | `.agents/skills/build-scientific-library-document/SKILL.md` | `.agents/skills/build-scientific-library-document/ACCEPTANCE.md` |
| Канонический перенос первичного медицинского документа в `02 Первичные документы/ГГГГ/` | `.agents/skills/import-medical-document/SKILL.md` | `.agents/skills/import-medical-document/ACCEPTANCE.md` |
| Доказательный разбор лабораторных анализов с 7 методологическими фильтрами | `.agents/skills/analyze-laboratory-result/SKILL.md` | `.agents/skills/analyze-laboratory-result/ACCEPTANCE.md` |
| Проверка и фальсификация этиологической гипотезы (`Falsification Matrix`) | `.agents/skills/research-medical-hypothesis/SKILL.md` | `.agents/skills/research-medical-hypothesis/ACCEPTANCE.md` |
| Обновление схемы лекарств в `06` с 5-ступенчатым фильтром безопасности (илеостома, `CIPO`, `Romberg+`) | `.agents/skills/update-medication-plan/SKILL.md` | `.agents/skills/update-medication-plan/ACCEPTANCE.md` |
| Подготовка 5-минутного профильного врачебного досье в `10 Врачи и приёмы/` (двойная витрина GitHub + Obsidian) | `.agents/skills/prepare-doctor-brief/SKILL.md` | `.agents/skills/prepare-doctor-brief/ACCEPTANCE.md` |
| Аналитический разбор дневников питания, стомы и самочувствия `09` (строго по запросу анализа) | `.agents/skills/daily-health-review/SKILL.md` | `.agents/skills/daily-health-review/ACCEPTANCE.md` |

## Планируемые инструкции

Все `8` запланированных базовых инструкций `SafeAndrew 2.0` выпущены, снабжены проверочными сценариями `ACCEPTANCE.md` и переведены в действующий контур (`0` незакрытых заглушек).

> [!NOTE]
> При расширении набора инструкций каждая новая папка в `.agents/skills/<skill-name>/` должна содержать пару `SKILL.md` + `ACCEPTANCE.md` и проходить строгую проверку `tools/validate_vault.py --strict`.
