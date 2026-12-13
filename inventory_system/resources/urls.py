from django.urls import path
from .views import (
    resource_list,
    store_resource,
    request_resource,
    review_requests,
    handle_request,
    request_store,
    request_success,
    my_requests,
    my_store_requests,
    my_allocations,
    allocations_history,
)

urlpatterns = [
    # Resource
    path('resources/', resource_list, name='resource_list'),

    # Admin stock add 
    path('store/', store_resource, name='store_resource'),

    # Staff request
    path('request-resource/', request_resource, name='request_resource'),

    # Manager handles staff requests
    path('review-requests/', review_requests, name='review_requests'),
    path('handle-request/', handle_request, name='handle_request'),

    # Manager → Admin request
    path('request-store/', request_store, name='request_store'),

    # Success page
    path('request-success/', request_success, name='request_success'),
    
    # My requests page
    path('my-requests/', my_requests, name='my_requests'),

    # My store requests page
    path('my-store-requests/', my_store_requests, name='my_store_requests'),

    # My allocations page
    path('my-allocations/', my_allocations, name='my_allocations'),

    # Manager: Requests history
    path('allocations-history/', allocations_history, name='allocations_history'),
]