from django.contrib import admin
from django.urls import path
from polls import views

app_name = "polls"  # esto define el namespace para tus tests

urlpatterns = [
    path('admin/', admin.site.urls),

    # Raíz del sitio
    path('', views.IndexView.as_view(), name='index'),

    # URLs de polls con namespace
    path('<int:pk>/', views.DetailView.as_view(), name='detail'),
    path('<int:pk>/results/', views.ResultsView.as_view(), name='results'),
    path('<int:question_id>/vote/', views.vote, name='vote'),
]
