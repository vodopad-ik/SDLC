# Лабораторная работа № 6 — Моделирование статической структуры системы на языке UML

Настоящий каталог содержит материалы лабораторной работы № 6 по проекту **«Система синхронного перевода для созвонов (Elor C++)»**.

## Состав материалов
- **Векторные диаграммы UML 2.5 (PDF и PNG):** [`uml/`](uml/)
  - [`uml/class.pdf`](uml/class.pdf) / [`uml/class.png`](uml/class.png) — диаграмма классов `CD-01` (трёхуровневая архитектура: `OverlayWindow`, `TranslationCoordinator`, `IAudioSource` / `WasapiLoopbackSource`, `SileroVadDetector`, `ISttProvider` / `GeminiLiveClient`, `AudioChunk`, `CallSession`, `TurnSegment`, `«enumeration» SpeakerRole`).
  - [`uml/component.pdf`](uml/component.pdf) / [`uml/component.png`](uml/component.png) — диаграмма компонентов `CMP-01` (двухпроцессное разделение `«subsystem» elor-app` и `«subsystem» elor-engine` с шиной `IControlRpc (WS JSON-RPC)` и внешними портами `Windows WASAPI`, `ONNX & Local Disk`, `Gemini Live API`).
  - [`uml/deployment.pdf`](uml/deployment.pdf) / [`uml/deployment.png`](uml/deployment.png) — диаграмма развёртывания `DEP-01` (сквозная топология `Сервер ВКС` → `Рабочая станция Windows 11 x64` → `Google Cloud`, среды `UI Process` и `Core Process`, связи `«manifest»`, хранилища `DPAPI Vault` и `Локальный диск`).
  - [`uml/generate_diagrams.py`](uml/generate_diagrams.py) — воспроизводимый генератор векторных диаграмм UML 2.5.
- **Обновлённое описание архитектуры (SDD v1.2, раздел 9):** [`../../sdd/sdd.md`](../../sdd/sdd.md)
- **Протокол архитектурного решения (ADR-0008):** [`../../adr/0008-uml-static-structure.md`](../../adr/0008-uml-static-structure.md)

## Воспроизведение диаграмм
```bash
python docs/lab6/uml/generate_diagrams.py
```
