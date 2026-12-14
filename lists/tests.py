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

    def test_only_unfinished_past_due_tasks_are_highlighted(self):
        todo_list = TodoList.objects.create(owner=self.owner, name="Deadlines")
        today = timezone.localdate()
        Item.objects.create(todo_list=todo_list, text="Late", due_date=today - timedelta(days=1))
        Item.objects.create(todo_list=todo_list, text="Due today", due_date=today)
        Item.objects.create(todo_list=todo_list, text="Finished", due_date=today - timedelta(days=1), is_done=True)
        response = self.client.get(reverse("list_detail", args=[todo_list.pk]))
        self.assertContains(response, 'class="item-card item-overdue"', count=1)
        self.assertContains(response, "Overdue", count=1)


class ListSharingTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.owner = user_model.objects.create_user("owner@example.com")
        self.recipient = user_model.objects.create_user("recipient@example.com")
        self.todo_list = TodoList.objects.create(owner=self.owner, name="Shared project")
        self.item = Item.objects.create(todo_list=self.todo_list, text="Private task")
        self.detail = reverse("list_detail", args=[self.todo_list.pk])
        self.share = reverse("list_share", args=[self.todo_list.pk])

    def test_owner_shares_and_revokes_access(self):
        self.client.force_login(self.recipient)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.client.force_login(self.owner)
        for _ in range(2):
            self.assertRedirects(self.client.post(self.share, {"email": self.recipient.email.upper()}), self.share)
        self.assertEqual(self.todo_list.shared_with.count(), 1)
        self.assertContains(self.client.get(self.share), self.recipient.email)

        self.client.force_login(self.recipient)
        self.assertContains(self.client.get(reverse("lists")), "Shared with you")
        self.assertContains(self.client.get(self.detail), self.item.text)

        self.client.force_login(self.owner)
        revoke = reverse("list_unshare", args=[self.todo_list.pk, self.recipient.pk])
        self.assertEqual(self.client.get(revoke).status_code, 405)
        self.assertRedirects(self.client.post(revoke), self.share)
        self.client.force_login(self.recipient)
        self.assertEqual(self.client.get(self.detail).status_code, 404)
        self.assertNotContains(self.client.get(reverse("lists")), self.todo_list.name)

    def test_shared_recipient_has_read_only_access(self):
        self.todo_list.shared_with.add(self.recipient)
        self.client.force_login(self.recipient)
        page = self.client.get(self.detail)
        self.assertContains(page, "Shared with you for viewing.")
        self.assertNotContains(page, "Add a new task")
        self.assertNotContains(page, "Share list")

        list_args = [self.todo_list.pk]
        item_args = [self.todo_list.pk, self.item.pk]
        for name, args in (
            ("list_share", list_args),
            ("list_unshare", [self.todo_list.pk, self.recipient.pk]),
            ("list_rename", list_args),
            ("list_delete", list_args),
            ("item_add", list_args),
            ("item_edit", item_args),
            ("item_toggle", item_args),
            ("item_delete", item_args),
            ("item_reorder", list_args),
            ("item_clear_completed", list_args),
        ):
            with self.subTest(name=name):
                self.assertEqual(self.client.post(reverse(name, args=args)).status_code, 404)

        self.client.logout()
        self.assertEqual(self.client.get(self.detail).status_code, 302)

    def test_sharing_requires_another_existing_account(self):
        self.client.force_login(self.owner)
        self.assertContains(self.client.post(self.share, {"email": self.owner.email}), "You already own this list.")
        self.assertContains(self.client.post(self.share, {"email": "missing@example.com"}), "existing Cadre Todo account")
        self.assertFalse(self.todo_list.shared_with.exists())
