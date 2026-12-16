# sudokupython

## Puzzelbestanden

De vijf puzzels die de docent heeft aangeleverd staan in `puzzles/p1.txt` tot en
met `puzzles/p5.txt`. Elk bestand bevat negen regels met negen cijfers; `0` is
een leeg vak. De loader accepteert ook `.` als leeg vak en negeert spaties en
lege regels.

## Uitvoeren

Voer `src/main.py` uit vanuit je IDE. Standaard wordt puzzel 1 geladen. Om een
andere aangeleverde puzzel te kiezen, geef je het pad mee:

```text
python src/main.py puzzles/p3.txt --seed 42
```

De seed zorgt ervoor dat de willekeurige invulling herhaalbaar is. De puzzel-loader
controleert of het bestand negen regels met negen geldige waarden bevat.
