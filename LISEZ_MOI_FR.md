# EBLG443 — Compléments de remise

Ces fichiers sont un **complément non destructif** à appliquer à votre dépôt local actuel. L'archive de départ accessible ici peut être antérieure à vos modifications locales du 8 décembre 2026 : **ne remplacez pas tout votre projet avec une ancienne archive**.

## Contenu
- `docs/KALIP_HARITASI.md` : tableau complet des rôles, fichiers, alternatives, coûts et références UML.
- `docs/diagrams/*_sequence.mmd` : 4 diagrammes de séquence Mermaid (à vérifier en comparant au code local).
- `tools/eblg443_apply.py` : installation non destructive des fichiers et commentaires GoF dans les classes existantes, avec sauvegardes `.eblg443-backup`.

## Installer en PowerShell depuis le projet

1. Faites une copie de sécurité du projet. Vérifiez `git status` ; ne supprimez pas les modifications locales.
2. Extrayez **le contenu** de cette archive dans la racine du projet (dossiers `docs` et `tools`). Si Windows demande d'écraser un fichier existant, **refusez** et comparez-le d'abord.
3. Exécutez :

```powershell
python .\tools\eblg443_apply.py --check
python .\tools\eblg443_apply.py --apply
python -m compileall -q patterns
python -m pytest -q
python .\scripts\sync_doc_sources.py --check
git diff --stat
git status
```

Le script n'altère pas le comportement des classes. Avant de valider les diagrammes de séquence, vérifiez l'ordre des appels dans `loan_service`, `notification_service`, les routes et `book_service`. Les backups créés ne doivent pas être ajoutés au commit.

**Attention à la synchronisation :** `sync_doc_sources.py --check` peut détecter des changements dans les blocs générés si vos fichiers locaux diffèrent de la version examinée. Ne pas exécuter le mode écriture avant d'avoir contrôlé ces différences.

## Ce qui reste impérativement à faire
1. Retrouver les **deux annonces réelles** de changement de règles dans Sanal Kampüs / OBIS ; elles ne figurent pas dans le syllabus.
2. Implémenter ces deux exigences, produire des tests, puis placer les Git tags sur les versions réellement correspondantes. Ne pas antidater.
3. Vérifier les tests sur **votre version locale réelle**, et joindre le résultat.
4. Décrire explicitement l'utilisation d'assistants IA et les bibliothèques open source.
5. Vérifier l'historique **du dépôt GitHub évalué**, distinct de l'historique local partagé.

Aucune note de 90/100 n'est garantie : seul l'enseignant fixe et applique le barème.
