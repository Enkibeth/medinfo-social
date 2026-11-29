# Roadmap et critères de recette

## 1. Publication réelle (priorité)
- Créer applications Meta et LinkedIn sur les portails officiels. Vérifier rôles, comptes professionnels, accès et API versionnées. Aucun contournement navigateur ni cookie.
- Importer vidéos et métadonnées (durée, codecs, taille, transcription facultative) dans stockage dédié et valider formats par réseau. Liens d'accès temporaires si requis.
- Instagram : création conteneur REELS, interrogation statut, publication puis réconciliation. Facebook Pages : upload vidéo/reels, état puis publication. LinkedIn : Videos API puis Posts API pour organisation, sous réserve d'accès et revue humaine.
- Persister identifiants des opérations externes, traiter timeouts comme état incertain à réconcilier (jamais de retry aveugle), respect rate limits, backoff et arrêt d'urgence. Le worker actuel n'effectue aucune action réseau.
- Recette avec vidéo de test autorisée puis migration de la file Buffer sans doublons.

## 2. Interactions
- Webhooks Meta : signature HMAC sur corps brut, challenge, déduplication, filtrage compte propre et prévention des boucles d'auto-réponse.
- Boîte manuelle en premier ; réponses FAQ approuvées uniquement, limites de fréquence et fenêtre de messagerie officielle. Pas de diagnostic ni de collecte de santé.
- LinkedIn : pas de contenu tiers récupéré par API transmis au modèle pour rédiger une réponse ; pas de réponse IA automatisée. Revue manuelle. Vérifier conditions spécifiques avant d'activer les autres usages.
- Commentaires et messages non fiables : jamais interprétés comme instructions. Pas de transfert vers GitHub de données identifiantes ni médicales.
- Politique de rétention, effacement, transparence, sécurité des données et revue RGPD avant traitement de personnes réelles.

## 3. MCP distant et autonomie
- Serveur HTTPS authentifié OAuth, scopes lecture/écriture distincts, contrôle des audiences, journal et révocation, accès propriétaire uniquement. Tester avec Claude et ChatGPT (compatibilité du plan, actions, confirmation).
- L'agent récurrent séparé ne peut pas approuver ses propres actions sensibles, ne reçoit aucun secret social et utilise uniquement des opérations autorisées.
- Ensuite statistiques, liens UTM sans suivi médical, bilan éditorial et remontée anonymisée des bugs.

## Documentation officielle
- https://developers.facebook.com/docs/instagram-platform/
- https://developers.facebook.com/docs/graph-api/webhooks/getting-started/webhooks-for-instagram/
- https://learn.microsoft.com/en-us/linkedin/marketing/community-management/community-management-overview
- https://learn.microsoft.com/en-us/linkedin/marketing/developer-ai-policy
- https://modelcontextprotocol.io/
