# Simulations moléculaires de MORC2 et des modèles associés

**Point de départ pour les agents** · [Catalogue](catalog.csv) · [Contacts des neuf répliques](replicas/common_blocks.csv) · [Durées réelles](replicas/continuite.csv) · [Contrastes T582](T582/repT582/contrastes.csv) · [Plan S725 × S730](phosphoserine/S725-S730/contrasts.csv)

Cette collection rassemble 848 fichiers de données et de métadonnées scientifiques, environ 409 Mo. Elle permet de refaire des analyses sur les trajectoires conservées. Pour le site 252, toutes les trames des deux productions historiques et des neuf répliques sont fournies. Le reste de la collection associe des sélections d’atomes, des échantillons temporels, des séries de mesures et des résultats agrégés.

## Utilisation

Depuis la racine du dépôt, sur un clone complet avec Python 3.10 ou plus récent, la bibliothèque standard suffit pour les quatre premières commandes.

```bash
python3 molecular/explore.py list T582
python3 molecular/explore.py contacts
python3 molecular/explore.py verify
python3 -m unittest discover -s tests -v
# Le recalcul atomique demande aussi NumPy.
python3 molecular/recompute.py
```

Pour limiter les téléchargements, utiliser un clone partiel et sélectionner les chemins nécessaires. Cet exemple suffit pour comparer les occupations déjà calculées et vérifier le tableau de référence.

```bash
git clone --filter=blob:none --no-checkout https://github.com/nicolasWDC/morc2-cmt2z.git
cd morc2-cmt2z
git sparse-checkout init --no-cone
git sparse-checkout set --no-cone '/molecular/*.py' '/molecular/catalog.csv' '/molecular/replicas/common_blocks.csv'
git checkout main
python3 molecular/explore.py contacts
python3 molecular/explore.py verify common_blocks.csv
```

Le catalogue donne le chemin relatif à la racine, la famille, le type, la taille et le SHA-256 des octets publiés, avant décompression. Pour les CSV, `rows` compte les enregistrements après la première ligne, à titre indicatif. Pour les séries, il indique généralement le nombre de trames. Pour les ZIP, il dénombre les séries ou fichiers inclus selon le type. Les CSV historiques et les analyses intermédiaires se recouvrent. Ne pas additionner ces compteurs. Les fichiers `.csv.gz` se lisent avec `gzip.open(path, "rt")`. Pour les NPZ, utiliser `numpy.load(path, allow_pickle=False)`.

## 1. Interface ATPase–CW et hydratation

[WT et RW sur 100 ns](production/contacts.csv) · [Mesures globales](production/global100/) · [Énergies](replicas/energies/pair.csv) · [Contrôles](controls/conditions.csv) · [Hydratation](hydration/) · [Candidats compensateurs](interface/)

WT désigne le dimère de référence. Dans la production RW, la chaîne A porte R252W et B reste sauvage. Une trajectoire par système. Sur les 5 000 dernières trames, de 65 à 100 ns, le contact 252–L503 est présent sur A pendant 99,32 % des trames RW et 13,52 % des trames WT. Une asymétrie A/B existe déjà en WT.

Les neuf répliques WT1–3, A1–3 et B1–3 distinguent les deux orientations du mutant, avec des graines distinctes et des structures de départ partagées. Seules WT1 et A2 atteignent 35 ns. Après raccordement aux points de reprise, 123 trames antérieures ont été écartées. La fenêtre commune va de 2 100 ps inclus à 20 500 ps exclus, soit 2 629 trames par série. Les valeurs sont des pourcentages calculés séparément par trajectoire.

| Chaîne et état du résidu 252 | L503, départ 1 | Départ 2 | Départ 3 | Médiane |
|---|---:|---:|---:|---:|
| A, WT | 5,06 | 30,92 | 0,23 | 5,06 |
| A, W252 | 85,36 | 73,56 | 97,15 | 85,36 |
| B, WT | 63,60 | 4,22 | 33,51 | 33,51 |
| B, W252 | 97,87 | 92,51 | 60,90 | 92,51 |

Le rapprochement de L503 se retrouve dans les deux orientations. La liaison avec Q498 varie fortement entre départs. Pour W252 sur B, elle occupe 52,45 %, 1,29 % et 0,15 % des trames. Dans [les blocs communs](replicas/common_blocks.csv), `partner` désigne la chaîne non mutée du même hétérodimère. Les intervalles temporels d’une trajectoire et les deux chaînes sont corrélés.

- **E** mesure une distance minimale sous 3,5 Å entre atomes lourds latéraux de 252 et OE1/OE2 de E540. Avec le tryptophane, cette distance ne définit plus un pont salin.
- **L** mesure une distance minimale sous 4,5 Å entre atomes lourds des chaînes latérales 252 et L503.
- **Q** demande une distance NE2 de Q498 à O du squelette de 252 ≤ 3,5 Å et au moins un angle NE2–H–O ≥ 150°. Les calculs utilisent l’image périodique la plus proche.
- **Énergies** en kJ/mol. `LJ` et `CoulSR` sont les termes directs à courte portée. `side` limite le calcul aux chaînes latérales. Les énergies excluent notamment la partie réciproque de PME et l’entropie. Elles ne suffisent pas à établir une stabilisation thermodynamique. Les premières fenêtres de sept répliques précèdent le raccordement des neuf.
- Les [38 contrôles](controls/effects.csv) de 840 ps incluent les conditions libres et imposées. [Les mesures brutes](controls/metrics.zip) comprennent 11 blocs par condition. Vérifier la réussite de chaque contrainte avant d’interpréter la réponse de l’eau. Les prédictions SuperWater, les mesures en eau explicite et l’hydrolyse de l’ATP correspondent à trois questions distinctes.

### Recalcul des contacts

Chaque `*-site.npz` contient `ps` (temps en ps), `indices` (indices atomiques d’origine à partir de zéro), `pm` (coordonnées entières en picomètres, trame × 150 × 3) et `box_nm` (longueurs de la boîte orthorhombique en nm). Les fichiers `*-atoms.csv` donnent les correspondances dans le même ordre. Utiliser les cartes WT, A ou B du bon dossier. [Le script](recompute.py) recalcule et compare 66 occupations à partir de ces coordonnées, avec contrôle du pas de 7 ps.

Dans [production](production/), `series.npz` contient les séries temporelles par variante et chaîne, par exemple `RWA_L503` en Å et `RWA_L` en booléens. Les deux fichiers `*-sample.xtc` conservent 34 078 atomes du soluté, une trame tous les 1 400 ps puis la dernière, soit 73 trames par système. Leur fichier `*-solute.gro` fixe l’ordre des atomes et donne les coordonnées finales sans vitesses. Un GRO seul ne décrit pas le champ de force. Les deux XTC d’origine de 14 286 trames chacun, soit 3,71 Go, sont identifiés par leurs [empreintes](replicas/energies/inputs.csv). Ils restent hors dépôt.

## 2. Phosphorylation, CC2 et ADN

| Série | Couverture observée | Données à utiliser |
|---|---|---|
| T582, départs indépendants | 3 × 11 ns et 3 × 11,5 ns, analyse commune à 11 ns | [Mesures](T582/independent/) et [coordonnées](archive/T582/) |
| T582, deux nouvelles graines par condition | 12 × 11 ns, sans estradiol | [Répliques](T582/repT582/) et [coordonnées](archive/repT582/) |
| T582 et estradiol | 15 calculs, 7 × 3,5 ns et 8 × 4 ns, comparaison à 3,5 ns | [Contrastes](T582/paired_OXCL/) et [archives](archive/paired_OXCL/) |
| Six sérines | 24 × 4 ns | [Mesures](phosphoserine/six/) et [segments](archive/six/segments.csv) |
| S725 et S730 | 36 × 3 ns, neuf quadruplets | [Mesures](phosphoserine/S725-S730/) et [segments](archive/S725-S730/segments.csv) |

Pour les codes `P{WT,A,B}x{p}{e}`, p vaut 1 pour pT582 bilatérale, 0 sans phosphate. Le dernier chiffre e définit le départ sans estradiol (0), avec deux estradiols à 0,65 nm (1) ou à 1,05 nm (2, pT seulement). Le suffixe r indique la graine. Les répliques et les premiers essais restent séparés.

**Le signal de masquage change entre départs.** Pour la chaîne B, les deux nouvelles graines donnent une différence moyenne de surface masquée par 851–854 sur le motif 566–570, pT582 moins T582, de +54,64 Å² en WT, −4,84 Å² pour R252W sur A et +52,48 Å² pour R252W sur B. La surface est calculée sur une sélection partielle. Pour la chaîne A, le masquage mesuré est nul dans ces six conditions. Vérifier les deux moitiés et les écarts entre graines dans [contrastes.csv](T582/repT582/contrastes.csv). Les bornes proviennent des comparaisons entre départs, sans interprétation en intervalle de confiance.

Pour les six sérines, U désigne le témoin et S la phosphorylation bilatérale de S725, S730, S739, S743, S777 et S779. D regroupe 725 et 730, P désigne 739 et K regroupe 743, 777 et 779. Le chiffre suivant code pT582. Pour la série factorielle, X désigne pS725, Y pS730 et D les deux. T582 est intacte. L’interaction vaut D − X − Y + U à génotype, chaîne et départ identiques. Le score p100 mesure la proximité des Cα 720–783 avec les phosphates de l’ADN à une échelle de 1 nm. Contrôler aussi les seuils voisins et les contacts hors phosphates ajoutés.

Les [analyses CC2](CC2/) réutilisent des trajectoires, avec des calculs de couplage, des chemins entre résidus et des essais géométriques de liaison. Aucun de ces indicateurs ne mesure directement le recrutement de HUSH, la dégradation de MORC2, l’activité d’une kinase ou un effet hormonal.

## 3. Membranes et transport mitochondrial

| Série | Couverture | Comparaison |
|---|---|---|
| [E2mem](membranes/E2mem/) | 4 séries jusqu’à 25 ns, dont 0,1 ns de chauffe | Estradiol, ZYC-23, ZYC-26, ZYC-33 |
| [TLCL](membranes/TLCL/) | 24 × 20 ns libres | 4 composés × 2 cardiolipines × 3 départs. T tétralinoléoylée, O tétraoléoylée |
| [TLCL50](membranes/TLCL50/blocs.csv) | 16 × 50 ns, toutes les 500 ps | 4 départs pour E2, ZYC-26, idébénone et élamipretide |
| [OXCL](archive/paired_OXCL/) | 16 × 20 ns | Deux départs par condition avec une cardiolipine oxydée modélisée |

Dans OXCL, les fichiers M0 à M7 désignent dans l’ordre le témoin, l’élamipretide, E2, l’idébénone, ZYC-26 puis les associations de l’élamipretide avec chacun des trois derniers composés. Dans TLCL50, une profondeur positive indique une position vers l’intérieur par rapport au plan de référence du feuillet. Les distances sont en nm. Comparer les contacts à durée commune par départ. Pour les fenêtres d’insertion TLCL sous biais, contrôler le recouvrement avant toute interprétation du profil. Les séries libres restent séparées.

Les [modèles de Miro1](miro1/) incluent six simulations de fragments contraints de 30 ps, avec et sans acétylation de K92 humaine. [Les calculs de ligands](ligands/) sont exploratoires. Les modèles membranaires et les fragments ne mesurent ni le transport axonal ni la protection de neurones.

## 4. Chimie quantique et échantillonnage

- [Profils QM/MM](quantum/qm-dense/) et [fenêtres sous biais](quantum/umbrella/). Comparer les géométries d’eau et les paires de configurations d’une même réplique. Le signe de la variation du maximum avec L503 change selon les paires. Ces profils ne permettent pas d’attribuer une vitesse d’hydrolyse à R252W.
- [Weighted Ensemble](sampling/we-gpu/bilan.json). Huit cycles complets par variante et méthode, quatre marcheurs, soit 2 240 ps cumulées par bras. Le [registre](archive/WE/segments.csv) garde 134 segments, dont six hors comparaison. Conserver les cycles 0 à 7 et les poids. Aucun premier passage confirmé, donc aucun facteur d’accélération établi.
- [TICA, Deep-TICA, OPES, calibration et validation](sampling/). Les durées nominales de BioEmu ne constituent pas une horloge physique validée. Les essais OPES sont distincts des productions sans biais. Les [mesures de performance](benchmarks/) et les séries MPS sont des essais techniques.

## 5. Comment lire les archives

Dans [archive](archive/), les registres `segments.csv` décrivent les segments d’origine. `source_sha256` porte sur le fichier source, dont le contenu intégral peut rester hors dépôt. `heat` correspond à la chauffe, `free` à la production libre, `steer` et `win` aux étapes sous contrainte. Les colonnes `start` et `ps` sont les bornes en ps. Les fichiers `observables.csv` reprennent les séries XVG numériques par segment et fichier. Lire leurs colonnes avec `labels.csv` lorsqu’il existe.

Les `coordinates.zip` réunissent des XTC, des exemples de paramètres MDP et, sauf pour WE, des GRO d’ordre atomique. Les GRO peuvent représenter les structures de départ. Le [registre des trames T582](archive/repT582/frames.csv) illustre la taille, les bornes temporelles et le SHA-256 de chaque XTC extrait. Les doublons aux jonctions ont été retirés. T582 et repT582 conservent un point tous les 100 ps. Pour la série mixte OXCL, l’échantillon est de 250 ps pour les protéines et 500 ps pour les membranes. WE garde la dernière trame de chaque segment. Les [instantanés des pilotes](sampling/snapshots/frames.csv) ont leur propre catalogue. Les archives NPZ regroupent les tableaux numériques historiques par analyse.

**Limites de la publication.** Les systèmes solvés complets, les sauvegardes de reprise, les trajectoires volumineuses du stockage objet, les journaux d’infrastructure et les accès privés restent hors Git. Les registres et mesures de ces séries ne permettent pas de reconstruire les atomes absents. Aucune conclusion clinique ne peut être tirée de ces simulations.
