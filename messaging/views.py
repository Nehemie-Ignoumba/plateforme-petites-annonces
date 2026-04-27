from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views import View
from django.views.generic import ListView
from django.db.models import Q
from django.core.mail import send_mail
from django.conf import settings
from annonces.models import Annonce
from .models import Conversation, Message

class InboxView(LoginRequiredMixin, ListView):
    model = Conversation
    template_name = 'messaging/inbox.html'
    context_object_name = 'conversations'

    def get_queryset(self):
        # Conversations où l'utilisateur est soit acheteur, soit vendeur
        return Conversation.objects.filter(
            Q(acheteur=self.request.user) | Q(vendeur=self.request.user)
        ).distinct()

class ConversationView(LoginRequiredMixin, View):
    def get(self, request, pk):
        conversation = get_object_or_404(Conversation, pk=pk)
        
        # Vérification sécurité : seul l'acheteur ou le vendeur peut voir la conversation
        if request.user not in [conversation.acheteur, conversation.vendeur]:
            return redirect('annonces:home')

        # Marquer comme lu les messages reçus par ce user
        conversation.messages.exclude(expediteur=request.user).update(lu=True)
        
        return render(request, 'messaging/conversation.html', {
            'conversation': conversation,
            'messages': conversation.messages.all()
        })

    def post(self, request, pk):
        conversation = get_object_or_404(Conversation, pk=pk)
        
        # Vérification sécurité
        if request.user not in [conversation.acheteur, conversation.vendeur]:
            return redirect('annonces:home')

        contenu = request.POST.get('contenu')
        if contenu and contenu.strip():
            Message.objects.create(
                conversation=conversation,
                expediteur=request.user,
                contenu=contenu.strip()
            )
            conversation.save() # Mise a jour de la date de derniere activite
            
            # Notification par email
            destinataire = conversation.vendeur if request.user == conversation.acheteur else conversation.acheteur
            try:
                send_mail(
                    subject=f"Nouveau message de {request.user.username} sur Leboncoin Gabon",
                    message=f"Bonjour {destinataire.username},\n\nVous avez reçu un nouveau message concernant l'annonce '{conversation.annonce.titre}'.\n\nConnectez-vous pour lui répondre !\n\nL'équipe Leboncoin Gabon.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[destinataire.email],
                    fail_silently=True,
                )
            except Exception:
                pass
            
        return redirect('messaging:conversation', pk=conversation.pk)

class SendMessageView(LoginRequiredMixin, View):
    def get(self, request, pk):
        annonce = get_object_or_404(Annonce, pk=pk)
        if request.user == annonce.auteur:
            return redirect('annonces:detail', pk=pk)
            
        # Chercher la conversation avec ce user pour cette annonce si elle existe
        conversation = Conversation.objects.filter(
            acheteur=request.user, 
            vendeur=annonce.auteur, 
            annonce=annonce
        ).first()

        if conversation:
            # S'il y a déjà une conversation, on redirige vers le fil principal
            return redirect('messaging:conversation', pk=conversation.pk)

        # Sinon, vue de formulaire initial (vide)
        return render(request, 'messaging/send_message_direct.html', {'annonce': annonce})

    def post(self, request, pk):
        annonce = get_object_or_404(Annonce, pk=pk)
        if request.user == annonce.auteur:
            return redirect('annonces:detail', pk=pk)
            
        contenu = request.POST.get('contenu')
        if contenu and contenu.strip():
            conversation, created = Conversation.objects.get_or_create(
                acheteur=request.user, 
                vendeur=annonce.auteur, 
                annonce=annonce
            )
            Message.objects.create(
                conversation=conversation,
                expediteur=request.user,
                contenu=contenu.strip()
            )
            
            # Notification par email
            try:
                send_mail(
                    subject=f"Nouveau message de {request.user.username} sur Leboncoin Gabon",
                    message=f"Bonjour {annonce.auteur.username},\n\nVous avez reçu un nouveau message concernant votre annonce '{annonce.titre}'.\n\nConnectez-vous pour lui répondre !\n\nL'équipe Leboncoin Gabon.",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[annonce.auteur.email],
                    fail_silently=True,
                )
            except Exception:
                pass
                
            return redirect('messaging:conversation', pk=conversation.pk)
        return redirect('messaging:send_message', pk=pk)

class DeleteMessageView(LoginRequiredMixin, View):
    def post(self, request, pk):
        message = get_object_or_404(Message, pk=pk, expediteur=request.user)
        conversation_pk = message.conversation.pk
        message.delete()
        return redirect('messaging:conversation', pk=conversation_pk)
