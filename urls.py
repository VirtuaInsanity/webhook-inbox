from django.urls import path

from inbox.views import accept

urlpatterns = [path("events/", accept)]
