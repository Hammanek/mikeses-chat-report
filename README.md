# Mikeses Chat Report

Samostatná mobilní statická stránka s humorným, datově podloženým přehledem projevů v chatu kanálu Mikeses za období 22. 8.–8. 12. 2026.

## Obsah repozitáře

- `index.html` — kompletní report s inline CSS a postupně vylepšeným vanilla JavaScriptem.
- `tests/test_report.py` — strukturální kontroly dokumentu bez externích závislostí.
- `docs/` — schválený návrh a implementační plán.

Repozitář neobsahuje databázi ani surové chatové logy. Report rozlišuje automaticky spočítané kategorie od subjektivních redakčních titulů a nepředstavuje chatové projevy jako diagnózy skutečných osob.

## Lokální spuštění

Stránku lze otevřít přímo jako `index.html`, nebo spustit jednoduchý lokální server:

```powershell
python -m http.server 8080
```

Poté otevřít `http://localhost:8080`.

## Testy

Vyžadují pouze Python standardní knihovnu:

```powershell
python -m unittest discover -s tests -v
```

## Veřejný report a publikování

Report je dostupný na **[hammanek.github.io/mikeses-chat-report](https://hammanek.github.io/mikeses-chat-report/)**.

Stránka se publikuje z kořene větve `main` pomocí GitHub Pages s vynuceným HTTPS. Úprava se nasadí pushnutím souboru `index.html` do této větve.
