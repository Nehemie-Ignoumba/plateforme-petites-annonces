from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.validators import RegexValidator

# Patch du validateur pour autoriser les espaces
class SpaceUsernameValidator(RegexValidator):
    regex = r'^[\w.@+\-\s]+\Z'
    message = "Le nom d'utilisateur peut contenir des lettres, chiffres, espaces et des caractères spéciaux."

# On remplace le validateur par défaut du modèle User de Django
User._meta.get_field('username').validators = [SpaceUsernameValidator()]

class UserRegisterForm(UserCreationForm):
    username = forms.CharField(
        label="Nom d'utilisateur (Pseudo ou Prénom + Nom)",
        max_length=150,
        help_text="Vous pouvez utiliser des espaces.",
        validators=[SpaceUsernameValidator()]
    )
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email']
