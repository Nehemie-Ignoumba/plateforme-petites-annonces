from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.views import View
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth.models import User
from .models import Annonce, AnnonceImage, Categorie, Favoris
from .forms import AnnonceForm, AnnonceSearchForm

class AnnonceListView(ListView):
    model = Annonce
    template_name = 'annonces/annonce_list.html'
    context_object_name = 'annonces'
    paginate_by = 12

    def get_queryset(self):
        queryset = Annonce.objects.filter(statut='actif', is_active=True)
        form = AnnonceSearchForm(self.request.GET)
        if form.is_valid():
            q = form.cleaned_data.get('query')
            cat = form.cleaned_data.get('categorie')
            prov = form.cleaned_data.get('province')
            p_min = form.cleaned_data.get('prix_min')
            p_max = form.cleaned_data.get('prix_max')
            utilisateur = form.cleaned_data.get('utilisateur')
            date_pub = form.cleaned_data.get('date_publication')

            if q:
                queryset = queryset.filter(Q(titre__icontains=q) | Q(description__icontains=q))
            if cat:
                queryset = queryset.filter(categorie=cat)
            if prov:
                queryset = queryset.filter(province=prov)
            if p_min is not None:
                queryset = queryset.filter(prix__gte=p_min)
            if p_max is not None:
                queryset = queryset.filter(prix__lte=p_max)
            if utilisateur:
                queryset = queryset.filter(auteur=utilisateur)
            
            if date_pub == '24h':
                queryset = queryset.filter(date_creation__gte=timezone.now() - timedelta(days=1))
            elif date_pub == '7j':
                queryset = queryset.filter(date_creation__gte=timezone.now() - timedelta(days=7))
            elif date_pub == '30j':
                queryset = queryset.filter(date_creation__gte=timezone.now() - timedelta(days=30))
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = AnnonceSearchForm(self.request.GET)
        get_params = self.request.GET.copy()
        if 'page' in get_params:
            del get_params['page']
        context['get_params'] = get_params.urlencode()
        
        # KPIs globaux pour la page d'accueil
        context['total_annonces_global'] = Annonce.objects.filter(statut='actif', is_active=True).count()
        context['total_utilisateurs_global'] = User.objects.filter(is_active=True).count()
        context['total_categories_global'] = Categorie.objects.count()
        
        return context

class AnnonceDetailView(DetailView):
    model = Annonce
    template_name = 'annonces/annonce_detail.html'
    context_object_name = 'annonce'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['is_favori'] = Favoris.objects.filter(utilisateur=self.request.user, annonce=self.object).exists()
        else:
            context['is_favori'] = False
        return context

class AnnonceCreateView(LoginRequiredMixin, CreateView):
    model = Annonce
    form_class = AnnonceForm
    template_name = 'annonces/annonce_form.html'
    success_url = reverse_lazy('annonces:home')

    def form_valid(self, form):
        form.instance.auteur = self.request.user
        response = super().form_valid(form)
        image_file = form.cleaned_data.get('image')
        if image_file:
            AnnonceImage.objects.create(annonce=self.object, image=image_file, est_principale=True)
        messages.success(self.request, "Votre annonce a été publiée !")
        return response

class AnnonceUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Annonce
    form_class = AnnonceForm
    template_name = 'annonces/annonce_form.html'
    
    def get_success_url(self):
        return reverse_lazy('annonces:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        response = super().form_valid(form)
        image_file = form.cleaned_data.get('image')
        if image_file:
            AnnonceImage.objects.filter(annonce=self.object).delete() # V1 simplifiée
            AnnonceImage.objects.create(annonce=self.object, image=image_file, est_principale=True)
        messages.success(self.request, "Votre annonce a été mise à jour.")
        return response

    def test_func(self):
        return self.request.user == self.get_object().auteur

class AnnonceDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Annonce
    template_name = 'annonces/annonce_confirm_delete.html'
    success_url = reverse_lazy('annonces:home')

    def test_func(self):
        return self.request.user == self.get_object().auteur
        
    def form_valid(self, form):
        messages.success(self.request, "Annonce supprimée avec succès.")
        return super().form_valid(form)

class ToggleFavoriView(LoginRequiredMixin, View):
    def post(self, request, pk, *args, **kwargs):
        annonce = get_object_or_404(Annonce, pk=pk)
        favori, created = Favoris.objects.get_or_create(utilisateur=request.user, annonce=annonce)
        if not created:
            favori.delete()
            messages.info(request, "Annonce retirée de vos favoris.")
        else:
            messages.success(request, "Annonce ajoutée à vos favoris !")
        return redirect('annonces:detail', pk=pk)

class FavorisListView(LoginRequiredMixin, ListView):
    model = Annonce
    template_name = 'annonces/favoris_list.html'
    context_object_name = 'annonces'
    paginate_by = 12

    def get_queryset(self):
        favoris_ids = Favoris.objects.filter(utilisateur=self.request.user).values_list('annonce_id', flat=True)
        return Annonce.objects.filter(id__in=favoris_ids).order_by('-date_creation')
