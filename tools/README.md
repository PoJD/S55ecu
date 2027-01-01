# Kontrola hlavičky exportu BM3

Python 3.10+ se standardní knihovnou. Z kořene repozitáře spusť nad lokálním souborem uloženým mimo Git:

```sh
python3 tools/bm3_headers.py /cesta/mimo/repozitar/export.csv
python3 -m unittest discover -s tests -v
```

Program hledá na prvních 50 řádcích hlavičku s časem v prvním sloupci a rozpoznatelnými otáčkami. Podporuje UTF-8 s volitelným BOM, čárku, středník a tabulátor. Předpokládá hlavičku na jediném řádku do 65 536 znaků. U nečitelného nebo nerozpoznaného vstupu vrátí kód 2. Pracuje lokálně, nevypisuje původní názvy sloupců ani hodnoty vzorků.

- `recognized_counts` uvádí počet odpovídajících sloupců pro každý rozpoznaný signál. Více shod vyžaduje kontrolu před výběrem.
- `gear` označuje kanál zařazeného převodu, `slot` kanál aktivní mapy. Názvy pro požadovaný převod, převodový poměr a nastavení redukce se jako zařazený převod nepočítají.
- `unrecognized_cylinders` uvádí válce bez rozpoznané individuální korekce předstihu. Může jít i o jiný název sloupce. Celková korekce ani samotný předstih jednotlivé korekce nenahrazují.
- `header_only` připomíná, že samotná hlavička nic neříká o kvalitě vzorků, výskytu klepání ani bezpečnosti mapy.

První verze pokrývá vybrané anglické názvy kanálů. Testy používají syntetická data. Ověření na skutečném exportu BM3 zůstává otevřené.
