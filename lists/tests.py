from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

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
