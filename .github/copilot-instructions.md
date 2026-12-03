# Instruktioner til GitHub Copilot

Repoet er en oversigt over politiske sager i Glostrup Kommune, der berører Nordvang/Ejby. Skriv alt på dansk.

## Filer

- `data/overblik.md` er kilden til forsiden (Overblik). `README.md` er kun en introduktion til repoet; ret den ikke ved opdateringer.
- `index.html` er GitHub Pages-siden. Den bygges med `python3 scripts/byg_side.py` og må aldrig redigeres i hånden.
- `sager/`, `principper/` og `kilder/` bygges fra `data/sager.json`, `data/principper.json` og `data/links.json` med `python3 scripts/byg_sager.py`. Ret aldrig de byggede filer i hånden.
- `scripts/hent_sager.py` henter skolerelevante punkter fra Åben Dagsorden (`https://dagsorden.glostrup.dk`).
- Den fulde arbejdsgang står i `.claude/skills/opdater-skolesager/SKILL.md`. Læs den, før du opdaterer oversigten, og følg den.

## Opdater oversigten (kort udgave)

1. Find datoen i linjen "Opdateret …" i `data/overblik.md`, og kør fra en uge før:
   `python3 scripts/hent_sager.py --fra DD/MM/ÅÅÅÅ`
2. Punkter markeret `[NY]` er ikke med endnu. Medtag dem, der påvirker skolerne – især Nordvang/Ejby: klasser og distrikter, kapacitet og bygninger, skoleveje, SFO, økonomi og takster, specialområdet, skolebestyrelser, befolkningsprognoser og byggeri i Ejby.
3. **Åben** = mødet har kun status *Dagsorden*, eller myndigheden under *Beslutningskompetence* har endnu ikke besluttet ("anbefales godkendt", "oversendes", "udsættes"). **Afgjort** = referat med beslutning fra den myndighed, der har kompetencen.
4. En sag står kun én gang, i sit seneste trin. Når en åben sag afgøres, flyttes rækken til Afgjorte sager med link til det afgørende møde.
5. Afsnit i fast rækkefølge: Kommende møder, Åbne sager, Afgjorte sager. Kommende møder: første møde øverst. Åbne og Afgjorte sager: nyeste dato øverst.
6. Række-format: dato `DD-MM-ÅÅÅÅ` linket til mødet (`https://dagsorden.glostrup.dk/meeting/<id>`), sagstitel linket til punktet (`https://dagsorden.glostrup.dk/meeting/agendaitem/print/<a>/<b>`), "Kort" på højst ca. 20 ord med tal og enheder. Åbne sager har også kolonnen "Mangler".
7. Skriv kun fakta, der står i punktet – også i konklusionen, ikke kun resuméet. Byt aldrig om på, hvad der er besluttet, og hvad der er uklart; skeln mellem anbefaling og beslutning; skriv Nordvang eller Ejby, når kilden kun gælder den ene matrikel. Ingen forkortelser (SB, BSU, KB, ØU, GE) og ingen navne på skolebestyrelsens medlemmer. Se trin 5 i skillen. Alle kilder er links. Skolens bestyrelse hedder altid "skolebestyrelsen" – aldrig "bestyrelsen" eller "skolens bestyrelse". Hele skolen hedder "Nordvang/Ejby". "Nordvang" bruges kun om hovedskolens matrikel og bygninger, "Ejby" kun om afdelingen i Ejby.
8. Tilføj hvert nyt punkt som hændelse i den rette sag i `data/sager.json` (se trin 4 i skillen), og opdatér sagens status og lead.
9. Når en sag afgøres: opdatér `status` og `lead`, fjern "afventes" fra tidligere hændelser, og fjern afholdte møder fra Kommende møder.
10. Opdatér datoen i "Opdateret …", kør `python3 scripts/tjek_data.py`, `python3 scripts/tjek_links.py`, `python3 scripts/byg_side.py` og `python3 scripts/byg_sager.py`, og commit data og byggede filer sammen.

## Pull request

Titel og beskrivelse på dansk. Beskrivelsen lister de sager, der er tilføjet, flyttet eller rettet, med links til punkterne.

Skolebestyrelsens referater ligger også som bilag til Børne- og Skoleudvalgets punkt "Referater og orientering fra bestyrelsesmøder på dagtilbuds- og skoleområdet", når de mangler i Drive-mappen.

Skolebestyrelsens referater er hentet fra Drive-mappen til `referater/` (PDF, ikke committet), før firewallen slår til. Læs dem derfra med `pdftotext`, og link til PDF'en i Drive-mappen. Drive er ikke på firewallens tilladelsesliste. Indskannede referater uden tekst springes over og nævnes i pull requesten.

Kan `hent_sager.py` ikke nå `dagsorden.glostrup.dk` (firewall), så stop og skriv det i pull requesten i stedet for at gætte indhold.
