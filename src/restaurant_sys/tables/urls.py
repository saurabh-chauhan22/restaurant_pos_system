from django.urls import path
from . import views

app_name = 'tables'

urlpatterns = [
    path('', views.TableListView.as_view(), name='table_list'),
    path('create/', views.TableCreateView.as_view(), name='table_create'),
    path('edit-form/<int:table_id>/', views.TableEditFormView.as_view(), name='table_edit_form'),
    path('update/<int:table_id>/', views.TableUpdateView.as_view(), name='table_update'),
    path('delete/<int:table_id>/', views.TableDeleteView.as_view(), name='table_delete'),
    path('api/tables/', views.get_tables_json, name='tables_json'),
]
