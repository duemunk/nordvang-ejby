---
name: tjek-skolesager
description: Gennemgå oversigten over skolesager (Nordvang/Ejby) for fejl – tjek hver hændelse, hver række på forsiden og hvert referatpunkt mod kilden, og ret det, der er forkert. Brug den, når nogen beder om at "tjekke sagerne", "finde fejl", "kvalitetstjekke oversigten", "se om noterne passer", eller efter en større opdatering.
---

# Tjek skolesager mod kilderne

Målet er, at hver oplysning på siden står i den kilde, den linker til. Ret kun det, du har set i kilden, og citér kort fra kilden for hver rettelse. Reglerne for, hvordan teksten skal skrives, står i trin 5 i `.claude/skills/opdater-skolesager/SKILL.md`.

## 1. Maskinelle tjek

```bash
python3 scripts/tjek_data.py
python3 scripts/tjek_links.py
```

Ret alle fejl, før du går videre. Et dødt link til Åben Dagsorden betyder som regel, at referatet er udgivet med en ny adresse: find punktet i mødet (`https://dagsorden.glostrup.dk/fragments/meeting/<id>/view`) og opdatér linket.

## 2. Kommunens punkter

For hver hændelse i `data/sager.json`, hvor `src` ikke er "Skolebestyrelsen", og hver række i `data/overblik.md`: hent print-siden (`/meeting/agendaitem/print/<a>/<b>`, almindelig HTML), og tjek

- dato, udvalg og at linket peger på det rigtige punkt;
- `kind`: anbefaling, beslutning eller orientering, ud fra hvem der har beslutningskompetencen;
- hvert tal, beløb og afstemningstal, og at "foreslået" eller "hvis" er erstattet af det endelige udfald;
- at sagens `status`, `lead` og placeringen på forsiden passer med det seneste trin.

## 3. Skolebestyrelsens referater

For hver hændelse med `"src": "Skolebestyrelsen"` og hvert punkt i `data/skolebestyrelse.json`: læs referatet (Drive-PDF eller bilag på Åben Dagsorden; indskannede PDF'er uden tekst skal læses som billeder) og tjek

- at datoen og linket er det rigtige møde;
- `kind`/`status`: besluttede skolebestyrelsen selv, drøftede den, eller blev den orienteret;
- at intet er overdrevet, vendt om eller tilføjet;
- at hændelsen står i den rigtige sag, og at Nordvang/Ejby, Nordvang og Ejby er brugt rigtigt.

Notér også punkter i referaterne, der hører til en eksisterende sag, men mangler.

## 4. Ret og rapportér

Ret fejlene i `data/`, byg siderne (`byg_side.py`, `byg_sager.py`), og kør tjekkene igen. Skriv en kort liste over, hvad der er rettet, med kildecitat. Er en regel brudt flere gange, så tilføj den til trin 5 i opdater-skillen eller som tjek i `scripts/tjek_data.py`, så fejlen ikke kommer igen.

Store gennemgange kan deles i to: kommunens punkter og skolebestyrelsens referater kan tjekkes hver for sig og samtidig.
