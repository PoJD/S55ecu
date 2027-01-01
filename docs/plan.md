# Plán analýzy S55

Každá položka má vlastní důkazní požadavky. Žádná zatím není uzavřena. Výchozí údaje a zdroje D1, D2, B1 a V1 jsou v [podkladech](podklady.md).

## S00 · Průběh momentu a trakce

**Zadání majitele** — Slot 3 baví majitele víc než slot 1, ale i slot 3 ve středu příliš kope. Cílem je mírnější nástup než u slotu 3, jemná odezva na pohyb pedálu a plynulý růst výkonu ve vyšších otáčkách. Maximální dálniční výkon slotu 1 lze oželet. Číselný cíl v Nm ani kW zatím není stanoven.

Majitel popisuje ztrátu trakce i na trojku a horší rozjezd oproti sérii. Pro konkrétní události zatím neznáme aktivní slot, stav pneumatik ani zásahy stabilizace. Prudký nástup momentu a občasné škubání při lehkém plynu (S03) sledujeme samostatně.

| Otázka | Co ověřit v již existujících datech |
|---|---|
| Je omezení podle převodu stejné ve všech slotech? | Přiřazení hlášených 30 % na jedničku a 10 % na dvojku ke slotům a revizi. Vyšší převody zůstávají neznámé. |
| Kdy se dostaví kopanec? | U slotu 3 porovnat při stejném převodu a režimu pedál, otáčky, požadovaný a modelovaný moment, plnění a případné zásahy regulace. |
| Skáče požadavek řidiče, nebo až odezva motoru? | Oddělit změnu požadavku při malém pohybu pedálu od rychlého růstu plnění při plynulém požadavku. Zohlednit časové rozlišení. |
| Je doložena ztráta trakce? | Podle dostupnosti porovnat rychlosti kol a stav DSC. Při chybějících kanálech ponechat jako pozorování řidiče. |

Výchozí referencí pro porovnání je slot 3. Jeho průběh nelze odvodit z grafu D2. Hodnocení změny musí zahrnout i přímou zpětnou vazbu řidiče. Samotné snížení špičky výkonu ani úprava prvních dvou převodů úspěch nedokládá.

## S01 · Obě turbodmychadla

Podle upřesnění V1 je jediným podnětem subjektivně hlasitější pískání. Mechanik vůli neposuzoval. Zvuk sám neprokazuje opotřebení ani bezvadný stav. Při další kontrole má smysl rozlišit běžný zvuk upraveného sání, netěsnost spoje a případný problém turba. Zaznamenat změnu zvuku v čase, případnou spotřebu oleje, kouř či ztrátu výkonu. Při zhoršení řešit servis před dalším zatěžováním. O případné výměně rozhodovat podle nálezu. Konzervativnější mapa mechanickou závadu neodstraní.

Práci s historickými logy lze zahájit hned. Ani dosažení cílového tlaku v minulosti, ani používání slabšího slotu nepotvrzuje dnešní mechanický stav. Obecný [diagnostický přehled Garrett](https://www.garrettmotion.com/turbo-replacement/turbo-diagnostics/turbocharger-system-diagnostics-guide/) nenahrazuje servisní specifikaci konkrétních turbodmychadel.

## S02 · Historické záznamy spalování a regulace

Začít posledním dostupným exportem z ladění a případným pozdějším exportem po montáži Eventuri. Nejprve ověřit, zda vůbec zachycují srovnatelný provoz. K záznamu přiřadit anonymní ID, slot, revizi, palivo, hardware, režim motoru a známé okolní podmínky. Neznámé položky výslovně označit.

| Otázka | Co porovnat ve stejném časovém úseku |
|---|---|
| Lze data použít? | Jednotky, časovou osu, mezery, opakované vzorky, chybějící a konstantní kanály |
| Co hlásí regulace klepání? | Korekce válců 1–6, skutečný a cílový předstih, případný příznak detekce, otáčky, zatížení a teplotu nasávaného vzduchu |
| Sleduje směs požadavek? | Cílovou a skutečnou lambdu pro obě banky, korekce směsi a tlak paliva proti cíli |
| Jak pracuje regulace plnění? | Tlak proti cíli při stejné tlakové referenci a ve stejném místě, WGDC, klapku a omezovače momentu |

K jednotlivým událostem uvést čas v záznamu, rozsah, trvání, zasažené válce a opakovatelnost. Zvlášť hodnotit změny plynu a řazení. Chybějící kanál nelze nahradit nulou. Korekce sama nepotvrzuje detonaci a čistý úsek nevylučuje klepání mimo něj. Bez přístupu ke kalibraci zůstává nastavení ochran neověřené.

## S03 · Škubání na lehkém plynu

Rozlišit jednorázový ráz při změně směru momentu od opakované oscilace při stálé poloze pedálu. Určit, kdy potíže začaly vůči výměně spojky a sání. U zachycené události sladit polohu pedálu, převod, otáčky, požadovaný a modelovaný moment na spojce, stav omezení, vstřikování a zapalování. Porovnat se stejným režimem bez příznaku. Prověřovat jak řízení motoru, tak tlumení a vůle pohonu. Modelovaný moment není samostatné měření na hřídeli.

## S04 · Sportovní displeje ve slotu 3

Zjistit, zda se mění rozsah stupnice, výchylka ukazatele nebo obojí. Zkontrolovat jednotky, údaj Nm a potvrzení aktivního slotu. Pro souběžné hodnoty ze stejného místa v pohonu lze ověřit vnitřní konzistenci vztahem P [kW] ≈ M [Nm] × n [ot/min] / 9549. Nekombinovat maxima z různých otáček. Výsledek neověří skutečný výkon motoru. Kvůli údaji na displeji neměnit model momentu bez doložení příčiny.

## S05 · Historie oprav a přístup ke kalibraci

Doplnit zprávu o opravě crank hubu, případné kontroly časování a dostupné diagnostické závady. Odděleně ověřit oprávnění editoru pro vlastní sériový základ a pro mapu tunera. Do té doby zůstává volba mezi revizí a novou mapou otevřená.

## Technické zdroje

- [BM3 CustomROM a kanály S55](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/1962475521) uvádí mimo jiné korekce po válcích a moment na spojce. Dostupnost ověřit v konkrétním exportu.
- [Dokumentace BM3](https://bootmod3.atlassian.net/wiki/spaces/BCS/pages/2929819651) popisuje Datalogs, Map Configuration, Map Editor a Tuner Setup. Chování starší mapy vyžaduje samostatné ověření.
