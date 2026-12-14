from django.conf import settings
from django.db import models

class TodoList(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="todo_lists")
    shared_with = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name="shared_todo_lists", blank=True,
    )
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def open_count(self):
        return self.items.filter(is_done=False).count()

class Item(models.Model):
    todo_list = models.ForeignKey(TodoList, on_delete=models.CASCADE, related_name="items")
    text = models.CharField(max_length=500)
    is_done = models.BooleanField(default=False)
    due_date = models.DateField(null=True, blank=True)
    order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "created_at"]

    def __str__(self):
        return self.text

    @property
    def is_overdue(self):
        if not self.due_date or self.is_done:
            return False
        from django.utils import timezone
        return self.due_date < timezone.localdate()