from django.core.management.base import BaseCommand

from overdue.services import mark_overdue_tasks


class Command(BaseCommand):
    help = 'Automatically mark tasks past their due date (and not DONE/CLOSED) as OVERDUE.'

    def handle(self, *args, **options):
        result = mark_overdue_tasks()
        self.stdout.write(
            self.style.SUCCESS(
                f"Overdue sync complete. Updated {result['updated_count']} task(s): {result['task_ids']}"
            )
        )

