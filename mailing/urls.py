from django.urls import path
from mailing import views
from mailing.apps import MailingConfig

app_name = MailingConfig.name

urlpatterns = [
    path("", views.home, name="home"),  # Главная страница
    path("clients/", views.ClientListView.as_view(), name="clients_list"),
    path("client/<int:pk>/", views.ClientDetailView.as_view(), name="client_detail"),
    path("client/new/", views.ClientCreateView.as_view(), name="client_create"),
    path(
        "client/<int:pk>/edit/", views.ClientUpdateView.as_view(), name="client_update"
    ),
    path(
        "client/<int:pk>/delete/",
        views.ClientDeleteView.as_view(),
        name="client_delete",
    ),
    path("messages/", views.MessageListView.as_view(), name="messages_list"),
    path("message/<int:pk>/", views.MessageDetailView.as_view(), name="message_detail"),
    path("message/new/", views.MessageCreateView.as_view(), name="message_create"),
    path(
        "message/<int:pk>/edit/",
        views.MessageUpdateView.as_view(),
        name="message_update",
    ),
    path(
        "message/<int:pk>/delete/",
        views.MessageDeleteView.as_view(),
        name="message_delete",
    ),
    path("mailings/", views.MailingListView.as_view(), name="mailings_list"),
    path("mailing/<int:pk>/", views.MailingDetailView.as_view(), name="mailing_detail"),
    path("mailing/new/", views.MailingCreateView.as_view(), name="mailing_create"),
    path(
        "mailing/<int:pk>/edit/",
        views.MailingUpdateView.as_view(),
        name="mailing_update",
    ),
    path(
        "mailing/<int:pk>/delete/",
        views.MailingDeleteView.as_view(),
        name="mailing_delete",
    ),
    path("mailing/<int:mailing_id>/send/", views.send_mailing, name="send_mailing"),
    path("attempts/", views.AttemptListView.as_view(), name="attempts_list"),
    path("statistics/", views.statistics, name="statistics"),
]
