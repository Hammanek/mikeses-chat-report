# Mikeses chat report — mobilní HTML a veřejné publikování

## Záměr

Převést dříve ověřený český přehled kontroverzních a humorných kategorií z kanálu `mikeses` do samostatné webové stránky, kterou si lidé pohodlně přečtou a sdílejí především na mobilu.

## Cíle

- Jeden samostatný `index.html` bez externích runtime závislostí, který funguje i offline po stažení.
- Mobilní čtení od šířky 320 px, bezpečné dotykové cíle, srozumitelná typografie a přístupná navigace.
- Tmavý Kick-styl, výherní karty, číselné žebříčky, rozbalovací citace a rychlá navigace mezi sekcemi.
- Tlačítko pro sdílení veřejné adresy; obsahové upozornění, že kategorie popisují projevy v chatu, nikoli diagnózy skutečných osob.
- Veřejná a stabilní adresa přes GitHub Pages, vhodná k okamžitému sdílení.

## Necíle a omezení

- Neuploaduje se databáze, surové logy ani žádná osobní data nad rámec už vybraných veřejných přezdívek a citací.
- Nezasahuje se do nesouvisejících změn v pracovním stromu KickLogsUI ani do jeho aplikace.
- Nevzniká redakční systém, backend, automatická aktualizace reportu ani analytika návštěvnosti.
- Numerické kategorie musí zůstat oddělené od redakčních humorných „titulů“, aby se statistické počty nemíchaly se subjektivním hodnocením.
- Stránka nemá tvrdit, že existence několika sexistických poznámek dokazuje incel ideologii autora.

## Zvažované přístupy

1. **Nový veřejný repozitář + GitHub Pages:** stabilní URL, jednoduchá pozdější úprava a transparentní zdroj stránky. Vyžaduje veřejný repozitář s HTML reportem.
2. **Anonymní file-hosting:** rychlý jednorázový upload bez repozitáře, ale slabší kontrola dostupnosti a nejisté přímé vykreslení HTML.

Uživatel zvolil a schválil **GitHub Pages**, stejně jako navrženou samostatnou mobilní single-file podobu.

## Realizace

- Vytvořit oddělený pracovní adresář mimo současný repozitář, v něm samostatný `index.html` s inline CSS a minimálním vanilla JavaScriptem.
- Použít obsah a čísla z předchozí analýzy přibližně 611 tisíc zpráv z období 22. 8.–8. 12. 2026; nepřepočítávat ani nerozšiřovat nálezy bez potřeby.
- Stránka bude mít úvodní shrnutí vítězů, hlavní žebříček, samostatnou sexismus/incel sekci, statistiky urážek, další zajímavé rysy, bany a metodiku.
- Validovat HTML, ověřit interakce, sdílení, klávesovou obsluhu a vizuální layout v reálném Chromium pro mobilní i desktopovou šířku.
- Vytvořit nový veřejný GitHub repozitář, pushnout pouze soubory reportu, povolit GitHub Pages a ověřit veřejnou URL včetně HTTP odpovědi a vykreslení.

## Svoboda implementátora

Přesné rozložení karet, barevné odstíny a drobné mikrointerakce může implementátor doladit podle čitelnosti a výsledků mobilní kontroly. Obsahová opatrnost, responzivita a veřejný funkční odkaz jsou povinné.
