from django import forms
from .models import Annonce, Categorie, PROVINCES_GABON

class AnnonceForm(forms.ModelForm):
    image = forms.ImageField(required=False, label="Image principale")

    class Meta:
        model = Annonce
        fields = ['titre', 'description', 'prix', 'categorie', 'province', 'ville_ou_quartier']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

from django.contrib.auth.models import User

class AnnonceSearchForm(forms.Form):
    query = forms.CharField(required=False, label="Que recherchez-vous ?", widget=forms.TextInput(attrs={'placeholder': 'Mot-clé...'}))
    categorie = forms.ModelChoiceField(queryset=Categorie.objects.all(), required=False, empty_label="Toutes les catégories")
    province = forms.ChoiceField(choices=[('', 'Tout le Gabon')] + list(PROVINCES_GABON), required=False)
    prix_min = forms.DecimalField(required=False, min_value=0, label="Prix minimum", widget=forms.NumberInput(attrs={'placeholder': 'Min (FCFA)'}))
    prix_max = forms.DecimalField(required=False, min_value=0, label="Prix maximum", widget=forms.NumberInput(attrs={'placeholder': 'Max (FCFA)'}))
    utilisateur = forms.ModelChoiceField(queryset=User.objects.filter(is_active=True), required=False, empty_label="Tous les vendeurs", label="Vendeur")
    date_publication = forms.ChoiceField(
        choices=[('', 'Toutes les dates'), ('24h', 'Moins de 24h'), ('7j', 'Moins de 7 jours'), ('30j', 'Moins de 30 jours')],
        required=False, label="Publié depuis"
    )
