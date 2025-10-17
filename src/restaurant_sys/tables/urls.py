from django.urls import path
from tables.views import TableCreateView, TableEditFormView, TableDeleteView, TableRestoreView

app_name = 'tables'

urlpatterns = [
    path('create/', TableCreateView.as_view(), name='table_create'),
    path('<int:pk>/edit/', TableEditFormView.as_view(), name='table_edit_form'),
    path('<int:pk>/delete/', TableDeleteView.as_view(), name='table_delete'),
    path('<int:pk>/restore/', TableRestoreView.as_view(), name='table_restore'),
]
