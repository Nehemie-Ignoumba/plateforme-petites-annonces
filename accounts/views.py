from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.views import View
from .forms import UserRegisterForm

class RegisterView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('annonces:home')
        form = UserRegisterForm()
        return render(request, 'accounts/register.html', {'form': form})

    def post(self, request):
        if request.user.is_authenticated:
            return redirect('annonces:home')
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Votre compte a été créé avec succès ! Vous êtes maintenant connecté.")
            return redirect('annonces:home')
        return render(request, 'accounts/register.html', {'form': form})


import csv
from django.http import HttpResponse
from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from annonces.models import Annonce, Favoris
from messaging.models import Message, Conversation
from django.db.models import Q, Count
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'accounts/dashboard.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        annonces = Annonce.objects.filter(auteur=user).order_by('-date_creation')
        context['annonces'] = annonces
        context['total_annonces'] = annonces.count()
        context['total_favoris'] = Favoris.objects.filter(annonce__auteur=user).count()
        
        conversations = Conversation.objects.filter(Q(acheteur=user) | Q(vendeur=user))
        context['messages_non_lus'] = Message.objects.filter(conversation__in=conversations).exclude(expediteur=user).filter(lu=False).count()
        
        # Données pour Chart.js (Annonces par catégorie)
        category_data = annonces.values('categorie__nom').annotate(total=Count('id'))
        context['chart_labels'] = [item['categorie__nom'] for item in category_data]
        context['chart_data'] = [item['total'] for item in category_data]
        
        return context

class ExportAnnoncesCSVView(LoginRequiredMixin, View):
    def get(self, request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="mes_annonces.csv"'
        
        writer = csv.writer(response, delimiter=';')
        writer.writerow(['Titre', 'Prix (FCFA)', 'Categorie', 'Date', 'Statut', 'Province'])
        
        annonces = Annonce.objects.filter(auteur=request.user).order_by('-date_creation')
        for a in annonces:
            writer.writerow([
                a.titre, 
                a.prix, 
                a.categorie.nom, 
                a.date_creation.strftime('%Y-%m-%d %H:%M'), 
                a.get_statut_display(),
                a.get_province_display()
            ])
        return response

class ExportAnnoncesPDFView(LoginRequiredMixin, View):
    def get(self, request):
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="mes_annonces.pdf"'
        
        doc = SimpleDocTemplate(response, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()
        
        # Titre
        elements.append(Paragraph("Mes Annonces - Leboncoin Gabon", styles['Title']))
        elements.append(Spacer(1, 20))
        
        # En-têtes du tableau
        data = [['Titre', 'Prix (FCFA)', 'Catégorie', 'Date', 'Statut']]
        
        # Données
        annonces = Annonce.objects.filter(auteur=request.user).order_by('-date_creation')
        for a in annonces:
            data.append([
                a.titre[:30] + '...' if len(a.titre) > 30 else a.titre,
                str(a.prix),
                a.categorie.nom,
                a.date_creation.strftime('%d/%m/%Y'),
                a.get_statut_display()
            ])
            
        # Style du tableau
        table = Table(data, colWidths=[150, 80, 100, 80, 80])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d6efd')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8f9fa')),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'), # Aligner les titres à gauche
        ]))
        
        elements.append(table)
        doc.build(elements)
        
        return response
