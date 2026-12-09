from django.urls import path

from . import views

urlpatterns = [
    path('health/', views.health_check, name='health-check'),
    path('overdue/sync/', views.sync_overdue, name='overdue-sync'),
    path('overdue/tasks/', views.list_overdue_tasks, name='overdue-list'),
    path('overdue/tasks/<int:task_id>/transition/', views.transition_task, name='overdue-transition'),
    path('overdue/tasks/<int:task_id>/close/', views.close_overdue_task, name='overdue-close'),
]

