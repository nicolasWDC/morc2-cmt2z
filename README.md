# MORC2 R252W · CMT2Z

**Qu’est-ce qui pourrait empêcher les mitochondries de se renouveler à l’extrémité des axones longs ?** Ce dépôt rassemble une analyse de données publiques et les simulations moléculaires du projet MORC2. Chaque résultat renvoie à une mesure, un recalcul ou une hypothèse de simulation.

[Simulations moléculaires](molecular/README.md) · [Catalogue des 848 fichiers](molecular/catalog.csv) · [Résultats et limites](docs/findings.md) · [Données et méthodes](docs/methods.md) · [Travail avec des agents](AGENTS.md)

## Simulations moléculaires

**Pour comparer les contacts de R252W, le clone suffit.** Pour étudier d’autres résidus à chaque trame ou reprendre les mesures par segment, télécharger les données correspondantes sur GitHub Releases. Les fichiers d’une même simulation publiés sous plusieurs formats représentent un seul calcul.

| Question | Où commencer | Coordonnées supplémentaires |
|---|---|---|
| Que se passe-t-il sur 100 ns chez WT et R252W sur A ? | [Production](molecular/production/) · [Interface](molecular/interface/) | [Deux XTC et deux GRO](#trajectoires-de-100-ns) |
| Le contact avec L503 se retrouve-t-il dans les deux orientations ? | [Neuf répliques raccordées](molecular/replicas/) · [Durées](molecular/replicas/continuite.csv) | `initial-replicas.zip` couvre seulement les sept départs initiaux, 150 atomes chacun |
| Comment varient les contacts imposés et l’eau autour de l’ATP ? | [Contrôles](molecular/controls/) · [Hydratation](molecular/hydration/) | Mesures et sélections dans le dépôt |
| Que changent T582, l’estradiol et les phosphosérines ? | [T582](molecular/T582/) · [CC2](molecular/CC2/) · [Sérines](molecular/phosphoserine/) | `T582.zip`, `repT582.zip`, `paired-OXCL.zip` pour T582. Pour les sérines, utiliser les mesures et registres du dépôt |
| Comment les composés s’insèrent-ils dans les membranes ? | [Membranes](molecular/membranes/) · [Ligands](molecular/ligands/) · [Miro1](molecular/miro1/) | `E2mem.zip`, `TLCL.zip`, `TLCL50.zip` et volet membranaire de `paired-OXCL.zip` |
| Comment comparer les méthodes de calcul ? | [QM/MM et fenêtres sous biais](molecular/quantum/) · [TICA, OPES, Weighted Ensemble](molecular/sampling/) · [Performances](molecular/benchmarks/) | `WE.zip` pour les marcheurs et les témoins directs |

### Première analyse hors ligne

Depuis la racine d’un clone complet avec Python 3.10 ou plus récent, vérifier les fichiers du [catalogue](molecular/catalog.csv) et afficher les occupations des contacts en pourcentage.

```bash
python3 molecular/explore.py list T582
python3 molecular/explore.py verify
python3 molecular/explore.py contacts
```

Le contact avec L503 augmente dans les deux orientations de R252W. Comparer les neuf départs sur la [fenêtre commune](molecular/replicas/common_blocks.csv) de 2,1 ns inclus à 20,5 ns exclus. Pour recalculer les contacts à partir des coordonnées locales, lancer `python3 molecular/recompute.py` avec NumPy. Le [guide scientifique](molecular/README.md) détaille les seuils, les unités et les limites.

### Trajectoires de 100 ns

[Publication WT et RW](https://github.com/nicolasWDC/morc2-cmt2z/releases/tag/molecular-raw-v1) · [Empreintes des originaux](molecular/replicas/energies/inputs.csv)

Les deux téléchargements ci-dessous sont publics, sans compte GitHub. Les commandes Bash utilisent Python 3.10+, `curl` et `sha256sum` sous Linux. Sur macOS, remplacer `sha256sum` par `shasum -a 256`. Prévoir 4 Go libres pour les deux trajectoires, ou 6 Go pour les deux publications avant extraction des ZIP. Lancer chaque bloc depuis la racine du clone.

```bash
(
  set -e
  mkdir -p raw
  curl -fsSL -o raw/restore_morc2.py https://github.com/nicolasWDC/morc2-cmt2z/releases/download/molecular-raw-v1/restore_morc2.py
  echo '5b802c67f74a03c5dca1efe8a87fbd3b330d14943b799c21b8a2498ba425fea7  raw/restore_morc2.py' | sha256sum -c -
  python3 raw/restore_morc2.py --out raw/100ns
)
```

Le script assemble cinq parties par XTC, vérifie chaque partie puis le fichier entier. En cas de coupure, relancer la commande Python. Ajouter `--only WT` ou `--only RW` pour une seule série. Si les parties et les GRO sont déjà dans `raw/100ns/`, ajouter `--offline`.

Ouvrir `WT.xtc` avec `WT-solute.gro` et `RW.xtc` avec `RW-solute.gro` dans `raw/100ns/`. Chaque XTC contient 14 286 trames de 0 à 99 995 ps par pas de 7 ps, pour 34 078 atomes du soluté, sans eau ni ions libres. Les `*-sample.xtc` du dépôt en montrent 73 trames. Un fichier `.partNN` isolé est illisible comme trajectoire.

### Huit archives de segments

[Publication des segments](https://github.com/nicolasWDC/morc2-cmt2z/releases/tag/molecular-raw-segments-v1) · [Registres des campagnes](molecular/archive/)

Ce bloc récupère les huit ZIP (1,65 Go, 1 141 segments XTC) et vérifie leurs SHA-256. Pour limiter le téléchargement, ajouter les noms voulus à la dernière commande, par exemple `T582.zip repT582.zip`. Pour consulter la liste seule, ajouter `--list`.

```bash
(
  set -e
  mkdir -p raw
  curl -fsSL -o raw/fetch_morc2.py https://github.com/nicolasWDC/morc2-cmt2z/releases/download/molecular-raw-segments-v1/fetch_morc2.py
  echo '745a77970d3ce66a7a12a8ff8cc84632a2e26d2ddae67a36fe17e8943098f729  raw/fetch_morc2.py' | sha256sum -c -
  python3 raw/fetch_morc2.py --tag molecular-raw-segments-v1 --out raw/segments
)
```

Chaque ZIP contient son propre `frames.csv`. On peut inspecter les bornes sans extraire les trajectoires.

```bash
python3 - <<'PY'
import csv, io, zipfile
from pathlib import Path
for path in sorted(Path("raw/segments").glob("*.zip")):
    with zipfile.ZipFile(path) as archive:
        rows = list(csv.DictReader(io.StringIO(archive.read("frames.csv").decode())))
        first = rows[0]
        print(path.name, len(rows), "segments, premier fichier", first["xtc"],
              first["first_ps"], "→", first["last_ps"], "ps")
PY
```

Pour raccorder des segments, suivre [les règles d’analyse](AGENTS.md#molecular-analyses) et vérifier les jonctions. Garder les fichiers téléchargés dans `raw/` et les nouveaux résultats dans `scratch/`, tous deux ignorés par Git.

## Reproduire les analyses transcriptomiques et de transport

Python 3.10 ou plus récent, bibliothèque standard uniquement. Tout fonctionne sur CPU, hors ligne, à partir des extraits de données fournis.

```bash
git clone https://github.com/nicolasWDC/morc2-cmt2z.git
cd morc2-cmt2z
python3 -m unittest discover -s tests -v
python3 analysis.py --out scratch
```

Le test de reproduction compare un calcul neuf aux résultats versionnés. Pour actualiser ces derniers après une modification contrôlée, exécuter `python3 analysis.py`, puis examiner `git diff -- results`.

## Trois questions à explorer

| Question | Ce que les résultats permettent de vérifier | Données calculées |
|---|---|---|
| L’estradiol restaure-t-il le rapport de transcrits ARMCX1/SNPH ? | Le rapport baisse dans deux lots d’organoïdes humains sans R252W. La réponse varie selon le système. | [Contrastes d’ARN](results/contrasts.csv) |
| Les inhibiteurs de HDAC6 améliorent-ils à la fois vitesse et mobilité ? | Les deux mesures divergent selon la lignée et le composé dans une autre CMT. | [Comparaison des moyennes](results/mobility.csv) |
| Le modèle CDK5/p25 reproduit-il la signature R252W ? | La direction du rapport est opposée dans l’hippocampe murin. Les groupes sont petits. | [Contrastes CKp25](results/contrasts.csv) |

Le [modèle de transport](transport.py) sépare l’approvisionnement distal et le retour des mitochondries endommagées. Ses [30 scénarios](results/transport.csv) illustrent la sensibilité aux hypothèses. Ils ne prédisent ni la sévérité de la CMT2Z ni la réponse à un médicament.

## Périmètre

Le volet neurofilaments et mitochondries porte sur 40 gènes et des moyennes publiées de mobilité. Les données individuelles de patients, les informations familiales et les accès de calcul sont exclus. Les publications couvrent les coordonnées conservées et rendues publiques. Certaines campagnes ne disposent ici que de sélections ou de mesures. Les points de reprise et les systèmes solvés complets restent hors de cette collection. Les comparaisons entre modèles restent exploratoires. Ce travail ne donne aucune recommandation de traitement.
