from django.urls import path
from . import views as v

app_name = "main"

urlpatterns = [
    path('', v.home, name='home'),
    path('logout/', v.logout, name='logout'),
    path('stories/new/', v.story_create, name='story_create'),
    path('stories/<int:pk>/feature/', v.story_feature, name='story_feature'),
]
