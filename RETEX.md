# Retour d'expérience

## Bilan général

Le projet m'a permis de me confronter à un exercice que je n'avais jamais réalisé auparavant : réaliser les tests avant le code. Je trouve cette méthode intéressante car elle permet de définir le rôle attendu des fonctions avant leur réalisation. L'objectif étant que pendant l'implémentation du code ces tests doivent passer sans que leur comportement soit altéré/ modifié. Cependant, je trouve la réalisation de cette méthode compliquée car suivant la complexité du code à produire, le nombre de tests à trouver peut être plus ou moins compliqué. Personnellement, je me suis rendu compte durant l'implémentation du code que certains de mes tests ne couvraient pas tous les cas. J'ai donc rajouté des tests supplémentaires durant l'implémentation du code. La 2ème difficulté est aussi de prévoir le découpage des fonctions pour les différentes étapes du code afin de savoir sur quelles fonctions le test portera. Enfin selon moi il est difficile de fournir des jeux de données avant l'implémentation du code pour les tests. Car selon l'implémentation du code le jeux de donnée initialement prévus peux avoir une structure différente après l'implémentation du code. Cependant le comportement de la fonctions elle ne change pas et doit toujours renvoyé le résultat attendu. 


## Ce qui a bien fonctionné

- Le découpage entre tests unitaires, tests d'API, tests d'intégration et tests
  de performance facilite la localisation des erreurs.
- Les octets binaires de référence permettent de vérifier le protocole
  indépendamment de l'encodeur et du décodeur.
- Les mocks du client HTTP rendent les erreurs réseau, les réponses HTTP et les
  réponses binaires mal formées reproductibles sans service distant.
- Les différentes cibles du `Makefile` donnent une commande simple pour lancer
  les tests, mesurer la couverture, vérifier le code et générer la documentation.

## Ce qui a moins bien fonctionné

- Le plan initial ne prévoyait pas tous les cas de test, je me suis rendu compte durant l'implémentation des tests que certains cas de test manquait donc j'ai rajouté des tests pas prévu dans le plan

- Je n'ai pas défini de jeux te test pour tous mes tests


## Ce que je ferais autrement

Lors de la réalisation du plan des tests je réaliserai un plan des fonctions en complément afin de mieux visualiser le découpage des tests par fonctions et étape du code pour essayer de couvrir les différents cas de tests plus efficacement. 

