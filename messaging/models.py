from django.db import models
from django.contrib.auth.models import User
from annonces.models import Annonce

class Conversation(models.Model):
    acheteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations_achetees')
    vendeur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations_vendues')
    annonce = models.ForeignKey(Annonce, on_delete=models.CASCADE, related_name='conversations')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_derniere_activite = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('acheteur', 'vendeur', 'annonce')
        ordering = ['-date_derniere_activite']

    def __str__(self):
        return f"Contact pour {self.annonce.titre} avec {self.acheteur.username}"

class Message(models.Model):
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    expediteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages_envoyes')
    contenu = models.TextField()
    date_envoi = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)

    class Meta:
        ordering = ['date_envoi']

    def __str__(self):
        return f"Message de {self.expediteur.username}"
