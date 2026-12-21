---
name: spectateur
description: Regarde un Short rendu comme un inconnu qui scrolle, seconde par seconde, dit où il partirait et rend un verdict (publier / corriger / jeter) avec les corrections du brief. À utiliser après chaque rendu, avant de publier, ou quand on demande un avis, une note ou une critique d'un Short.
---

# Le spectateur

`pc/qc.py` mesure la technique (noir, volume, image figée) et donne facilement 10/10. Ici on juge **l'envie de rester**.

## 1. Regarder sans connaître l'intention
Ouvrir d'abord **seulement** `docs/controle/<short>_detail.jpg` (une image toutes les 0,5 s). Ne pas lire le
brief avant l'étape 3 : son `rationale` explique ce qu'on voulait faire, un inconnu ne le lira jamais.
Vérifier que la planche est à jour : `git log -1 --format=%ci -- docs/controle/<short>_detail.jpg` doit être plus
récent que le dernier changement de `briefs/<short>.json` et de `pc/render.py`. Sinon : demander un nouveau
rendu au PC, ne pas noter une vieille version.

## 2. Écrire ce que vit le spectateur
- **0-1 s, son coupé, sur un petit écran** : qu'est-ce que je vois ? Est-ce que je comprends sans lire ?
- **1-3 s** : quelle question me fait rester ? L'écrire en une phrase. Pas de phrase = pas d'accroche.
- **Ensuite, par tranches de 2 s** : « je reste parce que… ». Si la réponse est « j'attends », c'est là qu'il part.
- **La seconde où je pars**, une seule, et pourquoi. Il y en a toujours une : la trouver.
- **La fin** : ai-je eu ce que le début promettait ? Un vrai souvenir à écrire en commentaire ?
- **Lisibilité** : l'image du jeu occupe-t-elle assez l'écran ? deux textes à la fois ? texte coupé ?

## 3. Comparer au brief, puis aux autres Shorts
- Lire le brief : ce qu'il voulait montrer se voit-il vraiment ? Les faits (saison, lieu, date) sont-ils visibles ?
- `python -m shorts.variete` : même look, même cadre, même fin que les autres ? mêmes images qu'un autre Short ?

## 4. Verdict
| Verdict | Quand |
|---|---|
| **Publier** | la question de 1-3 s est nette et la promesse tenue ; les défauts restants sont des détails |
| **Corriger** | l'idée est bonne, une ou deux corrections précises règlent le problème |
| **Jeter** | personne d'autre que nous n'a de raison de regarder : le dire franchement, proposer un autre passage |

Note /10 dans `data/notes.json` (le planificateur garde la plus basse entre elle et le contrôle auto).
C'est un jugement d'IA, pas une prévision de vues : le dire à l'utilisateur, et ne pas refaire un Short plus de
deux fois. Après deux passages, publier ou jeter : les vrais chiffres apprennent plus qu'une troisième retouche.

Rendre : la seconde du départ, le verdict, **3 corrections au plus**, chacune écrite comme un changement du
brief (`segments[0].start` 972 → 973,5). Corriger le brief, `python -m shorts.brief check`, commit + push.
