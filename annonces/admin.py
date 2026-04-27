from django.contrib import admin
from .models import Categorie, Annonce, AnnonceImage, Favoris

@admin.register(Categorie)
class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom', 'icone')
    search_fields = ('nom',)

class AnnonceImageInline(admin.TabularInline):
    model = AnnonceImage
    extra = 1

@admin.action(description="Activer les annonces sélectionnées")
def activer_annonces(modeladmin, request, queryset):
    queryset.update(is_active=True)

@admin.action(description="Désactiver les annonces sélectionnées")
def desactiver_annonces(modeladmin, request, queryset):
    queryset.update(is_active=False)

@admin.register(Annonce)
class AnnonceAdmin(admin.ModelAdmin):
    list_display = ('titre', 'prix', 'auteur', 'date_creation', 'is_active')
    search_fields = ('titre', 'description')
    list_filter = ('date_creation', 'is_active', 'categorie')
    list_editable = ('is_active',)
    actions = [activer_annonces, desactiver_annonces]
    inlines = [AnnonceImageInline]

@admin.register(Favoris)
class FavorisAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'annonce', 'date_ajout')
