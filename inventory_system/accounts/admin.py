from django.contrib import admin
from .models import Profile
from django.contrib.auth.models import Group, User


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):

    list_display = ('user', 'requested_role', 'is_approved')
    list_filter = ('is_approved', 'requested_role')

    actions = ['approve_users', 'reject_users']

    # ✔ APPROVE
    def approve_users(self, request, queryset):
        for profile in queryset:

            group, _ = Group.objects.get_or_create(name=profile.requested_role)
            profile.user.groups.clear()
            profile.user.groups.add(group)

            profile.user.is_active = True
            profile.user.save()

            profile.is_approved = True
            profile.save()

    # ❌ REJECT
    def reject_users(self, request, queryset):
        for profile in queryset:
            profile.user.delete()

class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'get_role')

    # 🔥 THIS FUNCTION RETURNS ROLE
    def get_role(self, obj):
        if obj.groups.exists():
            role = obj.groups.first().name
            if role == "Manager":
                return "Manager"
            elif role == "Staff":
                return "Staff"
        return "Admin"

    get_role.short_description = "Role"  # 👈 THIS CHANGES COLUMN NAME


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)