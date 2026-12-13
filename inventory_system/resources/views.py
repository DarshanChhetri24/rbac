from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.db.models import Sum
from .models import Resource, Allocation
from .models import ResourceRequest, StoreRequest
from django.contrib.auth.models import User
from accounts.models import Profile
from django.views.decorators.cache import never_cache

# RESOURCE LIST (ALL USERS)
@login_required
@never_cache
def resource_list(request):

    resources = Resource.objects.all()

    available_resources = []
    allocated_resources = []

    for r in resources:
        allocated_qty = Allocation.objects.filter(resource=r).aggregate(total=Sum('quantity'))['total'] or 0

        available_qty = r.quantity

        if available_qty > 0:
            available_resources.append({
                'name': r.name,
                'quantity': available_qty
            })

        if allocated_qty > 0:
            allocated_resources.append({
                'name': r.name,
                'quantity': allocated_qty
            })

    role = "Manager" if request.user.groups.filter(name='Manager').exists() else "Staff"

    return render(request, 'resources/resource_list.html', {
        'available_resources': available_resources,
        'allocated_resources': allocated_resources,
        'role': role
    })
# ADMIN (OPTIONAL: direct stock add if you still want it)
@login_required
@never_cache
def store_resource(request):
    if not request.user.groups.filter(name='Admin').exists():
        return HttpResponseForbidden("Not allowed")

    if request.method == 'POST':
        resource_id = request.POST.get('resource_id')
        qty = int(request.POST.get('quantity'))

        resource = get_object_or_404(Resource, id=resource_id)
        resource.quantity += qty
        resource.save()

        messages.success(request, "Stock updated successfully")
        return redirect('resource_list')

    resources = Resource.objects.all()
    return render(request, 'resources/store_resource.html', {'resources': resources})


# STAFF: REQUEST RESOURCE
@login_required
@never_cache
def request_resource(request):
    if not request.user.groups.filter(name='Staff').exists():
        return HttpResponseForbidden()

    if request.method == 'POST':
        resource_id = request.POST.get('resource_id')
        qty = int(request.POST.get('quantity'))

        resource = Resource.objects.get(id=resource_id)

        ResourceRequest.objects.create(
            resource=resource,
            requested_by=request.user,
            quantity=qty,
            status='Pending'
        )

        return redirect('request_success')

    resources = Resource.objects.all()

    return render(request, 'resources/request_resource.html', {
        'resources': resources
    })


# MANAGER: VIEW STAFF REQUESTS
@login_required
@never_cache
def review_requests(request):
    if not request.user.groups.filter(name='Manager').exists():
        return HttpResponseForbidden("Only managers")

    requests = ResourceRequest.objects.all().order_by('-id')

    return render(request, 'resources/review_requests.html', {
        'requests': requests
    })


# MANAGER: APPROVE / REJECT
@login_required
@never_cache
def handle_request(request):
    if not request.user.groups.filter(name='Manager').exists():
        return redirect('dashboard')

    if request.method == "POST":
        req_id = request.POST.get("req_id")
        action = request.POST.get("action")

        req = get_object_or_404(ResourceRequest, id=req_id)

        if action == "approve":
            if req.resource.quantity >= req.quantity:

                # Reduce stock
                req.resource.quantity -= req.quantity
                req.resource.save()

                # Create allocation
                Allocation.objects.create(
                    resource=req.resource,
                    user=req.requested_by,
                    quantity=req.quantity
                )

                req.status = "Approved"

            else:
                messages.error(request, "Not enough stock")

        elif action == "reject":
            req.status = "Rejected"

        req.save()

    return redirect('review_requests')


# MANAGER: REQUEST STOCK FROM ADMIN
@login_required
@never_cache
def request_store(request):
    if not request.user.groups.filter(name='Manager').exists():
        return HttpResponseForbidden("Only managers")

    if request.method == 'POST':
        resource_id = request.POST.get('resource_id')
        qty = int(request.POST.get('quantity'))

        resource = get_object_or_404(Resource, id=resource_id)

        StoreRequest.objects.create(
            resource=resource,
            requested_by=request.user,
            quantity=qty,
            status='Pending'
        )

        return redirect('request_success')

    resources = Resource.objects.all()

    return render(request, 'resources/request_store.html', {
        'resources': resources
    })

# SUCCESS PAGE
@login_required
@never_cache
def request_success(request):
    return render(request, 'resources/success.html')
@login_required
@never_cache
def my_requests(request):
    requests = ResourceRequest.objects.filter(requested_by=request.user).order_by('-requested_at')

    return render(request, 'resources/my_requests.html', {
        'requests': requests
    })
@login_required
@never_cache
def my_store_requests(request):
    requests = StoreRequest.objects.filter(requested_by=request.user).order_by('-requested_at')

    return render(request, 'resources/my_store_requests.html', {
        'requests': requests
    })
@login_required
@never_cache
def my_allocations(request):
    allocations = Allocation.objects.filter(user=request.user)

    return render(request, 'resources/my_allocations.html', {
        'allocations': allocations
    })
@login_required
@never_cache
def allocations_history(request):
    if not request.user.groups.filter(name='Manager').exists():
        return HttpResponseForbidden("Only managers")

    search_query = request.GET.get('search', '')

    allocation_details = Allocation.objects.select_related('user', 'resource')

    if search_query:
        allocation_details = allocation_details.filter(
            user__username__icontains=search_query) | allocation_details.filter(
            resource__name__icontains=search_query
        )

    return render(request, 'resources/allocations_history.html', {
        'allocation_details': allocation_details,
        'search_query': search_query,
        'role': "Manager"
    })
