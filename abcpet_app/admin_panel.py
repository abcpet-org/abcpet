"""
Panel de administración moderno de ABCPet.

Vive en /administrador/ y reutiliza el registro del admin de Django
(admin.site._registry) para gestionar EN TIEMPO REAL todos los modelos
registrados, con una UX moderna y el branding de ABCPet.

Es genérico: descubre los modelos automáticamente, así que cualquier modelo
que se registre en el admin aparece aquí sin tocar este archivo.
"""
from functools import wraps

from django.apps import apps
from django.contrib import admin, messages
from django.contrib.admin.utils import (
    display_for_field,
    display_for_value,
    label_for_field,
    lookup_field,
)
from django.core.exceptions import ObjectDoesNotExist
from django.core.paginator import Paginator
from django.db.models import Q
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.html import format_html

EMPTY = "—"
PER_PAGE = 25

# Campos que nunca se exponen en los formularios genéricos (seguridad).
SENSITIVE_FIELDS = {"password", "last_login"}


# ---------------------------------------------------------------------------
# Seguridad
# ---------------------------------------------------------------------------
def panel_required(view):
    """Solo staff/superadmin autenticado. Si no, al login del panel."""

    @wraps(view)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect(f"/administrador/login/?next={request.path}")
        if not request.user.is_staff:
            return redirect("/administrador/login/")
        return view(request, *args, **kwargs)

    return _wrapped


# ---------------------------------------------------------------------------
# Helpers de introspección sobre el registro del admin
# ---------------------------------------------------------------------------
def _registry():
    return admin.site._registry


def _get_model_or_404(app_label, model_name):
    try:
        model = apps.get_model(app_label, model_name)
    except (LookupError, ValueError):
        raise Http404("Modelo no encontrado")
    if model is None or model not in _registry():
        raise Http404("Modelo no gestionable")
    return model


def _grouped_models():
    """Modelos registrados agrupados por app, con conteo en vivo."""
    groups = {}
    for model, model_admin in _registry().items():
        meta = model._meta
        try:
            count = model.objects.count()
        except Exception:
            count = None
        groups.setdefault(meta.app_label, []).append(
            {
                "app_label": meta.app_label,
                "model_name": meta.model_name,
                "verbose_name_plural": str(meta.verbose_name_plural).title(),
                "count": count,
                "url": reverse(
                    "panel_list", args=[meta.app_label, meta.model_name]
                ),
            }
        )
    result = []
    for app_label in sorted(groups):
        items = sorted(groups[app_label], key=lambda x: x["verbose_name_plural"])
        result.append(
            {
                "app_label": app_label,
                "app_title": app_label.replace("_", " ").title(),
                "models": items,
            }
        )
    return result


def _model_count(app_label, model_name):
    try:
        return apps.get_model(app_label, model_name).objects.count()
    except Exception:
        return 0


def _editable_fields(model, model_admin, request, instance=None):
    """Lista de nombres de campos editables y seguros para el form genérico."""
    exclude = set(getattr(model_admin, "exclude", None) or [])
    try:
        readonly = set(model_admin.get_readonly_fields(request, instance))
    except Exception:
        readonly = set()

    fields = []
    for f in model._meta.fields:
        if not f.editable or f.auto_created:
            continue
        if f.name in SENSITIVE_FIELDS or f.name in exclude or f.name in readonly:
            continue
        fields.append(f.name)
    for f in model._meta.many_to_many:
        if f.editable and f.name not in exclude and f.name not in readonly:
            fields.append(f.name)
    return fields


# ---------------------------------------------------------------------------
# Vistas
# ---------------------------------------------------------------------------
@panel_required
def panel_home(request):
    """Dashboard principal con estadísticas en vivo de producción."""
    # Tarjetas curadas (modelo, etiqueta, icono, color). Si el modelo no existe
    # simplemente se omite.
    card_specs = [
        ("abcpet_app", "customuser", "Usuarios", "fa-users", "#6366f1"),
        ("abcpet_app", "mascota", "Mascotas", "fa-paw", "#f59e0b"),
        ("host_registration", "informacionbasicahost", "Hosts (SuperAmigos)", "fa-house-user", "#10b981"),
        ("host_registration", "solicitudreserva", "Reservas", "fa-calendar-check", "#0ea5e9"),
        ("abcpet_app", "userwallet", "Monederos", "fa-wallet", "#8b5cf6"),
        ("abcpet_app", "userpayment", "Pagos", "fa-credit-card", "#ec4899"),
        ("abcpet_app", "ticket", "Tickets de Soporte", "fa-headset", "#ef4444"),
        ("abcpet_app", "promocode", "Códigos Promo", "fa-tags", "#14b8a6"),
    ]
    cards = []
    for app_label, model_name, label, icon, color in card_specs:
        try:
            model = apps.get_model(app_label, model_name)
        except (LookupError, ValueError):
            continue
        if model not in _registry():
            continue
        cards.append(
            {
                "label": label,
                "icon": icon,
                "color": color,
                "count": _model_count(app_label, model_name),
                "url": reverse("panel_list", args=[app_label, model_name]),
            }
        )

    # Usuarios recientes
    recent_users = []
    try:
        User = apps.get_model("abcpet_app", "customuser")
        recent_users = list(
            User.objects.order_by("-date_joined")[:8].values(
                "id", "username", "email", "first_name", "last_name",
                "is_staff", "is_active", "date_joined",
            )
        )
    except Exception:
        pass

    # Reservas recientes
    recent_reservas = []
    try:
        Reserva = apps.get_model("host_registration", "solicitudreserva")
        recent_reservas = list(Reserva.objects.order_by("-id")[:8])
    except Exception:
        pass

    context = {
        "cards": cards,
        "recent_users": recent_users,
        "recent_reservas": recent_reservas,
        "total_models": len(_registry()),
        "active_section": "home",
    }
    return render(request, "administrador/panel/home.html", context)


@panel_required
def panel_index(request):
    """Índice de todos los modelos gestionables, agrupados por app."""
    context = {
        "groups": _grouped_models(),
        "total_models": len(_registry()),
        "active_section": "models",
    }
    return render(request, "administrador/panel/index.html", context)


@panel_required
def panel_list(request, app_label, model_name):
    """Listado paginado y con búsqueda de cualquier modelo registrado."""
    model = _get_model_or_404(app_label, model_name)
    model_admin = _registry()[model]
    meta = model._meta

    # Columnas (reutiliza el list_display del ModelAdmin)
    try:
        list_display = list(model_admin.get_list_display(request))
    except Exception:
        list_display = list(getattr(model_admin, "list_display", ()) or [])
    if not list_display or list_display == ["__str__"]:
        list_display = ["__str__"]

    headers = []
    for name in list_display:
        try:
            label = label_for_field(name, model, model_admin)
        except Exception:
            label = name
        headers.append(str(label).title())

    # Búsqueda
    try:
        search_fields = list(model_admin.get_search_fields(request))
    except Exception:
        search_fields = list(getattr(model_admin, "search_fields", ()) or [])
    query = request.GET.get("q", "").strip()

    try:
        qs = model_admin.get_queryset(request)
    except Exception:
        qs = model._meta.default_manager.all()

    if query and search_fields:
        q = Q()
        for field in search_fields:
            lookup = field
            if not any(field.endswith(s) for s in ("__exact", "__iexact", "__contains", "__icontains", "__startswith")):
                lookup = f"{field}__icontains"
            q |= Q(**{lookup: query})
        qs = qs.filter(q).distinct()

    if not qs.query.order_by and not meta.ordering:
        qs = qs.order_by("-pk")

    paginator = Paginator(qs, PER_PAGE)
    page = paginator.get_page(request.GET.get("page"))

    # Filas
    rows = []
    for obj in page.object_list:
        cells = []
        for name in list_display:
            if name == "__str__":
                value = str(obj)
                cells.append(value)
                continue
            try:
                f, attr, value = lookup_field(name, obj, model_admin)
            except (AttributeError, ObjectDoesNotExist, ValueError):
                cells.append(EMPTY)
                continue
            if f is None:
                boolean = getattr(attr, "boolean", False)
                cells.append(display_for_value(value, EMPTY, boolean))
            else:
                cells.append(display_for_field(value, f, EMPTY))
        rows.append(
            {
                "pk": obj.pk,
                "cells": cells,
                "edit_url": reverse("panel_edit", args=[app_label, model_name, obj.pk]),
                "delete_url": reverse("panel_delete", args=[app_label, model_name, obj.pk]),
            }
        )

    context = {
        "meta_title": str(meta.verbose_name_plural).title(),
        "app_label": app_label,
        "model_name": model_name,
        "headers": headers,
        "rows": rows,
        "page": page,
        "paginator": paginator,
        "query": query,
        "has_search": bool(search_fields),
        "total": paginator.count,
        "create_url": reverse("panel_create", args=[app_label, model_name]),
        "active_section": "models",
    }
    return render(request, "administrador/panel/list.html", context)


def _render_form(request, app_label, model_name, instance):
    model = _get_model_or_404(app_label, model_name)
    model_admin = _registry()[model]
    meta = model._meta

    fields = _editable_fields(model, model_admin, request, instance)
    if not fields:
        messages.error(request, f"'{meta.verbose_name}' no tiene campos editables en este panel.")
        return redirect(reverse("panel_list", args=[app_label, model_name]))

    FormClass = modelform_factory(model, fields=fields)

    if request.method == "POST":
        form = FormClass(request.POST, request.FILES, instance=instance)
        if form.is_valid():
            obj = form.save()
            verb = "actualizado" if instance else "creado"
            messages.success(request, f"{meta.verbose_name.title()} «{obj}» {verb} correctamente.")
            if "_continue" in request.POST:
                return redirect(reverse("panel_edit", args=[app_label, model_name, obj.pk]))
            return redirect(reverse("panel_list", args=[app_label, model_name]))
        messages.error(request, "Revisa los errores del formulario.")
    else:
        form = FormClass(instance=instance)

    context = {
        "form": form,
        "meta_title": str(meta.verbose_name_plural).title(),
        "verbose_name": str(meta.verbose_name).title(),
        "app_label": app_label,
        "model_name": model_name,
        "instance": instance,
        "is_create": instance is None,
        "list_url": reverse("panel_list", args=[app_label, model_name]),
        "active_section": "models",
    }
    return render(request, "administrador/panel/form.html", context)


@panel_required
def panel_create(request, app_label, model_name):
    _get_model_or_404(app_label, model_name)  # valida
    return _render_form(request, app_label, model_name, instance=None)


@panel_required
def panel_edit(request, app_label, model_name, pk):
    model = _get_model_or_404(app_label, model_name)
    try:
        instance = model._meta.default_manager.get(pk=pk)
    except (model.DoesNotExist, ValueError):
        raise Http404("Registro no encontrado")
    return _render_form(request, app_label, model_name, instance=instance)


@panel_required
def panel_delete(request, app_label, model_name, pk):
    model = _get_model_or_404(app_label, model_name)
    meta = model._meta
    try:
        instance = model._meta.default_manager.get(pk=pk)
    except (model.DoesNotExist, ValueError):
        raise Http404("Registro no encontrado")

    if request.method == "POST":
        label = str(instance)
        instance.delete()
        messages.success(request, f"{meta.verbose_name.title()} «{label}» eliminado correctamente.")
        return redirect(reverse("panel_list", args=[app_label, model_name]))

    context = {
        "instance": instance,
        "verbose_name": str(meta.verbose_name).title(),
        "app_label": app_label,
        "model_name": model_name,
        "list_url": reverse("panel_list", args=[app_label, model_name]),
        "active_section": "models",
    }
    return render(request, "administrador/panel/delete.html", context)
