# Mikeses Mobile Report Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Vytvořit a veřejně publikovat samostatný, mobilní HTML report s dříve zpracovanými statistikami kanálu `mikeses`.

**Architecture:** Nový izolovaný Git repozitář obsahuje jeden statický `index.html` s inline CSS a progresivně vylepšeným vanilla JavaScriptem. Obsah funguje bez JavaScriptu; GitHub Pages poskytuje finální HTTPS adresu. Původní aplikace ani databáze logů se nemění.

**Tech Stack:** HTML5, CSS3, vanilla JavaScript, Python stdlib `unittest`/`html.parser`, Chromium pro reálnou responzivní kontrolu, Git a GitHub CLI.

**Spec:** `docs/superpowers/specs/2026-12-08-mikeses-chat-report-design.md`

## Global Constraints

- Výstup je samostatný `index.html` bez externích runtime závislostí a bez analytiky návštěvnosti.
- Layout musí fungovat od 320 px, bez horizontálního overflow a s dotykovými cíli alespoň 44 × 44 px.
- Neuploaduje se databáze ani surové logy; nesmí se změnit nesouvisející soubory v pracovním stromu KickLogsUI.
- Statistické počty se nesmí vydávat za redakční „tituly“; u subjektivních kategorií zůstane jasná metodika a kontextové upozornění.
- Nový veřejný repozitář bude `Hammanek/mikeses-chat-report`, nasazení přes GitHub Pages z větve `main`, cesty `/`.

## Review Focus

- Nezlomitelné přezdívky, dlouhé citace a URL musí na 320 px zalamovat; ověří mobilní browser test v Tasku 2.
- Bez JavaScriptu musí být vidět celý obsah a nativní `<details>` musí zůstat ovladatelné; ověří strukturální test v Tasku 1 a browser kontrola v Tasku 2.
- Nepodporované Web Share/clipboard API nesmí rozbít sdílení; stránka nabídne viditelný permalink a stavovou zprávu, ověří test v Tasku 2.
- Klávesnicí musí být dostupná navigace, rozbalovací bloky i tlačítko sdílení; focus a reduced-motion ověří Task 2.
- Slova jako „incel“ nebo „úchylák“ nesmí být prezentována jako prokázaná diagnóza; kontext a absenci jednoznačného incela ověří obsahové testy v Tasku 1.

---

### Task 1: Statický obsah a strukturální smlouva

**Files:**
- Create: `C:\Users\jkrat\AppData\Local\Temp\opencode\mikeses-chat-report\index.html`
- Create: `C:\Users\jkrat\AppData\Local\Temp\opencode\mikeses-chat-report\tests\test_report.py`
- Create: `C:\Users\jkrat\AppData\Local\Temp\opencode\mikeses-chat-report\README.md`

**Interfaces:**
- Consumes: Schválený design a výsledky předchozí analýzy.
- Produces: Sekce `#prehled`, `#prasata`, `#incel`, `#urazky`, `#statistiky`, `#bany`, `#metodika`; permalink `https://hammanek.github.io/mikeses-chat-report/`; sdílecí odkazy s `#` kotvami používanými Taskem 2.

- [ ] **Step 1: Inicializovat izolovaný repozitář a napsat selhávající strukturální testy**

`unittest` pomocí `html.parser` ověří `lang="cs"`, viewport, jeden `<main>`, všechny sedm ID sekcí, jeden `<h1>`, logické pořadí nadpisů, nativní `<details>`, externě nezávislé zdroje, odkaz na metodiku a text upozornění. Dále ověří klíčová čísla (např. 611 tisíc zpráv, `Spankyvole` 72, `nicoto9` 8) a větu, že jednoznačný incel v logu prokázán nebyl.

- [ ] **Step 2: Spustit testy a ověřit očekávané selhání**

Run: `python -m unittest discover -s tests -v`
Expected: FAIL, protože `index.html` zatím neexistuje.

- [ ] **Step 3: Vytvořit kompletní sémantický obsah reportu**

V `index.html` uvést stručné hlavní verdikty, kontextové upozornění, číselné žebříčky a redakční kategorie z předchozí odpovědi. Citace skrýt do nativních `<details>` s významnými `<summary>`; nepřidávat další obvinění, účty z opt-out seznamu ani nové statistiky. README popíše statický charakter, lokální spuštění a nasazení.

- [ ] **Step 4: Ověřit strukturální testy**

Run: `python -m unittest discover -s tests -v`
Expected: PASS pro všechny testy.

- [ ] **Step 5: Commit**

```bash
git add index.html README.md tests/test_report.py
git commit -m "feat: add accessible report content"
```

### Task 2: Mobilní vzhled a progresivní interakce

**Files:**
- Modify: `C:\Users\jkrat\AppData\Local\Temp\opencode\mikeses-chat-report\index.html`
- Modify: `C:\Users\jkrat\AppData\Local\Temp\opencode\mikeses-chat-report\tests\test_report.py`

**Interfaces:**
- Consumes: Sekce a permalink z Tasku 1.
- Produces: Responzivní inline CSS; `#share-button` používající `navigator.share`, potom `navigator.clipboard.writeText(REPORT_URL)`, s čitelným permalink fallbackem; `#share-status` s `aria-live="polite"`; žádnou novou veřejnou funkci.

- [ ] **Step 1: Přidat selhávající testy interakční smlouvy**

Rozšířit `test_report.py` o přítomnost `#share-button`, `#share-status`, `prefers-reduced-motion`, `:focus-visible`, `viewport-fit=cover`, `REPORT_URL` a pravidel pro bezpečné zalamování dlouhého obsahu.

- [ ] **Step 2: Ověřit selhání nových testů**

Run: `python -m unittest discover -s tests -v`
Expected: FAIL na dosud chybějících stylech a sdílecích prvcích.

- [ ] **Step 3: Implementovat mobilní design a sdílení**

Použít tmavé neutrální pozadí, jeden zelený akcent, systémové fonty, výraznou hierarchii a karty místo širokých desktopových tabulek. Navigace bude vodorovně rolovatelná bez vytvoření overflow celé stránky; obsah zůstane čitelný i bez JavaScriptu. Přidat Web Share API, clipboard fallback, textový permalink a `aria-live` výsledek bez blokujícího `alert()`.

- [ ] **Step 4: Spustit jednotkové testy**

Run: `python -m unittest discover -s tests -v`
Expected: PASS pro všechny testy.

- [ ] **Step 5: Ověřit reálný browser**

Spustit pouze lokální HTTP server pro oddělený report a v Chromium ověřit šířky 320 × 568, 390 × 844, 768 × 1024 a 1280 × 800: žádný `document.documentElement.scrollWidth > clientWidth`, viditelný úvod i metodika, funkční `<details>`, navigace klávesnicí a sdílení/fallback. Pořídit mobilní screenshot a zkontrolovat kontrast, přetečení dlouhého obsahu, 44px dotykové cíle a reduced-motion. Při `prefers-reduced-motion: reduce` nesmí být žádná nepodstatná animace.

- [ ] **Step 6: Commit**

```bash
git add index.html tests/test_report.py
git commit -m "feat: polish mobile layout and sharing"
```

### Task 3: Publikování a kontrola veřejného výsledku

**Files:**
- Modify: `C:\Users\jkrat\AppData\Local\Temp\opencode\mikeses-chat-report\README.md`
- Publish: veřejný `Hammanek/mikeses-chat-report`, GitHub Pages

**Interfaces:**
- Consumes: Dva lokální commity s úspěšnými testy z Tasků 1–2.
- Produces: Veřejná URL `https://hammanek.github.io/mikeses-chat-report/`.

- [ ] **Step 1: Zkontrolovat finální obsah a historii**

Run: `python -m unittest discover -s tests -v` a `git status --short`
Expected: všechny testy PASS; pracovní strom čistý.

- [ ] **Step 2: Vytvořit veřejný repozitář a pushnout pouze report**

Run: `gh repo create Hammanek/mikeses-chat-report --public --source=. --remote=origin --push`
Expected: nový repozitář vzdáleně obsahuje `main` se soubory reportu, nikoli databázi či jiné projekty.

- [ ] **Step 3: Povolit GitHub Pages**

Run: `gh api --method POST repos/Hammanek/mikeses-chat-report/pages -f 'source[branch]=main' -f 'source[path]=/'`
Expected: API potvrdí konfiguraci Pages z `main` a `/`.

- [ ] **Step 4: Doplnit README o veřejnou adresu a commitnout dokumentaci**

Použít pouze finální URL/metodu nasazení, bez tokenů a provozních údajů. Pushnout samostatný dokumentační commit.

- [ ] **Step 5: Ověřit veřejnou stránku**

Po dokončení Pages deploymentu načíst `https://hammanek.github.io/mikeses-chat-report/`, vyžadovat HTTP 200, správný český titulek a skutečně vykreslený obsah v mobilním Chromium. Prověřit HTTPS sdílení a jednu kotvu, například `#statistiky`. Žádné tvrzení o úspěšném publikování bez těchto výstupů.
