"""Exploration : retrouver dans les CSV le scénario « TRS de Lyon en baisse en mars ».

Usage : uv run python scripts/explore_lyon.py   (après `make data`)
"""

import csv
from collections import defaultdict
from pathlib import Path

DATA = Path("data")


def lire(table: str) -> list[dict[str, str]]:
    """Charge un CSV généré en liste de dictionnaires (une ligne = un dict colonne -> valeur)."""
    with (DATA / f"{table}.csv").open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


production = lire("production_orders")

# 1) TRS mensuel par usine = temps utile (pièces bonnes x cycle) / temps planifié.
#    On SOMME les temps d'abord, puis on divise : ne jamais faire la moyenne de ratios.
utile: dict[tuple[str, str], float] = defaultdict(float)
planifie: dict[tuple[str, str], float] = defaultdict(float)
for r in production:
    cle = (r["plant_id"], r["prod_date"][:7])  # ex. ("PLT-LYS", "2026-03")
    utile[cle] += int(r["good_count"]) * float(r["ideal_cycle_s"]) / 60
    planifie[cle] += int(r["planned_time_min"])

print("TRS par usine et par mois (%)")
for usine in ("PLT-LYS", "PLT-VAL", "PLT-TLS"):
    mois = sorted(m for (u, m) in planifie if u == usine)
    valeurs = " ".join(
        f"{m[5:]}:{100 * utile[(usine, m)] / planifie[(usine, m)]:.1f}" for m in mois
    )
    print(f"  {usine}  {valeurs}")

# 2) Minutes d'arrêt « Manque matière » à Lyon, par mois (jointure arrêt -> OF -> usine).
usine_de_l_of = {r["of_id"]: r["plant_id"] for r in production}
manque: dict[str, int] = defaultdict(int)
for r in lire("downtimes"):
    if usine_de_l_of[r["of_id"]] == "PLT-LYS" and r["cause_category"] == "Manque matière":
        manque[r["start_ts"][:7]] += int(r["duration_min"])
print("\nManque matière à Lyon (minutes par mois)")
for m, minutes in sorted(manque.items()):
    print(f"  {m}  {minutes}")

# 3) Livraisons d'Aciers du Rhône (SUP-001) vers Lyon : retards par mois de date promise.
retards: dict[str, list[int]] = defaultdict(lambda: [0, 0])  # mois -> [en retard, total]
for r in lire("purchase_orders"):
    if r["supplier_id"] == "SUP-001" and r["plant_id"] == "PLT-LYS" and r["delivered_date"]:
        compteur = retards[r["promised_date"][:7]]
        compteur[1] += 1
        if r["delivered_date"] > r["promised_date"]:  # dates ISO : comparables comme du texte
            compteur[0] += 1
print("\nAciers du Rhône -> Lyon : livraisons en retard / total")
for m, (en_retard, total) in sorted(retards.items()):
    print(f"  {m}  {en_retard}/{total}")
