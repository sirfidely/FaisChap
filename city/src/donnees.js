/**
 * Contenu du guide. Chaque quartier contient des parcours ; chaque étape est
 * [écran du téléphone, élément à toucher (ou null), titre, quoi faire et pourquoi, ce qui se passe ensuite, chapitre (facultatif)].
 * Parcours filmé (video) : le premier élément de l'étape est le moment de la vidéo, en secondes.
 * Source : catalogue FaisChap (Acheter, Vendre, Livrer et rassurer, Une commande en six étapes).
 */
export const QUARTIERS = [
  { id: 'compte', nom: 'Je crée mon compte', court: 'Mon compte', phrase: 'Un seul compte pour acheter et pour vendre.', x: 12, z: 12, h: 6.4, parcours: [
    { id: 'inscription', mots: 'inscrire inscription connexion connecter sms themes', nom: 'Créer ton compte', pourquoi: 'Pour commander, poser tes questions et suivre tes colis.', etapes: [
      ['tel', 'numero', 'Entre ton numéro', 'Ton numéro de téléphone suffit pour t’inscrire.', 'Il servira à te reconnaître à chaque connexion.'],
      ['tel', 'recevoir', 'Demande ton code', 'Touche « Recevoir mon code ».', 'Un code arrive par SMS.'],
      ['code', 'code', 'Recopie le code', 'Il prouve que ce numéro est bien à toi. Ne le donne à personne.', 'Ton compte est ouvert.'],
      ['themes', 'themes', 'Choisis ce qui te fait envie', 'Mode, beauté, téléphones… Touche les thèmes qui t’intéressent.', 'Ton fil « Pour toi » les met en avant. Tu peux les changer dans ton profil.'],
      ['profil', null, 'Ton compte est prêt', 'Tu peux acheter tout de suite. Pour vendre, tu actives l’espace vendeur dans ce même compte.'] ] } ] },

  { id: 'live', nom: 'Je découvre', court: 'Je découvre', phrase: 'Vois l’article en vidéo ou en live avant de l’acheter.', x: -12, z: -12, h: 14, parcours: [
    { id: 'decouvrir', mots: 'regarder visiteur video fil pour toi defiler aimer partager prix', nom: 'Découvrir les articles en vidéo', pourquoi: 'Pour voir l’article porté, montré, essayé avant de l’acheter.', video: { fichier: 'decouvrir.mp4', titre: 'Faire défiler le fil « Pour toi »' }, etapes: [
      [0, null, 'Regarde une vidéo', 'Dans « Pour toi », les vidéos se lancent toutes seules.', 'Si un article est à vendre, son prix et le bouton « Commander » sont affichés en bas.'],
      [3.6, null, 'Passe à la suivante', 'Glisse ton doigt vers le haut.', 'Une nouvelle vidéo arrive.'],
      [6.9, null, 'Dis que tu aimes', 'Touche le cœur, à droite. Juste en dessous, tu peux commenter ou partager.', 'Le cœur devient rouge.'],
      [8, null, 'Continue ta découverte', 'Fais défiler autant que tu veux. Une vidéo sans prix n’a pas d’article à vendre.'],
      [11, null, 'Repère le bon article', 'Regarde son prix et ce qu’il en reste : « Plus que 1 », c’est la dernière pièce.', 'Il te plaît ? Touche « Commander ».'] ] },
    { id: 'direct', mots: 'live direct visiteur commentaire question', nom: 'Regarder un live', pourquoi: 'Le vendeur te montre l’article et te répond en direct.', etapes: [
      ['accueil', 'live', 'Entre dans un live', 'Touche une vidéo marquée LIVE : le vendeur est en direct.', 'Tu vois ses articles et les questions des autres clients.'],
      ['live', 'produits', 'Vois tous les articles du live', 'Touche « Produits » pour ouvrir la liste.', 'Tu choisis celui qui te plaît, sans quitter la vidéo.'],
      ['live', 'commenter', 'Pose ta question', 'Une taille, une couleur, une matière ? Demande au vendeur. Pour écrire, il te faut un compte.', 'Le vendeur te répond en direct.'] ] } ] },

  { id: 'marche', nom: 'J’achète', court: 'J’achète', phrase: 'L’article te plaît ? Touche « Commander », il arrive chez toi.', x: 12, z: -12, h: 7, parcours: [
    { id: 'acheter', mots: 'payer paiement commander commande prix livraison adresse commune quartier wave orange money djamo', nom: 'Acheter un article', pourquoi: 'De la vidéo à la commande, sans quitter FaisChap.', video: { fichier: 'acheter.mp4', titre: 'Commander une robe vue en vidéo' }, etapes: [
      [0, null, 'Regarde les vidéos', 'Fais défiler jusqu’à l’article qui te plaît.', 'Son prix et le nombre de pièces restantes sont affichés sur la vidéo.'],
      [2, null, 'Touche « Commander »', 'Le bouton est à côté du prix.', 'Ta commande s’ouvre avec le bon article.'],
      [3.7, null, 'Dis où te livrer', 'Cherche ton lieu, ta rue ou ton quartier, puis choisis-le dans la liste. Tu peux aussi le placer sur la carte.', 'Ton adresse et ta commune se remplissent.'],
      [15.6, null, 'Vérifie ta commande', 'Ton numéro, l’article, la livraison et le total : tout est là. Touche « Continuer ».', 'Ta commande est enregistrée et tu reçois une notification.'],
      [21.8, null, 'Choisis comment payer', 'Wave, Orange Money ou Djamo. Pas prêt ? Touche « Payer plus tard ».', 'Le paiement est sécurisé par GeniusPay.'],
      [26.6, null, 'Retrouve ta commande', 'L’article t’est réservé jusqu’à l’heure affichée. Tu peux encore payer, annuler ou demander de l’aide.'] ] } ] },

  { id: 'boutique', nom: 'Je vends', court: 'Je vends', phrase: 'Importe ta vidéo depuis ta galerie ou TikTok, ajoute ton article, et reçois tes commandes.', x: -12, z: 12, h: 8.5, parcours: [
    { id: 'ouvrir', mots: 'commencer debuter creer vendeur boutique verification identite retrait', nom: 'Ouvrir ta boutique', pourquoi: 'À faire une seule fois, avant ta première vente.', etapes: [
      ['tel', 'numero', 'Commence avec ton numéro', 'Crée ton compte avec ton numéro de téléphone. Tu en as déjà un ? Connecte-toi, c’est le même.', 'Tu reçois un code par SMS et tu entres dans FaisChap.'],
      ['profil', 'vendeur', 'Active l’espace vendeur', 'Ouvre ton profil et touche « Espace vendeur ».', 'FaisChap te demande de présenter ta boutique.'],
      ['creation', 'nom', 'Présente ta boutique', 'Donne-lui un nom et dis en une phrase ce que tu vends.', 'C’est ce que les clients verront à côté de tes articles.'],
      ['creation', 'retrait', 'Indique l’adresse de retrait', 'L’endroit où le livreur viendra chercher tes colis.', 'Elle sert à trouver un livreur de ta zone.'],
      ['verif', 'piece', 'Fais vérifier ton identité', 'Ajoute une photo nette de ta pièce d’identité.', 'L’équipe FaisChap contrôle ton dossier. Une fois validée, ta boutique porte la coche verte.'] ] },
    { id: 'premier', vedette: true, mots: 'commencer debuter vendre vendeur produit article publier ajouter poster bouton commander video galerie tiktok importer filmer', nom: 'Vendre ton premier article', pourquoi: 'Ta vidéo est déjà dans ta galerie ou sur TikTok ? Quelques gestes et elle vend pour toi.', video: { fichier: 'poster-article.mp4', titre: 'Poster une montre à vendre' }, etapes: [
      [0, null, 'Touche le bouton +', 'Il est au milieu de la barre, en bas de l’écran.', 'Tu arrives dans « Ton studio ».', 'Importer ta vidéo'],
      [2.3, null, 'Choisis d’où vient ta vidéo', 'Touche « Importer depuis TikTok », ou « Poster une vidéo » pour la prendre dans ta galerie ou la filmer.', 'Ici, on prend une vidéo de la galerie.', 'Importer ta vidéo'],
      [5.6, null, 'Prends-la dans ta galerie', 'Touche « Importer », puis la vidéo de ton article.', 'Regarde-la une dernière fois, puis touche « Suivant ».', 'Importer ta vidéo'],
      [14.7, null, 'Ajoute ton article', 'Touche « Nouvel article » et écris son nom.', 'La photo est prise dans ta vidéo. Tu peux la remplacer.', 'Ajouter ton article'],
      [24, null, 'Écris ton prix', 'Le prix de l’article, en francs CFA.', 'C’est lui qui s’affichera à côté du bouton « Commander ».', 'Ajouter ton article'],
      [27.3, null, 'Indique ton stock', 'Combien de pièces as-tu ? Règle le nombre, puis touche « Créer l’article ».', 'L’article est coché : il est relié à ta vidéo.', 'Ajouter ton article'],
      [33.9, null, 'Publie', 'Vérifie que ton article est bien coché, puis touche « Publier ». C’est lui qui ajoute le bouton « Commander » à ta vidéo.', 'La publication démarre.', 'Publier'],
      [36.4, null, 'Ta vidéo est en ligne', 'Les clients la voient, avec ton prix et le bouton « Commander ».', null, 'Publier'] ] },
    { id: 'article', mots: 'cout prix tarif stock produit fiche photo ajouter', nom: 'Renseigner le prix et le stock', pourquoi: 'Pour ajouter un article sans poster de vidéo.', video: { fichier: 'prix-stock.mp4', titre: 'Ajouter une montre dans ses articles' }, etapes: [
      [0, null, 'Nomme ton article', 'Ajoute sa photo, puis écris un nom court et clair.', 'C’est ce nom que les clients liront.'],
      [8.8, null, 'Écris ton prix', 'Le prix d’une pièce, en francs CFA.', 'Relis bien les zéros avant de continuer.'],
      [13.3, null, 'Règle ton stock', 'Touche + ou − jusqu’au nombre de pièces prêtes à vendre.', 'Quand il n’y en a plus, l’article passe en rupture.'],
      [16.2, null, 'Touche « Créer l’article »', 'Tu en as plusieurs ? Choisis « Créer et en ajouter un autre ».', 'FaisChap l’enregistre.'],
      [20.4, null, 'Il est dans tes articles', 'Tu vois son prix et ce qu’il te reste. Le bouton « Stock » sert à changer la quantité.'] ] },
    { id: 'catalogue', mots: 'modifier prix stock produit', nom: 'Modifier tes articles', pourquoi: 'Un stock à jour, c’est zéro client déçu.', etapes: [
      ['catalogue', 'article', 'Ouvre un article', 'Dans « Mes articles », touche celui que tu veux changer.', 'Tu retrouves son prix, sa description et son stock.'],
      ['modifier', 'stock', 'Mets le stock à jour', 'Tu as reçu de nouvelles pièces ? Change le nombre.', 'Les clients voient tout de suite ce qui est disponible.'],
      ['modifier', 'enregistrer', 'Enregistre', 'Touche « Enregistrer ».', 'Si tu changes le prix, les commandes déjà passées gardent l’ancien.'] ] },
    { id: 'live', mots: 'direct lancer epingler presenter', nom: 'Vendre ton article en live', pourquoi: 'Tu montres, tu réponds et tu vends en même temps.', etapes: [
      ['prep', 'articles', 'Prépare tes articles', 'Coche ceux que tu vas présenter. L’accès au live dépend de certains critères.', 'Ils seront prêts à afficher pendant le direct.'],
      ['prep', 'lancer', 'Passe en direct', 'Donne un titre clair, puis touche « Lancer mon live ».', 'Les clients peuvent te rejoindre et te parler.'],
      ['hote', 'epingler', 'Présente un article', 'Touche « Présenter » quand tu le montres.', 'Il s’affiche chez les clients avec le bouton « Commander ».'],
      ['hotevente', 'commandes', 'Vois les commandes arriver', 'Continue de parler : tu n’as rien à noter.', 'Chaque commande est rangée dans « Mes commandes ».'] ] },
    { id: 'traiter', mots: 'preparer expedier vendeur qr livreur versement argent', nom: 'Envoyer l’article commandé', pourquoi: 'Côté vendeur : de la commande reçue jusqu’à ton argent.', etapes: [
      ['commandes', 'nouvelle', 'Ouvre la commande', 'Elle arrive toute seule, avec l’article et la commune du client.', 'FaisChap a déjà attribué un livreur de la zone.'],
      ['envoi', 'preparer', 'Prépare le colis', 'Vérifie l’article et la taille, puis emballe.', 'Le code QR de la commande est prêt.'],
      ['envoi', 'qr', 'Colle le code QR', 'Colle-le bien à plat sur le colis.', 'Il sert au livreur, puis au client.'],
      ['remise', 'livreur', 'Remets le colis au livreur', 'Il scanne le code devant toi.', 'Le suivi commence et le client est prévenu.'],
      ['releve', 'verse', 'Reçois ton argent', 'Le client a scanné et payé : la réception est confirmée.', 'Ton relevé montre tes ventes, tes frais et tes versements.'] ] } ] },

  { id: 'colis', nom: 'Je reçois mon colis', court: 'Je reçois', phrase: 'Suis ton article jusqu’à ta porte, et renvoie-le s’il ne va pas.', x: 0, z: -12, h: 7, parcours: [
    { id: 'recevoir', mots: 'suivre livraison livreur payer paiement qr geniuspay mobile money reception express reporte annuler refus', nom: 'Suivre et recevoir ton article', pourquoi: 'Tout ce qui se passe entre ta commande et ta porte.', video: { fichier: 'recevoir.mp4', titre: 'La livraison FaisChap expliquée', large: true }, etapes: [
      [0, null, 'Express ou reporté', 'Express : 5 heures maximum. Reporté : 1 à 2 jours, et moins cher.'],
      [2.5, null, 'Suis ton colis', 'Le vendeur colle un code QR, le livreur le scanne en récupérant le colis.', 'Le suivi commence à ce moment-là.'],
      [10.4, null, 'Scanne et paie', 'Scanne le code QR du colis et paie avec GeniusPay.', 'La réception est confirmée et le vendeur est payé.'],
      [19.2, null, 'Tu peux encore annuler', 'En express, tant que le livreur n’a pas pris le colis. En reporté, pendant 24 heures maximum, si le colis n’a pas été récupéré.'],
      [27, null, 'Si un colis est refusé', 'Le responsable paie : la société de livraison, le vendeur ou le client, selon la raison.'] ] },
    { id: 'annuler', mots: 'retour remboursement refuser refus annulation', nom: 'Annuler ou retourner un article', pourquoi: 'Pour acheter sans crainte.', etapes: [
      ['avant', 'annuler', 'Annule avant le ramassage', 'Tu as changé d’avis ? Tant que le livreur n’a pas pris le colis, touche « Annuler ma commande ».', 'Le vendeur est prévenu.'],
      ['livre', 'retour', 'Demande un retour', 'Colis déjà reçu ? Ouvre ta commande et touche « Demander un retour ».', 'FaisChap te demande ce qui ne va pas.'],
      ['retour', 'motif', 'Dis ce qui ne va pas', 'Mauvaise taille, article abîmé, pas le bon produit : choisis la raison.', 'Elle permet de savoir qui prend les frais en charge.'],
      ['retour', 'envoyer', 'Envoie ta demande', 'Touche « Envoyer ma demande ».', 'Si un colis est refusé, c’est le responsable du refus qui paie les frais.'] ] } ] },
];

/** Ordre conseillé selon ce que la personne veut faire */
export const ITINERAIRES = {
  acheter: ['live-decouvrir', 'live-direct', 'compte-inscription', 'marche-acheter', 'colis-recevoir', 'colis-annuler'],
  vendre: ['boutique-ouvrir', 'boutique-premier', 'boutique-article', 'boutique-catalogue', 'boutique-live', 'boutique-traiter'],
};

/** Tous les parcours à plat, avec leur quartier et leur clé « quartier-parcours » */
export const TOUS = QUARTIERS.flatMap(q => q.parcours.map(p => ({ ...p, q, cle: `${q.id}-${p.id}` })));

/** Parcours mis en avant à l'ouverture de la ville */
export const VEDETTE = TOUS.find(p => p.vedette);

/** Parcours ouvert quand on touche un titre de la ville : la vidéo à la une, sinon la première vidéo, sinon le premier parcours */
export const principal = q => TOUS.find(p => p.q.id === q && p.vedette) || TOUS.find(p => p.q.id === q && p.video) || TOUS.find(p => p.q.id === q);
