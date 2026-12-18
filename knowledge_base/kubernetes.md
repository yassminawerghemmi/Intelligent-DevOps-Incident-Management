# Incidents Kubernetes
## CrashLoopBackOff
Examiner les événements du Pod, les logs du conteneur précédent, variables, secrets, probes et dépendances. Comparer le manifeste à la dernière version stable.

## ImagePullBackOff
Vérifier le nom et tag de l'image, l'accès au registre, les imagePullSecrets et les quotas.

## Déploiement
Avant un rollback, identifier le changement responsable, évaluer l'impact et obtenir l'approbation de l'opérateur. Ne pas supprimer les ressources avant collecte des événements.
