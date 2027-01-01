# Jak posoudit použitelnost logu BM3

## 1. Identifikace a časová osa

K originálu mimo veřejný repozitář ulož zdroj, verzi exportu, jednotky a známé podmínky záznamu. Pro porovnávání používej anonymní označení. Čas aktualizace souboru sám nedokládá verzi softwaru při měření.

Zkontroluj první a poslední čas, pořadí vzorků, duplicity, dlouhé mezery, prázdné sloupce a konstantní kanály. Čas v sekundách a milisekundách před spojením synchronizuj. U duplicitních signálů nejprve ověř jejich zdroj a jednotky.

## 2. Výběr signálů podle otázky

| Oblast | Vhodné signály | Častá chyba |
|---|---|---|
| Zapalování | Otáčky, zatížení, cílový a skutečný předstih, korekce po válcích, dostupné příznaky detekce | Záměna předstihu za korekci nebo celkové korekce za individuální |
| Směs | Cílová a skutečná lambda, korekce směsi, tlaky paliva | Sloučení bank před kontrolou jejich rozdílů |
| Plnění | Cílový a skutečný tlak, okolní tlak, regulace wastegate, poloha klapky | Porovnání přetlaku s absolutním tlakem nebo dvou různých míst měření |
| Moment | Pedál, převod, otáčky, cílový a modelovaný moment, aktivní omezení | Interpretace výpočtu DME jako přímého měření na hřídeli |

Katalog [kanálů BM3 pro S55](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475521) uvádí mimo jiné individuální korekce zapalování a různé varianty momentu na spojce. Dostupnost ověř v každém exportu zvlášť. [Manuál BM3](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651) popisuje práci s Datalogs.

## 3. Meze interpretace

U události vyznač interval, souběžné změny pedálu a řazení, teplotu a opakovatelnost. Porovnej odpovídající úsek bez události. Chybějící údaje označ jako neznámé. Jedna korekce předstihu sama nepotvrzuje detonaci. Ani úsek bez korekcí nevylučuje klepání za jiných podmínek.

Výkon lze orientačně přepočítat ze souběžného momentu a otáček ve stejném místě pohonu vztahem P [kW] ≈ M [Nm] × n [ot/min] / 9549. Nekombinuj maxima z různých otáček. Zachovej jednotku zdrojového grafu, pokud není jasné, zda jde o metrické nebo mechanické koně.

## 4. Výstup kontroly

U každého závěru odděl pozorování, možná vysvětlení a chybějící důkaz. Práce se záznamem nemůže potvrdit aktuální mechanický stav motoru. Před zveřejněním reprodukuj problém na syntetických datech.
