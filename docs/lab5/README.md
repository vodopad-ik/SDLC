# Лабораторная работа № 5 — Моделирование динамического поведения системы Elor на языке UML

**Проект:** «Система синхронного перевода для созвонов» (**Elor C++**, `C++23 / Qt 6.8 LTS`, Windows 11)  
**Автор:** Бышкало Владислав Павлович, студент гр. 450503  
**Дисциплина:** Жизненный цикл разработки программного обеспечения (ЖЦРПО)  
**Ветка Git:** `lab5-uml`

---

## Навигация по материалам ЛР № 5

| Артефакт | Файл | Назначение |
|---|---|---|
| Глоссарий проекта | [`glossary.md`](glossary.md) | Единый табличный словарь терминов предметной области Elor |
| Дополнительные спецификации | [`supplementary-specs.md`](supplementary-specs.md) | Общие ограничения производительности, приватности, DWM и отказоустойчивости |
| Описания актёров и прецедентов | [`use-cases.md`](use-cases.md) | Краткие роли 4 актёров и полные потоки событий для `UC-01`–`UC-09` |
| Диаграмма вариантов использования | [`uml/use-case.puml`](uml/use-case.puml) / [`uml/use-case.png`](uml/use-case.png) | Актёры, границы системы Elor, связи ассоциации, `<<include>>`, `<<extend>>` и обобщения |
| Диаграмма активности (`AD-01`) | [`uml/activity.puml`](uml/activity.puml) / [`uml/activity.png`](uml/activity.png) | Поток обработки аудиофреймов WASAPI → Silero VAD → Gemini Live → Never-Erase |
| Диаграмма состояний (`SM-01`) | [`uml/state-machine.puml`](uml/state-machine.puml) / [`uml/state-machine.png`](uml/state-machine.png) | Жизненный цикл сессии перевода (`CallSession`) и переподключение при обрыве сети |
| Диаграмма последовательности (`SD-01`) | [`uml/sequence.puml`](uml/sequence.puml) / [`uml/sequence.png`](uml/sequence.png) | Обмен сообщениями между UI, ядром WASAPI, Silero VAD и клиентом Gemini (`alt`-фрагмент) |
| Обновлённый SDD | [`../../sdd/sdd.md`](../../sdd/sdd.md) | Раздел динамического представления системы (ссылки и пояснения к UML-моделям) |
| Архитектурное решение | [`../../adr/0007-uml-dynamic-behavior.md`](../../adr/0007-uml-dynamic-behavior.md) | Обоснование выбора набора диаграмм, связей UML и текстового формата PlantUML |

---

## Воспроизводимая генерация изображений

Исходные тексты всех четырёх диаграмм хранятся в каталоге `docs/lab5/uml/` вместе с общим файлом оформления [`_style.iuml`](uml/_style.iuml). При наличии локально установленных PlantUML и Graphviz (или через Kroki API) изображения формируются из корня репозитория командой:

```bash
plantuml -tpng -charset UTF-8 docs/lab5/uml/*.puml
plantuml -tpdf -charset UTF-8 docs/lab5/uml/*.puml
```
