"""Views for authentication, team management, and employee directory."""

from __future__ import annotations

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .models import Employee, Team


def _get_or_create_employee(user: User) -> Employee:
    """Return the Employee profile for ``user``, creating one if absent (e.g., admin)."""
    employee, _ = Employee.objects.get_or_create(
        user=user,
        defaults={
            "name": user.get_full_name() or user.username,
            "username": user.username,
            "password": "",
        },
    )
    return employee


def home(request: HttpRequest) -> HttpResponse:
    """Render the landing page."""
    return render(request, "home.html")


def signup(request: HttpRequest) -> HttpResponse:
    """Register a new User and linked Employee profile with validation."""
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if not name or not username or not password:
            return render(
                request,
                "signup.html",
                {"error": "Name, username, and password are required."},
                status=400,
            )

        if User.objects.filter(username=username).exists() or Employee.objects.filter(
            username=username
        ).exists():
            return render(
                request,
                "signup.html",
                {"error": "That username is already taken."},
                status=400,
            )

        user = User.objects.create_user(username=username, password=password)
        Employee.objects.create(user=user, name=name, username=username, password="")
        return redirect("login")

    return render(request, "signup.html")


def login_view(request: HttpRequest) -> HttpResponse:
    """Authenticate and sign in an existing user."""
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect("team_list")
        return render(request, "login.html", {"error": "Invalid credentials"}, status=401)
    return render(request, "login.html")


@login_required
def logout_view(request: HttpRequest) -> HttpResponse:
    """Log out the current user and redirect to login."""
    logout(request)
    return redirect("login")


@login_required
def team_list(request: HttpRequest) -> HttpResponse:
    """Display teams that the current employee belongs to."""
    employee = _get_or_create_employee(request.user)  # type: ignore[arg-type]
    teams = employee.teams.all()
    return render(request, "team_list.html", {"teams": teams})


@login_required
def create_team(request: HttpRequest) -> HttpResponse:
    """Create a new team and assign the creator as its first member."""
    if request.method == "POST":
        team_name = request.POST.get("team_name", "").strip()
        if not team_name:
            return render(
                request,
                "create_team.html",
                {"error": "Team name cannot be empty."},
                status=400,
            )

        team = Team.objects.create(name=team_name)
        employee = _get_or_create_employee(request.user)  # type: ignore[arg-type]
        employee.teams.add(team)
        return redirect("team_list")

    return render(request, "create_team.html")


@login_required
def team_detail(request: HttpRequest, team_id: int) -> HttpResponse:
    """Display details and members for a team the user belongs to."""
    team = get_object_or_404(Team, teamId=team_id)
    employee = _get_or_create_employee(request.user)  # type: ignore[arg-type]

    if team not in employee.teams.all():
        return render(
            request,
            "team_detail.html",
            {"error": "You do not have permission to view this team."},
            status=403,
        )

    members = team.members.all()
    return render(request, "team_detail.html", {"team": team, "members": members})


@login_required
def employee_list(request: HttpRequest) -> HttpResponse:
    """List all employees in the organization."""
    employees = Employee.objects.all()
    return render(request, "employee_list.html", {"employees": employees})


@login_required
def add_members(request: HttpRequest, team_id: int) -> HttpResponse:
    """Allow team members to search and add other employees to the team."""
    team = get_object_or_404(Team, teamId=team_id)
    actor = _get_or_create_employee(request.user)  # type: ignore[arg-type]
    if team not in actor.teams.all():
        return render(
            request,
            "team_detail.html",
            {"error": "You do not have permission to modify this team."},
            status=403,
        )

    employees = Employee.objects.exclude(teams=team)

    if request.method == "POST":
        selected_ids = request.POST.getlist("selected_employees")
        selected_employees = Employee.objects.filter(employeeId__in=selected_ids)
        for member in selected_employees:
            member.teams.add(team)
        return redirect("team_detail", team_id=team.teamId)

    query = request.GET.get("q", "").strip()
    if query:
        employees = employees.filter(Q(name__icontains=query) | Q(username__icontains=query))

    return render(request, "add_member.html", {"team": team, "employees": employees})


@login_required
def remove_members(request: HttpRequest, team_id: int) -> HttpResponse:
    """Allow team members to remove employees from the team."""
    team = get_object_or_404(Team, teamId=team_id)
    actor = _get_or_create_employee(request.user)  # type: ignore[arg-type]
    if team not in actor.teams.all():
        return render(
            request,
            "team_detail.html",
            {"error": "You do not have permission to modify this team."},
            status=403,
        )

    if request.method == "POST":
        selected_ids = request.POST.getlist("selected_members")
        selected_members = Employee.objects.filter(employeeId__in=selected_ids)
        for member in selected_members:
            member.teams.remove(team)
        return redirect("team_detail", team_id=team.teamId)

    members = team.members.all()
    return render(request, "remove_member.html", {"team": team, "members": members})


@login_required
def all_teams(request: HttpRequest) -> HttpResponse:
    """List all teams across the organization."""
    teams = Team.objects.all()
    return render(request, "all_teams.html", {"teams": teams})
