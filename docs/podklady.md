# BMW M2 Competition · technický profil

Záznam z 1. 1. 2027. Originály nejsou součástí veřejného repozitáře. Údaje z obrázků jsou ruční přepisy. Bez originálů lze zkontrolovat výpočty a logiku, samotný přepis vyžaduje samostatný přístup k podkladům.

## Výchozí stav podle majitele (V1)

BMW F87 M2 Competition, 11/2019, motor S55, šestistupňový manuál. Nájezd přibližně 53 000 km, z toho 30 000 km po výkonové úpravě. Prioritou je použitelnost na okreskách. [Plán analýzy](plan.md) odděluje jízdní preference od měřených veličin.

| Torque by Gear v BM3 | Hlášená redukce |
|---|---:|
| 1. stupeň | 30 % |
| 2. stupeň | 10 % |
| 3. a vyšší | Neuvedeno |

Redukce je už aktivní. Není zatím potvrzeno, pro které sloty hodnoty platí. Jde o nastavení v aplikaci. Skutečný moment na kolech z něj nelze určit prostým odečtením procent od maxima na brzdě.

## Brzda

Oba snímky uvádějí „EWG corrected engine power in Hp“. Jde o korigovaný výkon motoru. Čísla níže jsou popsaná maxima dvou různých veličin, každá může vrcholit při jiných otáčkách.

| Zdroj | Rozlišovací znak | Max. výkon | Max. moment | Verze podle majitele |
|---|---|---:|---:|---|
| D1 | První obrázek, oříznutá svislá osa | 579,5 Hp | 768 Nm | Předchozí |
| D2 | Druhý obrázek, viditelné datum 29. 12. 2020 | 600,7 Hp | 769 Nm | Aktuální výkonná |

**Přiřazení grafů** — Majitel výslovně potvrdil jako aktuální vyšší hodnotu D2. Datum aktualizace v aplikaci samo o sobě pořadí verzí neurčuje.

D2 − D1 = **+21,2 Hp** (přibližně +3,66 %) a **+1 Nm**. Rozdíl maxim sám neříká nic o opakovatelnosti měření, zatížení turbodmychadel ani o klepání. Změnu nelze připsat konkrétní tabulce.

- Jednotku Hp zachováváme podle tisku. Pro D2 by metrické koně znamenaly přibližně 441,8 kW a mechanické hp přibližně 447,9 kW. Konvenci je třeba ověřit v nastavení brzdy. Dříve uvedených přibližně 430 kW je ústní odhad.
- D2 předchází datu aktualizace mapy v BM3. Přiřazení majitele respektujeme, přesná shoda softwarové revize a konkrétní slot měřeného běhu zůstávají nedoložené.
- Obě měření patří k výkonným variantám. Pro slot 3 zatím žádný graf nemáme. Chybí také protokol o podmínkách a potvrzení hardwaru při každém běhu.

## BM3

**B1 · snímky aplikace** — S55-OPF, CustomROM, 100 RON, tři sloty, aktualizace 1. 11. 2021. Je vidět konfigurace, export konfigurace a duplikování. Z obrázků nelze určit verzi CustomROM, právo editovat tabulky ani přesný obsah DME. Vypnutá dodatečná citlivost plynu nedokládá původní charakteristiku pedálu. Konfigurace uvádí vypnuté monitory katalyzátoru a OPF/PPF. Fyzické osazení a rozsah diagnostiky je nutné ověřit samostatně.

**V1 · popis slotů** — Sloty 1 a 2 mají stejnou výkonovou úroveň, první bez burbles a druhý s nimi. Nejčastěji používaný slot 3 má charakter podobný CS. Majitel odhaduje asi 350 kW a na sportovním displeji pozoruje maximum kolem 80 kW. Ani jeden údaj není výsledkem měření slotu 3 na brzdě.

## Servisní historie podle majitele

| Nájezd | Událost |
|---|---|
| 23 000 km | Výkonová úprava |
| Kolem 43 000 km | Původní spojka začala prokluzovat přibližně po 20 000 km od úpravy |
| Kolem 43 000 km | Oprava crank hubu, odhad podle přibližně 10 000 km od opravy |
| 53 000 km | Aktuální stav, majitel uvádí dobrý chod motoru |

Odhady kilometrů neprokazují, že obě opravy proběhly současně. Olej se mění jednou ročně při nájezdu asi 3 000–5 000 km. Majitel uvádí dolití maximálně zhruba 0,1–0,2 l za rok.

## Hardware a pozorování podle majitele

- Sériová turbodmychadla. Majitel upřesnil, že mechanik hodnotil pouze pískání, které mu připadalo hlasitější. Majitel popisuje běžné zesílené pískání při náběhu plnění bez zvuku připomínajícího sirénu. Dřívější zmínka o vůli byla opravena. Mechanická vůle se nekontrolovala, stav ložisek je neznámý. Výměna je možnost do budoucna.
- Výfuk se sportovním katalyzátorem, karbonové tlakové trubky. Sání Eventuri bylo namontováno až po ladění. Datum vůči jednotlivým logům je potřeba doplnit.
- Nyní je osazena dvoulamelová spojka SPEC a jednohmotový setrvačník.
- Majitel popisuje posun časování o dva zuby a následnou opravu crank hubu. Náboj je po opravě zajištěn dvěma kolíky (pinned). Podle majitele ke kontaktu ventilů s písty nedošlo. Není jisté, zda se měřila komprese. Výsledek měření není k dispozici.
- Občasné škubání při lehkém plynu. Zatím nevíme, zda předcházelo výměně spojky, setrvačníku nebo sání.

Uvedené události samy o sobě neprokazují společnou příčinu. Dříve zvažované cíle výkonu a momentu nebyly schváleny ani ověřeny.
