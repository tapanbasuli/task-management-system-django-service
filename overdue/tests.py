from datetime import timedelta

from django.core.management import call_command
from django.db import connection
from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from overdue.models import Task


class OverdueTaskHandlingTests(TransactionTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with connection.schema_editor() as schema_editor:
            if Task._meta.db_table not in connection.introspection.table_names():
                schema_editor.create_model(Task)

    def setUp(self):
        self.client = APIClient()
        self.today = timezone.localdate()

        self.past_due_todo = Task.objects.create(
            project_id=1,
            assigned_to=2,
            created_by=1,
            title='Past Due TODO',
            status=Task.STATUS_TODO,
            priority='HIGH',
            due_date=self.today - timedelta(days=2),
        )
        self.past_due_done = Task.objects.create(
            project_id=1,
            assigned_to=2,
            created_by=1,
            title='Past Due DONE',
            status=Task.STATUS_DONE,
            priority='LOW',
            due_date=self.today - timedelta(days=2),
        )
        self.future_task = Task.objects.create(
            project_id=1,
            assigned_to=2,
            created_by=1,
            title='Future Task',
            status=Task.STATUS_IN_PROGRESS,
            priority='MEDIUM',
            due_date=self.today + timedelta(days=3),
        )

    def test_past_due_non_done_tasks_automatically_become_overdue(self):
        call_command('mark_overdue_tasks')

        self.past_due_todo.refresh_from_db()
        self.past_due_done.refresh_from_db()
        self.future_task.refresh_from_db()

        self.assertEqual(self.past_due_todo.status, Task.STATUS_OVERDUE)
        self.assertEqual(self.past_due_done.status, Task.STATUS_DONE)
        self.assertEqual(self.future_task.status, Task.STATUS_IN_PROGRESS)

    def test_overdue_task_cannot_return_to_in_progress(self):
        call_command('mark_overdue_tasks')

        url = reverse('overdue-transition', kwargs={'task_id': self.past_due_todo.id})
        response = self.client.post(
            url,
            {'status': Task.STATUS_IN_PROGRESS, 'role': 'user'},
            format='json',
        )

        self.assertEqual(response.status_code, 422)
        self.past_due_todo.refresh_from_db()
        self.assertEqual(self.past_due_todo.status, Task.STATUS_OVERDUE)

    def test_only_admins_can_close_overdue_tasks(self):
        call_command('mark_overdue_tasks')

        url = reverse('overdue-close', kwargs={'task_id': self.past_due_todo.id})

        # Regular user -> 403
        user_resp = self.client.post(url, {'role': 'user', 'actor_id': 2}, format='json')
        self.assertEqual(user_resp.status_code, 403)

        # Admin -> 200 CLOSED
        admin_resp = self.client.post(url, {'role': 'admin', 'actor_id': 1}, format='json')
        self.assertEqual(admin_resp.status_code, 200)

        self.past_due_todo.refresh_from_db()
        self.assertEqual(self.past_due_todo.status, Task.STATUS_CLOSED)
        self.assertEqual(self.past_due_todo.closed_by, 1)
