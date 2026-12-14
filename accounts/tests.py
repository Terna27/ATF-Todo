from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from lists.models import TodoList


class AccountPersistenceTests(TestCase):
    email = "persistence@example.com"
    password = "c3dar!Sky12"

    def setUp(self):
        self.assertRedirects(
            self.client.post(
                reverse("signup"),
                {"email": self.email, "password1": self.password, "password2": self.password},
            ),
            reverse("lists"),
        )
        self.user = get_user_model().objects.get(email=self.email)
        self.todo_list = TodoList.objects.create(owner=self.user, name="Keep this list")

    def assert_account_persists(self):
        self.assertRedirects(self.client.get(reverse("lists")), f"{reverse('login')}?next=/lists/")
        fresh_client = Client()
        duplicate = fresh_client.post(
            reverse("signup"),
            {"email": self.email.upper(), "password1": self.password, "password2": self.password},
        )
        self.assertContains(duplicate, "An account with that email already exists.")
        self.assertRedirects(
            fresh_client.post(reverse("login"), {"username": self.email, "password": self.password}),
            reverse("lists"),
        )
        self.assertContains(fresh_client.get(reverse("lists")), self.todo_list.name)
        self.assertEqual(get_user_model().objects.filter(email=self.email).count(), 1)

    def test_expired_session_cleanup_preserves_account_and_list(self):
        key = self.client.session.session_key
        Session.objects.filter(session_key=key).update(
            expire_date=timezone.now() - timedelta(seconds=1),
        )
        call_command("clearsessions")
        self.assertFalse(Session.objects.filter(session_key=key).exists())
        self.assert_account_persists()

    def test_logout_preserves_account_and_list(self):
        self.assertRedirects(self.client.post(reverse("logout")), reverse("login"))
        self.assert_account_persists()


class WelcomeTests(TestCase):
    def test_login_intro_precedes_login_heading(self):
        response = self.client.get(reverse("login"))
        self.assertContains(response, "<h1>Welcome to Cadre Todo</h1>")
        self.assertLess(response.content.index(b"Welcome to Cadre Todo"), response.content.index(b"<h2>Log in"))

    def test_dashboard_greets_new_user_by_name(self):
        signup = self.client.post(reverse("signup"), {
            "first_name": "Amina",
            "email": "welcome@example.com",
            "password1": "c3dar!Sky12",
            "password2": "c3dar!Sky12",
        }, follow=True)
        self.assertContains(signup, "Welcome, Amina")

    def test_dashboard_has_fallback_for_existing_account_without_name(self):
        user = get_user_model().objects.create_user("existing@example.com")
        self.client.force_login(user)
        self.assertContains(self.client.get(reverse("lists")), "Welcome, existing")
