# Sources et conventions

Les scripts reproduisent les tableaux à partir des six extraits CSV versionnés. Le traitement initial des données brutes n’est pas automatisé dans ce dépôt. Les cellules vides représentent les données indisponibles, jamais un niveau d’expression nul. Les noms de gènes murins sont affichés en majuscules pour faciliter les comparaisons. Les comparaisons par symbole entre espèces ne démontrent pas une conservation fonctionnelle.

## Données

| Fichier dans data | Source publique | Mesure et préparation |
|---|---|---|
| dee2.csv | [GSE95453](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE95453) via [DEE2](https://dee2.io/) | SK-N-SH, comptes par gène transformés en log2 après normalisation. |
| recount3.csv | Même étude via [recount3](https://rna.recount.bio/) | Couverture divisée par 50 avant normalisation. La colonne minimum indique la plus petite valeur avant normalisation dans chacun des deux fichiers. |
| estradiol.csv, 4 premières mesures | [GSE187877](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE187877) | Organoïdes humains H9 au jour 35, TPM Salmon agrégés par symbole. E et ctrl dans chaque lot. Le lot 0802 n’a pas de condition E. Un gène est retenu lorsque les deux TPM du lot valent au moins 1. |
| estradiol.csv, 8 dernières mesures | [GSE78281](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE78281) | Neurones primaires de striatum de souris. Médiane par symbole des intensités log2 de la plateforme GPL17543. Colonnes vehicle1 à vehicle4 puis E21 à E24 pour les quatre cultures exposées au β-estradiol. |
| p25_2wk.csv et p25_6wk.csv | [GSE65159](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE65159) | Hippocampe de souris CK et CKp25, trois animaux par groupe et par délai. Comptages et facteurs de taille calculés séparément sur le transcriptome de chaque délai. Somme minimale de 10 lectures pour les six animaux. |
| motility.csv | [Kim et coll., supplément S1 et S2](https://pmc.ncbi.nlm.nih.gov/articles/PMC5220520/) | Moyennes publiées de vitesse absolue en µm/s parmi les mitochondries mobiles et fraction mobile en %. HSPB1 S135F et P182L, deux lignées de référence. Le suffixe du traitement identifie la condition expérimentale en µM. |

## Calculs d’expression

Pour GSE95453, les trois groupes sont GSM2514488 (mock, SRR5296148–150), GSM2514489 (WT, SRR5296151–153) et GSM2514490 (R252W, SRR5296154–156). Trois lectures techniques d’un même échantillon GEO ne donnent pas trois réplicats biologiques. Deux bibliothèques signalées WARN(5) dans DEE2 sont conservées, SRR5296148 et SRR5296151. Les symboles ambigus ont été retirés. MORC2 varie fortement entre conditions. Interpréter ensemble les contrastes WT et mock.

Le facteur de taille est la médiane des rapports entre chaque comptage et la moyenne géométrique du gène parmi les gènes strictement positifs dans toutes les colonnes du jeu concerné. Pour les données de comptage, la transformation est log2(comptage / facteur + 0,5). Le calcul de CKp25 utilise la ligne size_factor fournie. Pour les organoïdes, le calcul utilise log2(TPM) après filtrage.

La différence moyenne Δ des logarithmes devient 100 × (2^Δ − 1). Pour ARMCX1/SNPH, on soustrait d’abord les deux logarithmes dans chaque échantillon. Sur puce, seul le changement relatif de ce contraste est interprétable. Les niveaux absolus entre sondes ne constituent pas une stœchiométrie.

Pour le striatum et CKp25, le test exploratoire bilatéral considère toutes les permutations de groupes équilibrés sous hypothèse d’échangeabilité. La correction Benjamini–Hochberg porte sur les entrées disponibles du panel, rapport compris, séparément par contraste. Elle ne couvre pas l’ensemble du transcriptome ou le choix préalable des gènes. Avec 3 contre 3, le plus petit p bilatéral possible vaut 0,10. Les p vides signalent les contrastes descriptifs. Les moyennes publiées de mobilité ne permettent aucune estimation de variance par cellule ou par donneur.

## Modèle de transport

Un cycle comprend le trajet vers l’extrémité, un séjour terminal, un retour et un jour de renouvellement. Le dommage suit une loi exponentielle de moyenne 30 jours, le séjour terminal sans dommage une loi exponentielle de moyenne 2 jours. La vitesse en mouvement vaut 0,5 µm/s. Les rapports de temps de pause au temps de mouvement valent 2 à l’aller et 1 pour le retour. Le modèle pose que 35 % de la rétention dépend des neurofilaments. La remise en mouvement d’une mitochondrie endommagée ajoute 0,5 jour divisé par le facteur de redémarrage.

La réserve est la part du cycle passée en bon état dans les derniers 10 % du trajet aller ou au terminus. Le délai mesure le retour depuis un dommage au terminus. Chaque variation se rapporte à la référence de même longueur. La masse totale est fixe. Le modèle omet notamment la biogenèse locale, la mitophagie locale, la fission, la fusion et les effets structuraux sur le calibre.

Les facteurs NF 0,70 et redémarrage 0,72 sont des hypothèses inspirées des ordres de grandeur des variations d’ARN. Le scénario combined ajoute une déphosphorylation extrême. Les multiplicateurs 6,3/5,3 et 5,4/1 s’inspirent du nombre de fragments liés aux mitochondries énergisées et non énergisées [in vitro](https://pmc.ncbi.nlm.nih.gov/articles/PMC6740819/). Assimiler la liaison à une durée de pause et une mitochondrie non énergisée à une mitochondrie endommagée est une simplification. Aucun niveau réel de phosphorylation sous R252W n’est imposé par les données.

Les autres scénarios modifient un paramètre du scénario combined. more_damage et less_damage multiplient le risque instantané par 1,5 et 0,75. faster_out et faster_both multiplient la vitesse par 1,25 à l’aller seul ou dans les deux sens. longer_tip porte le séjour terminal moyen à trois jours. Aucun scénario ne représente l’effet pharmacologique quantifié d’un composé.
