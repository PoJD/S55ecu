# Nezávislá kontrola

Stav k 1. 1. 2027 — první externí audit čeká na zadání. Codex spravuje obsah a připravuje opravy. Claude má později provést nezávislou kontrolu. Auditorovi se automaticky neposílají žádná data.

## Reprodukce

1. Zaznamenat přesný commit pomocí `git rev-parse HEAD`. Vymezit otázku podle [metodiky](diagnostika.md).
2. Uvést, jaké podklady jsou skutečně dostupné. Zvlášť označit soukromé originály, které auditor neviděl.
3. Přepočítat tvrzení z dostupných vstupů a spustit `python3 -m unittest discover -s tests -v`. Pro každý závěr popsat důkazy i omezení. Syntetický test ověřuje chování programu.
4. U každého nálezu uvést konkrétní místo, dopad a postup nezávislého ověření. Po opravě zopakovat kontrolu na novém commitu. Nevydávat neověřitelný údaj za potvrzený.

## První kontrolní otázky

- Souhlasí přiřazení grafů D1 a D2 s [technickým profilem](podklady.md)? Zůstává slot 3 bez měření na brzdě?
- Rozlišuje [plán](plan.md) preferovaný slot 3 od požadovaného ještě plynulejšího projevu?
- Zůstávají hlášené redukce podle převodu oddělené od měřeného momentu a nastavení jednotlivých slotů?
- Lze testy zopakovat bez soukromých souborů a síťového připojení?
- Je rozlišena hlavička CSV, přítomnost použitelných vzorků a skutečný diagnostický závěr?
- Dokáže nástroj odlišit souhrnnou korekci od jednotlivých válců a nezaměnit běžný předstih za korekci?
- Neobsahuje veřejný diff původní data, soukromé odkazy nebo identifikátory?

## Šablona nálezu

| Pole | Obsah |
|---|---|
| ID a rozsah | A001, oblast, kontrolovaný SHA, soubor a oddíl |
| Tvrzení | Jedno ověřitelné tvrzení |
| Důkaz | Zdroj, postup reprodukce, očekávaný a skutečný výsledek |
| Dopad | Co by se změnilo v závěru nebo rozhodnutí |
| Verdikt | Potvrzeno / rozpor / nelze ověřit |
| Vypořádání | Odpověď správce, případný opravný SHA a výsledek opakované kontroly |
