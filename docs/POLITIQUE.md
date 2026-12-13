# Politique d'apprentissage (générée par `python -m shorts.policy`)

0 Shorts publiés avec des vues à 48 h. Récompense 0 = la moyenne de la chaîne ; +0,7 = deux fois plus de vues ; -0,7 = deux fois moins. Méthode : en-tête de `shorts/policy.py`.

**Phase 0/1 : préparation puis exploration** (docs/STRATEGIE.md section 5).

Exploration (moins de 21 Shorts mesurés) : les recettes varient beaucoup exprès. Les a priori viennent de docs/ETUDE.md ; nos chiffres les remplacent au fil des publications.

## series

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| souvenir | 0 | +0.00 | 0.49 | 12% | explorer |
| devine | 0 | +0.00 | 0.49 | 13% | explorer |
| disparu | 0 | +0.00 | 0.49 | 13% | explorer |
| premier | 0 | +0.00 | 0.49 | 12% | explorer |
| moment | 0 | +0.00 | 0.49 | 13% | explorer |
| journee | 0 | +0.00 | 0.49 | 12% | explorer |
| classement | 0 | +0.00 | 0.49 | 12% | explorer |
| tendance | 0 | +0.00 | 0.49 | 13% | explorer |

## hook

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| date+lieu | 0 | +0.00 | 0.49 | 11% | explorer |
| question | 0 | +0.00 | 0.49 | 12% | explorer |
| chiffre | 0 | +0.00 | 0.49 | 12% | explorer |
| défi | 0 | +0.00 | 0.49 | 11% | explorer |
| pov | 0 | +0.00 | 0.49 | 12% | explorer |
| réaction | 0 | +0.00 | 0.49 | 11% | explorer |
| situation | 0 | +0.00 | 0.49 | 12% | explorer |
| adieu | 0 | +0.00 | 0.49 | 11% | explorer |
| aucun | 0 | -0.10 | 0.49 | 8% | explorer |

## format

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| montage | 0 | +0.10 | 0.49 | 56% | explorer |
| clip | 0 | +0.00 | 0.49 | 44% | explorer |

## durée

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| <15 s | 0 | +0.00 | 0.49 | 26% | explorer |
| 15-25 s | 0 | +0.00 | 0.49 | 27% | explorer |
| 25-40 s | 0 | +0.00 | 0.49 | 26% | explorer |
| >40 s | 0 | -0.10 | 0.49 | 21% | explorer |

## narration

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| oui | 0 | +0.15 | 0.49 | 58% | explorer |
| non | 0 | +0.00 | 0.49 | 42% | explorer |

## fin

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| boucle | 0 | +0.10 | 0.49 | 39% | explorer |
| question | 0 | +0.00 | 0.49 | 31% | explorer |
| sèche | 0 | +0.00 | 0.49 | 30% | explorer |

## son calé

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| oui | 0 | +0.10 | 0.49 | 55% | explorer |
| non | 0 | +0.00 | 0.49 | 45% | explorer |

## look

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| clean | 0 | +0.00 | 0.49 | 50% | explorer |
| vhs | 0 | +0.00 | 0.49 | 50% | explorer |

## jour

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| lun | 0 | +0.00 | 0.49 | 14% | explorer |
| mar | 0 | +0.00 | 0.49 | 15% | explorer |
| mer | 0 | +0.00 | 0.49 | 16% | explorer |
| jeu | 0 | +0.00 | 0.49 | 14% | explorer |
| ven | 0 | +0.00 | 0.49 | 14% | explorer |
| sam | 0 | +0.00 | 0.49 | 14% | explorer |
| dim | 0 | +0.00 | 0.49 | 14% | explorer |

## créneau

| Option | Essais | Récompense estimée | ± | P(meilleure) | Décision |
|---|---|---|---|---|---|
| matin | 0 | +0.00 | 0.49 | 24% | explorer |
| midi | 0 | +0.00 | 0.49 | 25% | explorer |
| après-midi | 0 | +0.00 | 0.49 | 25% | explorer |
| soir | 0 | +0.00 | 0.49 | 26% | explorer |

## Recettes pour les prochains Shorts (à suivre par preparer-semaine et creer-short)

Chaque recette dit QUOI essayer ; le clip choisi doit s'y prêter vraiment (sinon prendre la recette suivante, jamais forcer un faux souvenir).

**joker** = tiré au hasard pur : y essayer en plus une idée nouvelle (un format vu dans `data/veille/` ou une intuition hors des cases) et la décrire dans `rationale` ; si elle marche, on l'ajoute aux options.

| # | type | series | hook | format | durée | narration | fin | son calé | look |
|---|---|---|---|---|---|---|---|---|---|
| 1 | thompson | tendance | pov | clip | 15-25 s | oui | boucle | non | clean |
| 2 | thompson | classement | question | montage | 25-40 s | oui | sèche | oui | clean |
| 3 | thompson | moment | situation | clip | <15 s | non | boucle | oui | clean |
| 4 | joker | moment | date+lieu | montage | <15 s | oui | sèche | oui | vhs |
| 5 | thompson | disparu | adieu | clip | 25-40 s | non | question | non | clean |
| 6 | thompson | premier | aucun | clip | 25-40 s | oui | question | non | vhs |
| 7 | thompson | classement | chiffre | montage | 15-25 s | non | sèche | oui | vhs |

Publication : jour estimé le meilleur **lun**, créneau **matin** (jour et créneau restent variés tant qu'ils sont « explorer »).

