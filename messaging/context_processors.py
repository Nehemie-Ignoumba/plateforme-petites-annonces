from django.db.models import Q
from .models import Conversation, Message

def unread_messages(request):
    """
    Context processor global pour injecter le nombre
    de messages non-lus dans toutes les pages (pour la navbar).
    """
    if request.user.is_authenticated:
        conversations = Conversation.objects.filter(Q(acheteur=request.user) | Q(vendeur=request.user))
        count = Message.objects.filter(
            conversation__in=conversations
        ).exclude(expediteur=request.user).filter(lu=False).count()
        return {'unread_messages_count': count}
    
    return {'unread_messages_count': 0}
