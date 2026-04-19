from django.urls import path
from . import views

urlpatterns = [
    # API for user widget
    path('api/messages/', views.get_messages, name='get_messages'),
    path('api/send/', views.send_message, name='send_message'),
    
    # Admin page to view chats
    path('admin_chat/', views.admin_chat_list, name='admin_chat_list'),
    path('admin_chat/<int:user_id>/', views.admin_chat_detail, name='admin_chat_detail'),
    path('admin_chat/api/<int:user_id>/', views.admin_get_messages, name='admin_get_messages'),
    path('admin_chat/api/<int:user_id>/send/', views.admin_send_message, name='admin_send_message'),
]
