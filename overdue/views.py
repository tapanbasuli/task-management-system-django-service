from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Task
from .services import (
    OverdueTransitionError,
    mark_overdue_tasks,
    transition_task_status,
)


def _serialize_task(task: Task) -> dict:
    return {
        'id': task.id,
        'project_id': task.project_id,
        'assigned_to': task.assigned_to,
        'created_by': task.created_by,
        'title': task.title,
        'description': task.description,
        'status': task.status,
        'priority': task.priority,
        'due_date': task.due_date.isoformat() if task.due_date else None,
        'closed_at': task.closed_at.isoformat() if task.closed_at else None,
        'closed_by': task.closed_by,
    }


@api_view(['GET'])
def health_check(request):
    return Response({
        'success': True,
        'message': 'Django Overdue Task Service is healthy.',
    })


@api_view(['POST'])
def sync_overdue(request):
    result = mark_overdue_tasks()
    return Response({
        'success': True,
        'message': 'Overdue tasks synchronized.',
        'data': result,
    })


@api_view(['GET'])
def list_overdue_tasks(request):
    mark_overdue_tasks()
    tasks = Task.objects.filter(status=Task.STATUS_OVERDUE).order_by('due_date')
    return Response({
        'success': True,
        'message': 'Overdue tasks retrieved.',
        'data': [_serialize_task(t) for t in tasks],
    })


@api_view(['POST'])
def transition_task(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id)
    new_status = request.data.get('status')
    actor_role = request.data.get('role', 'user')
    actor_id = request.data.get('actor_id')

    if not new_status:
        return Response(
            {'success': False, 'message': 'Status is required.'},
            status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )

    try:
        updated = transition_task_status(
            task=task,
            new_status=new_status,
            actor_role=actor_role,
            actor_id=actor_id,
        )
    except OverdueTransitionError as exc:
        return Response(
            {'success': False, 'message': exc.message},
            status=exc.status_code,
        )

    return Response({
        'success': True,
        'message': 'Task status updated.',
        'data': _serialize_task(updated),
    })


@api_view(['POST'])
def close_overdue_task(request, task_id: int):
    task = get_object_or_404(Task, pk=task_id)
    actor_role = request.data.get('role', 'user')
    actor_id = request.data.get('actor_id')

    try:
        closed = transition_task_status(
            task=task,
            new_status=Task.STATUS_CLOSED,
            actor_role=actor_role,
            actor_id=actor_id,
        )
    except OverdueTransitionError as exc:
        return Response(
            {'success': False, 'message': exc.message},
            status=exc.status_code,
        )

    return Response({
        'success': True,
        'message': 'Overdue task closed successfully.',
        'data': _serialize_task(closed),
    })
