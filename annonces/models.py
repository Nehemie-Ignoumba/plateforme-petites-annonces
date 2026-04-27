from django.db import models
from django.contrib.auth.models import User

PROVINCES_GABON = (
    ('estuaire', 'Estuaire'),
    ('haut_ogooue', 'Haut-Ogooué'),
    ('moyen_ogooue', 'Moyen-Ogooué'),
    ('ngounie', 'Ngounié'),
    ('nyanga', 'Nyanga'),
    ('ogooue_ivindo', 'Ogooué-Ivindo'),
    ('ogooue_lolo', 'Ogooué-Lolo'),
    ('ogooue_maritime', 'Ogooué-Maritime'),
    ('woleu_ntem', 'Woleu-Ntem'),
)

STATUT_ANNONCE = (
    ('actif', 'Actif'),
    ('vendu', 'Vendu'),
    ('suspendu', 'Suspendu'),
)

class Categorie(models.Model):
    nom = models.CharField(max_length=100)
    icone = models.CharField(max_length=50, help_text="Classe FontAwesome (ex: fa-solid fa-car)")

    def __str__(self):
        return self.nom

class Annonce(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField()
    prix = models.DecimalField(max_digits=10, decimal_places=0, help_text="Prix en FCFA")
    categorie = models.ForeignKey(Categorie, on_delete=models.CASCADE, related_name="annonces")
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="annonces")
    date_creation = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=STATUT_ANNONCE, default='actif')
    is_active = models.BooleanField(default=True, verbose_name="Actif (Modération)")
    province = models.CharField(max_length=50, choices=PROVINCES_GABON)
    ville_ou_quartier = models.CharField(max_length=100)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return self.titre

class AnnonceImage(models.Model):
    annonce = models.ForeignKey(Annonce, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="annonces/")
    est_principale = models.BooleanField(default=False)

    def __str__(self):
        return f"Image pour {self.annonce.titre}"

    def save(self, *args, **kwargs):
        if self.est_principale:
            # S'assurer qu'une seule image est principale
            AnnonceImage.objects.filter(annonce=self.annonce).update(est_principale=False)
        super().save(*args, **kwargs)

class Favoris(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favoris")
    annonce = models.ForeignKey(Annonce, on_delete=models.CASCADE, related_name="favoris_utilisateurs")
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('utilisateur', 'annonce')

    def __str__(self):
        return f"{self.utilisateur.username} -> {self.annonce.titre}"
