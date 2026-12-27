# MORC2 R252W · CMT2Z

**Qu’est-ce qui pourrait empêcher les mitochondries de se renouveler à l’extrémité des axones longs ?** Ce dépôt confronte trois hypothèses aux données publiques. Chaque résultat renvoie à une mesure, un recalcul ou une hypothèse de simulation.

[Résultats et limites](docs/findings.md) · [Données et méthodes](docs/methods.md) · [Travail avec des agents](AGENTS.md)

## Reproduire les résultats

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

Première version axée sur les neurofilaments et les mitochondries. Les extraits dérivés portent sur 40 gènes et des moyennes publiées de mobilité. Les données individuelles de patients, les informations familiales, les archives de dynamique moléculaire et les accès de calcul sont exclus. Les comparaisons entre modèles restent exploratoires. Ce travail ne donne aucune recommandation de traitement.
