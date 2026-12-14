# Blink Live Events (récepteur)

Cet add-on fait tourner le récepteur du projet [Blink Live Events](https://github.com/CoreyHayward/ha-blink-live-events) directement dans Home Assistant. Il se déclare auprès de Blink comme un téléphone Android et reçoit chaque mouvement par le canal push de Blink, celui qui alimente les notifications de l'app. Il transmet chaque événement en quelques secondes à l'intégration **Blink Live Events**, par un webhook accessible uniquement en local.

Ce n'est pas officiel : si Blink change son système de notifications, le récepteur peut cesser de fonctionner. L'intégration Blink officielle, qui relève les caméras toutes les 5 minutes, reste alors le secours.

## Mise en route (une fois)
1. Installe l'intégration **Blink Live Events** et ajoute-la : Paramètres → Appareils et services. Ouvre **Configurer → View receiver URL** et copie l'URL.
2. Dans l'onglet **Configuration** de cet add-on, colle-la dans **URL du récepteur**. Mets **Mode** sur `sign_in_start` et enregistre, puis démarre l'add-on depuis l'onglet **Info**.
3. Le **Journal** affiche une URL de connexion Blink. Ouvre-la dans ton navigateur et connecte-toi : ton mot de passe et le code de vérification ne sont saisis que sur la page de Blink.
4. À la fin, copie l'URL complète de la page finale. Colle-la dans **URL de retour Blink**, mets **Mode** sur `sign_in_finish`, enregistre et redémarre l'add-on. Ce lien n'est valable qu'une fois et pendant 15 minutes.
5. L'add-on termine la connexion, se remet de lui-même en mode `listen`, efface l'URL de retour, puis écoute. Active **Watchdog** dans l'onglet Info.

## À savoir
- Blink n'envoie un mouvement que si le système est armé, la détection de la caméra activée et les alertes de l'app allumées.
- L'identité de notification et la session Blink sont stockées dans les données privées de l'add-on : elles sont incluses dans les sauvegardes de Home Assistant.
- Si le journal indique que Google refuse la connexion pendant plus de 15 minutes, refais la mise en route à partir de l'étape 2.
- L'image du récepteur est épinglée en `v0.2.0`, la même version que l'intégration. Mets-les à jour ensemble.
