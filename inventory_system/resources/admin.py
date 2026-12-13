from django.contrib import admin
from .models import Resource, StoreRequest


# APPROVE ACTION
@admin.action(description="Approve selected store requests")
def approve_store_requests(modeladmin, request, queryset):
    for req in queryset:
        if req.status == 'Pending':
            req.resource.quantity += req.quantity
            req.resource.save()

            req.status = 'Approved'
            req.save()


# REJECT ACTION
@admin.action(description="Reject selected store requests")
def reject_store_requests(modeladmin, request, queryset):
    for req in queryset:
        if req.status == 'Pending':
            req.status = 'Rejected'
            req.save()


# STORE REQUEST ADMIN
@admin.register(StoreRequest)
class StoreRequestAdmin(admin.ModelAdmin):
    list_display = ('resource', 'requested_by', 'quantity', 'status', 'requested_at')
    list_filter = ('status',)
    actions = [approve_store_requests, reject_store_requests]


# RESOURCE ADMIN
@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'quantity')   