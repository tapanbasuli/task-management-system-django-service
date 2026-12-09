from django.conf import settings
from django.db import models
from django.utils import timezone


MANAGED = getattr(settings, 'TESTING', False)


class LaravelUser(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, default='user')

    class Meta:
        db_table = 'users'
        managed = MANAGED

    def __str__(self):
        return f'{self.name} ({self.role})'


class Project(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20, default='ACTIVE')
    created_by = models.BigIntegerField()
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'projects'
        managed = MANAGED

    def __str__(self):
        return self.name


class Task(models.Model):
    STATUS_TODO = 'TODO'
    STATUS_IN_PROGRESS = 'IN_PROGRESS'
    STATUS_DONE = 'DONE'
    STATUS_OVERDUE = 'OVERDUE'
    STATUS_CLOSED = 'CLOSED'

    VALID_STATUSES = {
        STATUS_TODO,
        STATUS_IN_PROGRESS,
        STATUS_DONE,
        STATUS_OVERDUE,
        STATUS_CLOSED,
    }

    id = models.BigAutoField(primary_key=True)
    project_id = models.BigIntegerField()
    assigned_to = models.BigIntegerField(null=True, blank=True)
    created_by = models.BigIntegerField()
    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20, default=STATUS_TODO)
    priority = models.CharField(max_length=20, default='MEDIUM')
    due_date = models.DateField()
    closed_at = models.DateTimeField(null=True, blank=True)
    closed_by = models.BigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'tasks'
        managed = MANAGED

    def is_past_due(self) -> bool:
        today = timezone.localdate()
        return (
            self.due_date < today
            and self.status not in (self.STATUS_DONE, self.STATUS_CLOSED)
        )

    def __str__(self):
        return f'{self.title} [{self.status}]'
