# Glostrup – skolesager

- Svar og skriv på dansk.
- Skolens bestyrelse hedder altid "skolebestyrelsen" – aldrig "bestyrelsen" eller "skolens bestyrelse".
- Hele skolen hedder "Nordvang/Ejby". "Nordvang" bruges kun om hovedskolens matrikel og bygninger, "Ejby" kun om afdelingen i Ejby.
- `README.md` er en almindelig, ikke-teknisk introduktion til repoet og vises ikke på siden.
- Forsiden (Overblik) bor i `data/overblik.md`. `index.html` bygges med `python3 scripts/byg_side.py` og redigeres aldrig i hånden.
- Sagssiderne (`sager/`), principsiden (`principper/`) og kildesiden (`kilder/`) bygges fra `data/sager.json`, `data/principper.json` og `data/links.json` med `python3 scripts/byg_sager.py`. Fælles sidehoved, faneblade og typografi ligger i `scripts/faelles.py`.
- Opdatering af oversigten: brug skillen `opdater-skolesager` (`.claude/skills/opdater-skolesager/SKILL.md`). Gennemgang for fejl: brug skillen `tjek-skolesager`.
- Skriv kun det, kilden siger, og ingen forkortelser som SB, BSU eller KB i vores egen tekst. `python3 scripts/tjek_data.py` og `python3 scripts/tjek_links.py` fanger en del af fejlene.
- Typografi og farver følger Nordvang-/Ejbyskolens visuelle identitet: Source Sans 3, navy `#0b1f5a`, gul `#f2a826`, grøn `#32896A` i logoet. Ret dem kun i `scripts/faelles.py`.
- Delingsbilledet `delingsbillede.png` (1200 × 630) tegnes fra `scripts/delingsbillede.html` med headless Chrome: `--headless=new --window-size=1200,630 --screenshot=delingsbillede.png`.
- Hjemmeskærmsikonerne i `ikoner/` tegnes fra `scripts/ikon.html` med headless Chrome i 180, 192 og 512 px (`?w=64`), og den maskable i 512 px med `?w=50`. `manifest.webmanifest` peger på dem.
