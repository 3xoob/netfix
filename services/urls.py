from django.urls import path

from . import views as v

app_name = 'services'

urlpatterns = [
    path('', v.service_list, name='services_list'),
    path('most/', v.most_requested, name='most_requested'),
    path('search/', v.search_services, name='search'),
    path('create/', v.create, name='create'),
    path('<int:id>/', v.index, name='index'),
    path('<int:id>/request_service/', v.request_service, name='request_service'),
    path('requests/<int:request_id>/rate/', v.rate_service, name='rate_service'),
    path('<slug:field>/', v.service_field, name='services_field'),
]
