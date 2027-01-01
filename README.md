# S55ecu

Otevřené nástroje pro kontrolu exportů bootmod3 a reprodukovatelnou analýzu dat motoru BMW S55. První verze pracuje offline s hlavičkou CSV a nepotřebuje připojení k vozidlu ani účet BM3.

## BMW M2 Competition · cíl projektu

Majitel preferuje slot 3 před slotem 1, ale **i ve slotu 3 nastupuje moment ve středních otáčkách příliš prudce**. Cílem je plynulejší a lépe dávkovatelný zátah na okreskách a chuť vytáčet motor. Zachování špičkového výkonu slotu 1 není podmínkou.

- [Technický profil a měření](docs/podklady.md) zachycují současné nastavení, historii vozu, opravené přiřazení grafů a míru jistoty údajů.
- [Plán analýzy](docs/plan.md) rozlišuje prudký nástup momentu, škubání na lehkém plynu a chybu zobrazení. Prvním krokem je prověřit dostupné historické logy.
- [Pravidla nezávislé kontroly](docs/audit.md) určují, co musí být doloženo před uzavřením nálezu.

## Rychlý start

Ze složky projektu s Pythonem 3.10 nebo novějším spusť:

```sh
python3 -m unittest discover -s tests -v
python3 tools/bm3_headers.py /cesta/mimo/repozitar/export.csv
```

[Kontrola hlavičky](tools/README.md) vypíše souhrn rozpoznaných sloupců v JSON. Prázdný seznam nerozpoznaných válců znamená pouze to, že pro každý válec existuje odpovídající název sloupce. Nástroj neposuzuje vzorky ani bezpečnost kalibrace.

## Postup práce

1. [Posoudit použitelnost dat](docs/diagnostika.md) podle otázky, kterou má analýza zodpovědět.
2. Ověřit interpretaci na malém syntetickém příkladu a doplnit regresní test.
3. [Nezávisle zkontrolovat změnu](docs/audit.md) nad konkrétním commitem.

Veřejná část obsahuje také schválený technický souhrn. Originály logů, snímky, mapy, identifikátory vozu, soukromé odkazy a servisní protokoly patří mimo Git. Před zveřejněním zkontroluj celý diff. Soubor `.gitignore` je pouze pojistka.
