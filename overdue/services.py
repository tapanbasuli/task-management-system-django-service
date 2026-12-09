from django.db import transaction
from django.utils import timezone

from .models import Task


class OverdueTransitionError(Exception):
    def __init__(self, message: str, status_code: int = 422):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def mark_overdue_tasks() -> dict:
    """
    Automatically transition any task past its due date and not marked DONE/CLOSED
    into OVERDUE status.
    """
    today = timezone.localdate()
    eligible_qs = Task.objects.filter(due_date__lt=today).exclude(
        status__in=[Task.STATUS_DONE, Task.STATUS_OVERDUE, Task.STATUS_CLOSED]
    )

    task_ids = list(eligible_qs.values_list('id', flat=True))
    if not task_ids:
        return {'updated_count': 0, 'task_ids': []}

    with transaction.atomic():
        updated_count = Task.objects.filter(id__in=task_ids).update(
            status=Task.STATUS_OVERDUE,
            updated_at=timezone.now(),
        )

    return {
        'updated_count': updated_count,
        'task_ids': task_ids,
    }


def transition_task_status(
    task: Task,
    new_status: str,
    actor_role: str = 'user',
    actor_id: int | None = None,
) -> Task:
    """
    Enforce overdue business rules:
    1. Tasks past their due date and not DONE/CLOSED automatically become OVERDUE.
    2. Overdue tasks cannot return to IN_PROGRESS (WIP).
    3. Only Admins can close overdue tasks.
    """
    if new_status not in Task.VALID_STATUSES:
        raise OverdueTransitionError(f'Invalid status: {new_status}', status_code=422)

    if task.is_past_due() and task.status != Task.STATUS_OVERDUE:
        task.status = Task.STATUS_OVERDUE
        task.updated_at = timezone.now()
        task.save(update_fields=['status', 'updated_at'])

    if task.status == Task.STATUS_OVERDUE:
        if new_status == Task.STATUS_IN_PROGRESS:
            raise OverdueTransitionError(
                'Overdue tasks cannot return to IN_PROGRESS.',
                status_code=422,
            )

        if new_status == Task.STATUS_CLOSED and actor_role != 'admin':
            raise OverdueTransitionError(
                'Only Admins can close overdue tasks.',
                status_code=403,
            )

        if actor_role != 'admin' and new_status != Task.STATUS_DONE:
            raise OverdueTransitionError(
                'Overdue tasks can only be marked DONE or closed by an Admin.',
                status_code=422,
            )

    if new_status == Task.STATUS_CLOSED and actor_role != 'admin':
        raise OverdueTransitionError(
            'Only Admins can close tasks.',
            status_code=403,
        )

    task.status = new_status
    task.updated_at = timezone.now()
    update_fields = ['status', 'updated_at']

    if new_status == Task.STATUS_CLOSED:
        task.closed_at = timezone.now()
        task.closed_by = actor_id
        update_fields.extend(['closed_at', 'closed_by'])

    task.save(update_fields=update_fields)
    return task

