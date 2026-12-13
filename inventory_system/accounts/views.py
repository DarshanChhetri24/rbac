from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Sum
from django.views.decorators.cache import never_cache
from django.contrib.auth import logout
from django.contrib import messages
from .models import Profile
from .forms import SignupForm
from resources.models import Resource, Allocation, ResourceRequest


# ======================
# DASHBOARD
# ======================
@login_required
@never_cache
def dashboard(request):

    profile = Profile.objects.get(user=request.user)

    #  BLOCK IF NOT APPROVED
    if not profile.is_approved:
        return render(request, 'accounts/pending.html', {
            'messages': 'Your account is pending admin approval'
        })

    user = request.user

    #  ROLE DETECTION
    if user.groups.filter(name='Manager').exists():
        role = "Manager"
    else:
        role = "Staff"

    #  RESOURCE STATS
    total_quantity = Resource.objects.aggregate(total=Sum('quantity'))['total'] or 0
    total_types = Resource.objects.count()

    my_allocations = Allocation.objects.filter(user=user).aggregate(total=Sum('quantity'))['total'] or 0

    context = {
        'role': role,
        'full_name': user.get_full_name(),
        'employee_id': profile.employee_id,   # FIXED
        'total_quantity': total_quantity,
        'total_types': total_types,
        'my_allocations': my_allocations,
    }

    # ======================
    # MANAGER FEATURES
    # ======================
    if role == "Manager":

        pending_requests = ResourceRequest.objects.filter(status='Pending').count()

        #  USER ALLOCATION TRACKING
        user_allocations = []
        users = User.objects.all()

        for u in users:
            total = Allocation.objects.filter(user=u).aggregate(total=Sum('quantity'))['total'] or 0
            if total > 0:
                user_allocations.append({
                    'username': u.username,
                    'total': total
                })

        #  SEARCH
        search_query = request.GET.get('search', '')
        allocation_details = Allocation.objects.select_related('user', 'resource')

        if search_query:
            allocation_details = allocation_details.filter(
                user__username__icontains=search_query
            ) | allocation_details.filter(
                resource__name__icontains=search_query
            )

        context.update({
            'pending_requests': pending_requests,
            'user_allocations': user_allocations,
            'allocation_details': allocation_details,
            'search_query': search_query
        })

    return render(request, 'accounts/dashboard.html', context)


# ======================
# SIGNUP
# ======================
def signup(request):
    if request.method == 'POST':
        form = SignupForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.is_active = False
            user.save()

            role = request.POST.get('role')

            profile, created = Profile.objects.get_or_create(user=user)

            profile.is_approved = False
            profile.requested_role = role

            prefix_map = {
                'Manager': 'MGR',
                'Staff': 'STF'
            }

            prefix = prefix_map.get(role, 'STF')
            profile.employee_id = f"{prefix}-{user.id}"

            profile.save()

        return render(request, 'accounts/pending.html',{
            'message': 'Your account has been created and is pending admin approval.'
        })

    else:
        form = SignupForm()

    return render(request, 'accounts/signup.html', {'form': form})

# ======================
# LOGOUT
# ======================
def user_logout(request):
    logout(request)   # cache conrol

    response = redirect('login')
    response['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'

    return response