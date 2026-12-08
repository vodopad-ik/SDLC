# Лабораторная работа № 6 — Моделирование статической структуры системы на языке UML

Настоящий каталог содержит материалы лабораторной работы № 6 по проекту **«Система синхронного перевода для созвонов (Elor C++)»**.

## Состав материалов
- **Векторные диаграммы UML 2.5 (PDF и PNG):** [`uml/`](uml/)
  - [`uml/class.pdf`](uml/class.pdf) / [`uml/class.png`](uml/class.png) — диаграмма классов сквозного тракта перевода (8 классификаторов, интерфейсная реализация `WasapiAudioCapture ..|> IAudioCaptureService`, зависимость `«create»`, композиция `CallSession 1 ◆── 0..* TurnSegment`).
  - [`uml/component.pdf`](uml/component.pdf) / [`uml/component.png`](uml/component.png) — диаграмма компонентов подсистемы `«subsystem» Elor` (7 внутренних и 2 внешних компонента, порты, сборочные соединители `ball-and-socket`).
  - [`uml/deployment.pdf`](uml/deployment.pdf) / [`uml/deployment.png`](uml/deployment.png) — диаграмма развёртывания (`Windows 11 Workstation (x64)`, двухпроцессные среды `elor-engine.exe` и `elor-app.exe`, артефакты, связи `«manifest»`, локальное хранилище `DPAPI / Disk`, `Google Cloud` и `Сервер ВКС`).
  - [`uml/generate_diagrams.py`](uml/generate_diagrams.py) — воспроизводимый генератор векторных диаграмм UML 2.5.
- **Обновлённое описание архитектуры (SDD v1.2, раздел 9):** [`../../sdd/sdd.md`](../../sdd/sdd.md)
- **Протокол архитектурного решения (ADR-0008):** [`../../adr/0008-uml-static-structure.md`](../../adr/0008-uml-static-structure.md)

## Воспроизведение диаграмм
```bash
python docs/lab6/uml/generate_diagrams.py
```
