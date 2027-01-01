# S55ecu

Otevřené nástroje pro kontrolu exportů bootmod3 a reprodukovatelnou analýzu dat motoru BMW S55. První verze pracuje offline s hlavičkou CSV a nepotřebuje připojení k vozidlu ani účet BM3.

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

Veřejná část obsahuje nástroje, obecné metodiky a syntetické testy. Originály logů, snímky, mapy, metadata a servisní záznamy patří mimo Git. Před zveřejněním zkontroluj celý diff. Soubor `.gitignore` je pouze pojistka.
