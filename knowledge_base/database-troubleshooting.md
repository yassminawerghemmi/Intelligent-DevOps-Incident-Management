# Diagnostic des connexions base de données
Les erreurs `connection timeout`, `connection refused` et `connection pool exhausted` peuvent indiquer une indisponibilité, un problème réseau, d'authentification ou une saturation du pool.

Vérifications :
1. Vérifier l'état de santé de la base.
2. Tester DNS et connectivité depuis l'environnement applicatif.
3. Examiner connexions actives, connexions longues et limite maximale.
4. Vérifier identifiants, certificats et règles réseau.
5. Corréler les erreurs avec les déploiements et métriques.

Remédiation prudente : corriger la cause identifiée, ajuster le pool uniquement après mesure de capacité et faire valider tout redémarrage. Une augmentation arbitraire du pool peut aggraver la saturation.
