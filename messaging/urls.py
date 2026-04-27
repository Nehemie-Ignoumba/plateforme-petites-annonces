from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('inbox/', views.InboxView.as_view(), name='inbox'),
    path('annonce/<int:pk>/contacter/', views.SendMessageView.as_view(), name='send_message'),
    path('conversation/<int:pk>/', views.ConversationView.as_view(), name='conversation'),
    path('message/<int:pk>/delete/', views.DeleteMessageView.as_view(), name='delete_message'),
]
