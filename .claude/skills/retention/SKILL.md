---
name: retention
description: Lit la courbe de rétention d'un Short publié, trouve la seconde où les gens partent, la relie à ce qui était à l'écran et corrige les prochains briefs. À utiliser quand on donne une courbe, un export ou une capture de YouTube Studio, ou qu'on demande pourquoi un Short ne marche pas ou pourquoi les gens partent.
---

# Rétention : où partent-ils, et à cause de quoi ?

1. Obtenir la courbe :
   - automatique : `docs/retention/<short>.md` (écrit par `pc/retention.py` sur le PC, une fois `--login` fait) ;
   - export CSV de Studio : `python pc/retention.py <short> --csv <fichier>` (marche aussi hors du PC) ;
   - capture d'écran : lire le % à 1 s, 3 s, au milieu, à la fin et les marches, et le dire « lu à l'œil ».
2. Regarder l'image de cette seconde dans `docs/controle/<short>_detail.jpg` et la ligne du `timeline` du brief.
3. Nommer **une** fuite et **un** changement :
   - perte avant 3 s : première image ou hook. Jamais « le montage du milieu » ;
   - marche nette : ce moment précis (coupe, texte, temps mort). Couper ou remplacer ;
   - pente régulière : trop long. Raccourcir plutôt que réécrire ;
   - bosse : un passage revu. C'est ce que les gens aiment : en faire le début d'un autre Short ;
   - courbe saine mais peu de vues : le sujet, le titre ou « Viewed vs swiped away » (Studio), pas le montage.
4. Un Short publié ne se remonte pas : la leçon va dans les **prochains** briefs. Vue sur 1 Short = hypothèse
   (à noter dans `docs/BILAN.md`) ; vue sur 3 Shorts = règle (`docs/PLAYBOOK.md`, section « Nos chiffres »).
5. Sous 200 vues, la courbe bouge trop : ne rien conclure.
6. Commit + push ; à l'utilisateur, 3 lignes : la seconde, la cause, ce qu'on change.

Adapté de `yt-retention` (youtube-agent-skill, © 2026 Jake Schincariol, MIT : `../LICENCES.md`) : seuils et lecture
refaits pour des vidéos de 10 à 35 s.
