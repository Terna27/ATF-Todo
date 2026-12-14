from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Item, TodoList


class ListDetailTests(TestCase):
    def setUp(self):
        self.owner = get_user_model().objects.create_user("owner@example.com")
        self.client.force_login(self.owner)

    def test_create_redirects_to_working_detail_page(self):
        response = self.client.post(reverse("list_create"), {"name": "Release tasks"}, follow=True)
        todo_list = TodoList.objects.get(owner=self.owner, name="Release tasks")
        self.assertRedirects(response, reverse("list_detail", args=[todo_list.pk]))
        self.assertContains(response, reverse("item_clear_completed", args=[todo_list.pk]))

    def test_only_owner_can_clear_completed_items_with_post(self):
        todo_list = TodoList.objects.create(owner=self.owner, name="Release tasks")
        done = Item.objects.create(todo_list=todo_list, text="Completed", is_done=True)
        pending = Item.objects.create(todo_list=todo_list, text="Open")
        other = get_user_model().objects.create_user("other@example.com")
        other_list = TodoList.objects.create(owner=other, name="Another list")
        other_done = Item.objects.create(todo_list=other_list, text="Other completed", is_done=True)
        url = reverse("item_clear_completed", args=[todo_list.pk])

        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertEqual(self.client.post(reverse("item_clear_completed", args=[other_list.pk])).status_code, 404)
        self.assertRedirects(self.client.post(url), reverse("list_detail", args=[todo_list.pk]))
        self.assertFalse(Item.objects.filter(pk=done.pk).exists())
        self.assertTrue(Item.objects.filter(pk=pending.pk).exists())
        self.assertTrue(Item.objects.filter(pk=other_done.pk).exists())

    def test_status_filters_keep_list_totals_and_show_only_matching_items(self):
        todo_list = TodoList.objects.create(owner=self.owner, name="Release tasks")
        pending = Item.objects.create(todo_list=todo_list, text="Pending item")
        done = Item.objects.create(todo_list=todo_list, text="Done item", is_done=True)
        url = reverse("list_detail", args=[todo_list.pk])
        for status, expected in (("all", [pending, done]), ("open", [pending]), ("done", [done])):
            with self.subTest(status=status):
                response = self.client.get(url, {"filter": status})
                self.assertEqual(list(response.context["items"]), expected)
                self.assertEqual(response.context["filter_value"], status)
                self.assertContains(response, 'id="total-task-count">2')
                self.assertContains(response, 'id="pending-task-count">1')
                self.assertContains(response, 'id="completed-task-count">1')

    def test_add_rejects_past_due_date_and_accepts_today(self):
        todo_list = TodoList.objects.create(owner=self.owner, name="Release tasks")
        url = reverse("item_add", args=[todo_list.pk])
        today = timezone.localdate()
        response = self.client.post(url, {"text": "New task", "due_date": today - timedelta(days=1)})
        self.assertContains(response, "Choose today or a future date.")
        self.assertFalse(todo_list.items.exists())
        self.assertRedirects(
            self.client.post(url, {"text": "New task", "due_date": today}),
            reverse("list_detail", args=[todo_list.pk]),
        )
        self.assertEqual(todo_list.items.get().due_date, today)

    def test_edit_rejects_new_past_date_and_preserves_existing_overdue_date(self):
        todo_list = TodoList.objects.create(owner=self.owner, name="Release tasks")
        yesterday = timezone.localdate() - timedelta(days=1)
        item = Item.objects.create(todo_list=todo_list, text="Old task", due_date=yesterday)
        url = reverse("item_edit", args=[todo_list.pk, item.pk])
        response = self.client.post(url, {"text": "Edited", "due_date": yesterday - timedelta(days=1)})
        self.assertContains(response, "Choose today or a future date.")
        self.assertRedirects(
            self.client.post(url, {"text": "Edited", "due_date": yesterday}),
            reverse("list_detail", args=[todo_list.pk]),
        )
        item.refresh_from_db()
        self.assertEqual(item.text, "Edited")
        self.assertEqual(item.due_date, yesterday)
