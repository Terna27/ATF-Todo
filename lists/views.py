from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_http_methods
from .forms import TodoListForm, ItemForm, ShareListForm
from .models import TodoList, Item
import json

def get_list(request, list_id):
    return get_object_or_404(TodoList, pk=list_id, owner=request.user)

def get_item(request, list_id, item_id):
    return get_object_or_404(Item, pk=item_id, todo_list_id=list_id, todo_list__owner=request.user)

@login_required
@never_cache
def list_list(request):
    lists = TodoList.objects.filter(owner=request.user).order_by("-created_at")
    shared_lists = request.user.shared_todo_lists.select_related("owner").order_by("-created_at")
    return render(request, "lists/list_list.html", {"lists": lists, "shared_lists": shared_lists})

def render_list_detail(request, todo_list, form):
    items = todo_list.items.order_by("order", "created_at", "pk")
    counts = items.aggregate(total=Count("pk"), completed=Count("pk", filter=Q(is_done=True)))
    filter_value = request.GET.get("filter", "all")
    if filter_value == "open":
        items = items.filter(is_done=False)
    elif filter_value == "done":
        items = items.filter(is_done=True)
    else:
        filter_value = "all"

    return render(request, "lists/list_detail.html", {
        "todo_list": todo_list,
        "items": items,
        "form": form,
        "filter_value": filter_value,
        "is_owner": todo_list.owner_id == request.user.pk,
        "total_count": counts["total"],
        "completed_count": counts["completed"],
        "open_count": counts["total"] - counts["completed"],
    })


@login_required
@never_cache
def list_detail(request, list_id):
    accessible_lists = TodoList.objects.filter(
        Q(owner=request.user) | Q(shared_with=request.user),
    ).distinct()
    todo_list = get_object_or_404(accessible_lists, pk=list_id)
    return render_list_detail(request, todo_list, ItemForm())


@login_required
@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
def list_share(request, list_id):
    todo_list = get_list(request, list_id)
    form = ShareListForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        recipient = form.cleaned_data["email"]
        if recipient == request.user:
            form.add_error("email", "You already own this list.")
        else:
            todo_list.shared_with.add(recipient)
            return redirect("list_share", list_id=list_id)
    return render(request, "lists/list_share.html", {
        "todo_list": todo_list,
        "form": form,
        "recipients": todo_list.shared_with.order_by("email"),
    })


@login_required
@require_POST
def list_unshare(request, list_id, user_id):
    todo_list = get_list(request, list_id)
    todo_list.shared_with.remove(user_id)
    return redirect("list_share", list_id=list_id)

@login_required
def list_create(request):
    form = TodoListForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        todo_list = form.save(commit=False)
        todo_list.owner = request.user
        todo_list.save()
        return redirect("list_detail", list_id=todo_list.pk)
    return render(request, "lists/list_form.html", {"form": form, "title": "New list"})

@login_required
def list_rename(request, list_id):
    todo_list = get_list(request, list_id)
    form = TodoListForm(request.POST or None, instance=todo_list)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("list_detail", list_id=todo_list.pk)
    return render(request, "lists/list_form.html", {"form": form, "title": "Rename list"})

@login_required
def list_delete(request, list_id):
    todo_list = get_list(request, list_id)
    if request.method == "POST":
        todo_list.delete()
        return redirect("lists")
    return render(request, "lists/list_confirm_delete.html", {"todo_list": todo_list})

@login_required
@require_POST
def item_add(request, list_id):
    todo_list = get_list(request, list_id)
    form = ItemForm(request.POST)
    if form.is_valid():
        item = form.save(commit=False)
        item.todo_list = todo_list
        last_order = todo_list.items.order_by("-order").values_list("order", flat=True).first()
        item.order = (last_order + 1) if last_order is not None else 0
        item.save()
        return redirect("list_detail", list_id=list_id)
    return render_list_detail(request, todo_list, form)

@login_required
def item_edit(request, list_id, item_id):
    item = get_item(request, list_id, item_id)
    form = ItemForm(request.POST or None, instance=item)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("list_detail", list_id=list_id)
    return render(request, "lists/item_form.html", {"form": form, "todo_list": item.todo_list})

@login_required
@require_POST
def item_toggle(request, list_id, item_id):
    item = get_item(request, list_id, item_id)
    item.is_done = not item.is_done
    item.save()
    return redirect("list_detail", list_id=list_id)

@login_required
@require_POST
def item_delete(request, list_id, item_id):
    item = get_item(request, list_id, item_id)
    item.delete()
    return redirect("list_detail", list_id=list_id)

@login_required
@require_POST
def item_reorder(request, list_id):
    todo_list = get_list(request, list_id)
    try:
        data = json.loads(request.body.decode("utf-8"))
        ordered_ids = data.get("order", [])
    except Exception:
        ordered_ids = []
    for position, item_id in enumerate(ordered_ids):
        todo_list.items.filter(pk=item_id).update(order=position)
    from django.http import JsonResponse
    return JsonResponse({"ok": True})


@login_required
@require_POST
def item_clear_completed(request, list_id):
    todo_list = get_list(request, list_id)
    todo_list.items.filter(is_done=True).delete()
    return redirect("list_detail", list_id=list_id)
