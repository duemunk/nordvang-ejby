---
name: opdater-skolesager
description: Opdater oversigten over skolesager i Glostrup Kommune (fokus Nordvang/Ejby) med nye dagsordener og referater fra Åben Dagsorden, byg den statiske side og send ændringen som pull request. Brug den, når nogen beder om at "opdatere oversigten", "tilføje nye sager", "tjekke nye referater", "flytte en sag til afgjort" eller rette en sag på forsiden.
---

# Opdater skolesager

Forsiden (Overblik) bor i `data/overblik.md`. `index.html` (GitHub Pages-siden) bygges ud fra den med `scripts/byg_side.py` og må aldrig redigeres i hånden. Alt indhold er på dansk.

## 1. Hent nye punkter

Find datoen i linjen "Opdateret …" øverst i `data/overblik.md`. Hent punkter fra en uge før den dato og frem:

```bash
python3 scripts/hent_sager.py --fra 28/10/2026
```

Scriptet søger på tværs af alle udvalg og markerer hvert punkt `[NY]` eller `[kendt]` (linket står allerede i `data/overblik.md`). For hvert punkt får du mødestatus, møde- og punktlink, beslutningskompetence og beslutningerne.

Hvis brugeren har givet et konkret link til et møde eller punkt, så tag udgangspunkt i det.

Skolebestyrelsens egne referater ligger i [Drive-mappen](https://drive.google.com/drive/folders/1wy7QcmXD0iuhFbZv6E8iGdMmu9Gv28CH), men mappen bliver ikke altid opdateret. Referaterne sendes også til Børne- og Skoleudvalget som bilag til punktet "Referater og orientering fra bestyrelsesmøder på dagtilbuds- og skoleområdet" (filnavn fx "Skolebestyrelsesmøde 24.09.2026 Nordvangskolen / Ejbyskolen.PDF"). Tjek begge steder, og link til bilaget (`https://dagsorden.glostrup.dk/meeting/attachment/<id>`), når referatet ikke ligger i Drive.

## 2. Vurder hvert punkt

Medtag et punkt, når det påvirker skolerne – især Nordvang/Ejby: klasser og distrikter, kapacitet og bygninger, skoleveje, SFO, økonomi og takster, specialområdet, skolebestyrelser, befolkningsprognoser og byggeri i Ejby, der giver flere børn. Spring rene formalia over (godkendelse af dagsorden, mødeplaner) og punkter, der kun nævner "skole" i forbifarten.

Et punkt er **åbent**, når

- mødet kun har status *Dagsorden* (forvaltningens indstilling, intet besluttet), eller
- beslutningen er "anbefales godkendt", "oversendes" eller "udsættes", og den myndighed, der står under *Beslutningskompetence*, endnu ikke har truffet beslutning, eller
- beslutningen udskyder noget konkret (finansiering, en selvstændig sag, ny behandling).

Et punkt er **afgjort**, når der er referat med beslutning fra den myndighed, der har beslutningskompetencen ("godkendt", "til orientering", vedtaget ved afstemning).

Samme sag går ofte gennem fagudvalg → Økonomiudvalget → Kommunalbestyrelsen. Den skal kun stå én gang: i det seneste trin, med link til det trin.

## 3. Ret data/overblik.md

Rækkefølgen af afsnit er fast: **Kommende møder**, **Åbne sager**, **Afgjorte sager**. Kommende møder står med det første møde øverst. I Åbne og Afgjorte sager står nyeste dato øverst.

- **Dato** `DD-MM-ÅÅÅÅ`, linket til mødet: `[04-11-2026](https://dagsorden.glostrup.dk/meeting/4445)`.
- **Udvalg** skrevet helt ud, fx "Børne- og Skoleudvalget".
- **Sag** som kort titel, linket til punktet: `[Skoleindskrivning 2026/27](https://dagsorden.glostrup.dk/meeting/agendaitem/print/89865/147849)`.
- **Kort**: én linje, højst ca. 20 ord, med tal og enheder (mio. kr., elever, klasser) og afstemningstal, hvor de findes. Nævn Nordvang/Ejby, når det er dem, det handler om.
- **Mangler** (kun i Åbne sager): hvem eller hvad sagen venter på, fx "Kommunalbestyrelsen", "Finansiering".
- Alle kilder er links. Skriv ikke fakta, du ikke har set i punktet.
- Skolens bestyrelse hedder altid "skolebestyrelsen" (flertal "skolebestyrelserne") – aldrig "bestyrelsen" eller "skolens bestyrelse".
- Hele skolen hedder "Nordvang/Ejby". "Nordvang" bruges kun om hovedskolens matrikel og bygninger, "Ejby" kun om afdelingen i Ejby.

Når en åben sag bliver afgjort: flyt rækken fra Åbne sager til Afgjorte sager, opdatér dato, link og Kort til det afgørende møde.

Kommende møder: tag møder med fra forsiden af [Åben Dagsorden](https://dagsorden.glostrup.dk/) ("Kommende møder"), når der ventes en beslutning i en åben sag. Fjern møder, der har været afholdt.

Opdatér til sidst datoen i "Opdateret …".

## 4. Ret sagssiderne

Siden "Sager efter tema" (`sager/`) bygges fra `data/sager.json`. Hver sag har `id`, `topic` (et af temaernes `slug`), `status` ("åben" eller "afgjort"), titel `t`, en kort `lead` og en liste `events`. Hver hændelse:

```json
{"d": "2026-11-04", "src": "Børne- og Skoleudvalget", "kind": "Anbefaling",
 "t": "Kort titel", "x": "En til to sætninger med tal og udfald.",
 "links": [["Punkt", "https://dagsorden.glostrup.dk/meeting/agendaitem/print/…"]]}
```

- `src` er "Skolebestyrelsen" eller udvalgets fulde navn. `kind` er fx Høring, Høringssvar, Anbefaling, Beslutning, Orientering, Udsat eller Kommende.
- For hvert nyt punkt fra trin 2: tilføj en hændelse til den sag, det hører til, og opdatér sagens `status` og `lead`. Hører det ikke til en sag, så opret en ny.
- Skolebestyrelsens høringssvar ligger som bilag på punkterne. `python3 scripts/hent_hoeringssvar.py` finder dem; link dem som `["Høringssvar (PDF)", "<url>"]`.
- Skolebestyrelsens referater ligger i [Drive-mappen](https://drive.google.com/drive/folders/1wy7QcmXD0iuhFbZv6E8iGdMmu9Gv28CH). Nye referater tilføjes til `data/skolebestyrelse.json` og som hændelser med `"src": "Skolebestyrelsen"` og link til referatets PDF. Opdatér `referater_fra_til`. Hos GitHub Copilot er mappen allerede hentet til `referater/`.
- Nye links til siden "Kilder og links" tilføjes i `data/links.json`.
- Vedtager skolebestyrelsen et princip, eller ændres et princips status, så ret `data/principper.json` (siden "Principper"). Status er "vedtaget" (ikke offentliggjort endnu), "under arbejde", "gældende", "udkast" eller "mangler" (kræves, men findes ikke); `dato` er ÅÅÅÅ-MM-DD eller null. `grundlag` er en liste af links til de paragraffer, der kræver princippet, fx `[["Folkeskoleloven § 44, stk. 2, nr. 4", "https://www.retsinformation.dk/eli/lta/2026/870#P44"]]` (Retsinformation: `#P<paragraf>`; styrelsesvedtægtens bilag: `#page=<side>`), eller `[]`. Link aldrig til udkast – et princip med status "udkast" har `"links": []`.

## 5. Skriv kun det, kilden siger

Fejl, der er fundet før, og som skal undgås:

- **Hvert tal, navn og udsagn skal stå i kilden.** Hav kildens ordlyd foran dig, når du skriver `x`, "Kort" og `lead`. Byt aldrig om på, hvad der er uklart, og hvad der er besluttet (fx "uklart, om skolepatruljen kommer" ≠ "uklart, om ønsket er meldt tilbage").
- **Læs konklusionen, ikke kun resuméet.** Et resumé kan sige "forslag" eller "hvis budgetaftalen vedtages"; beslutningen nederst afgør, hvad der skete. Skriv det endelige udfald.
- **Skeln mellem anbefaling og beslutning.** "I en årrække" fra administrationens anbefaling er ikke en beslutning; "godkendt" i et udvalg uden beslutningskompetence er en anbefaling.
- **Hvem besluttede?** For skolebestyrelsen er `kind` "Besluttet" kun, når skolebestyrelsen selv besluttede. Skolelederens beslutning eller et punkt til orientering er "Orientering". "Høringssvar" bruges på det møde, hvor svaret vedtages eller sendes, ikke når retningen drøftes.
- **Samme punkt, samme `kind`.** Står et referatpunkt i flere sager, skal det have samme `kind` alle steder.
- **Nordvang eller Ejby?** Gælder kilden kun den ene matrikel, så skriv den, ikke "Nordvang/Ejby", og omvendt.
- **Ingen forkortelser** i vores egen tekst: skriv "skolebestyrelsen", "Børne- og Skoleudvalget", "Kommunalbestyrelsen", "Økonomiudvalget" og "Glostrup Ejendomme" – ikke SB, BSU, KB, ØU eller GE. Ingen personnavne på skolebestyrelsens medlemmer; skriv rollen (formanden, næstformanden).
- **Ret det gamle, når noget nyt sker.** Når en sag afgøres: opdatér sagens `status` og `lead`, fjern "afventes" fra tidligere hændelser, flyt rækken på forsiden til det seneste trin, og fjern kommende møder, der er afholdt. Tjek også `principper.json`, hvis sagen handler om et princip.
- **Links kan dø.** Åben Dagsorden giver punkterne nye adresser, når referatet udgives. Link til referatversionen, og kør `python3 scripts/tjek_links.py`.

## 6. Byg siderne

```bash
python3 scripts/tjek_data.py
python3 scripts/byg_side.py
python3 scripts/byg_sager.py
```

`tjek_data.py` finder fejl i `data/` (forkert status, tema, `kind` eller datoformat, ødelagt JSON, forbudte ord og forkortelser, forkert rækkefølge, kommende møder, der er afholdt). Ret dem, før du bygger. Kør også `python3 scripts/tjek_links.py`, som tjekker, at alle links virker (kræver net). Samme tjek kører automatisk på GitHub ved hvert push og hver pull request, og det fejler også, hvis de byggede sider ikke passer med data.

Åbn `index.html`, `sager/index.html` og en sagsside lokalt, og tjek, at de ser rigtige ud. Læs til sidst hver ny eller ændret tekst igen mod kilden.

## 7. Send ændringen

Commit data og de byggede filer sammen (`index.html`, `data/`, `sager/`, `principper/`, `kilder/`) med en kort dansk overskrift, fx "Tilføj referat fra Børne- og Skoleudvalget 02-12-2026".

- Har du skriveadgang: lav en branch og en pull request med `gh pr create`.
- Ellers: fork repoet (`gh repo fork --remote`), push til din fork, og opret pull request mod `duemunk/nordvang-ejby`.

Skriv i pull requestens beskrivelse, hvilke sager der er tilføjet, flyttet eller rettet, med links.
