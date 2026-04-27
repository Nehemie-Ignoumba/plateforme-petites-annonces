from django.contrib import admin
from .models import Conversation, Message

class MessageInline(admin.TabularInline):
    model = Message
    extra = 1

@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ('annonce', 'acheteur', 'vendeur', 'date_derniere_activite')
    list_filter = ('date_derniere_activite',)
    inlines = [MessageInline]

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('expediteur', 'destinataire', 'date_envoi', 'lu')
    list_filter = ('lu', 'date_envoi')

    def destinataire(self, obj):
        if obj.expediteur == obj.conversation.acheteur:
            return obj.conversation.vendeur
        return obj.conversation.acheteur
    destinataire.short_description = 'Destinataire'
