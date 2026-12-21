"""Offline test suite for the Team Management System Django app."""

from __future__ import annotations

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Employee, Team


class TeamManagementTests(TestCase):
    def setUp(self) -> None:
        self.alice_user = User.objects.create_user(username="alice", password="pw-alice-123")
        self.alice = Employee.objects.create(
            user=self.alice_user, name="Alice Smith", username="alice", password=""
        )
        self.bob_user = User.objects.create_user(username="bob", password="pw-bob-123")
        self.bob = Employee.objects.create(
            user=self.bob_user, name="Bob Jones", username="bob", password=""
        )
        self.team = Team.objects.create(name="Platform Engineering")
        self.alice.teams.add(self.team)

    def test_home_page_renders(self) -> None:
        resp = self.client.get(reverse("home"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Team Management System")

    def test_login_required_redirects_to_signin(self) -> None:
        resp = self.client.get(reverse("team_list"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn(reverse("login"), resp["Location"])

    def test_signup_validation_and_success(self) -> None:
        # Missing fields
        resp = self.client.post(reverse("signup"), {"name": "", "username": "", "password": ""})
        self.assertEqual(resp.status_code, 400)

        # Duplicate username
        resp = self.client.post(
            reverse("signup"), {"name": "Alice 2", "username": "alice", "password": "secret"}
        )
        self.assertEqual(resp.status_code, 400)

        # Valid signup
        resp = self.client.post(
            reverse("signup"), {"name": "Carol", "username": "carol", "password": "pw-carol-123"}
        )
        self.assertRedirects(resp, reverse("login"))
        self.assertTrue(Employee.objects.filter(username="carol").exists())

    def test_login_invalid_and_valid(self) -> None:
        resp = self.client.post(reverse("login"), {"username": "alice", "password": "wrong"})
        self.assertEqual(resp.status_code, 401)

        resp = self.client.post(
            reverse("login"), {"username": "alice", "password": "pw-alice-123"}
        )
        self.assertRedirects(resp, reverse("team_list"))

    def test_create_team_and_empty_name_rejected(self) -> None:
        self.client.force_login(self.alice_user)
        resp = self.client.post(reverse("create_team"), {"team_name": "   "})
        self.assertEqual(resp.status_code, 400)

        resp = self.client.post(reverse("create_team"), {"team_name": "Data Science"})
        self.assertRedirects(resp, reverse("team_list"))
        self.assertTrue(Team.objects.filter(name="Data Science").exists())

    def test_team_detail_enforces_membership(self) -> None:
        self.client.force_login(self.bob_user)
        resp = self.client.get(reverse("team_detail", args=[self.team.teamId]))
        self.assertEqual(resp.status_code, 403)

        self.client.force_login(self.alice_user)
        resp = self.client.get(reverse("team_detail", args=[self.team.teamId]))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Platform Engineering")

    def test_add_and_remove_members_flow_and_permissions(self) -> None:
        # Non-member cannot add/remove
        self.client.force_login(self.bob_user)
        resp = self.client.post(
            reverse("add_members", args=[self.team.teamId]),
            {"selected_employees": [self.bob.employeeId]},
        )
        self.assertEqual(resp.status_code, 403)

        # Member can search & add Bob
        self.client.force_login(self.alice_user)
        search_resp = self.client.get(reverse("add_members", args=[self.team.teamId]), {"q": "Bob"})
        self.assertEqual(search_resp.status_code, 200)
        self.assertContains(search_resp, "Bob Jones")

        add_resp = self.client.post(
            reverse("add_members", args=[self.team.teamId]),
            {"selected_employees": [self.bob.employeeId]},
        )
        self.assertRedirects(add_resp, reverse("team_detail", args=[self.team.teamId]))
        self.assertIn(self.bob, self.team.members.all())

        # Member can remove Bob
        rm_resp = self.client.post(
            reverse("remove_members", args=[self.team.teamId]),
            {"selected_members": [self.bob.employeeId]},
        )
        self.assertRedirects(rm_resp, reverse("team_detail", args=[self.team.teamId]))
        self.assertNotIn(self.bob, self.team.members.all())

    def test_employee_list_and_all_teams_views(self) -> None:
        self.client.force_login(self.alice_user)
        self.assertEqual(self.client.get(reverse("employee_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("all_teams")).status_code, 200)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 302)
