import time
from django.http import JsonResponse
from .models import School, TenantUser

class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        start_time = time.time()
        response = self.get_response(request)
        duration_ms = (time.time() - start_time) * 1000
        print(
            f"{request.method} \t{request.path} \t- \t{response.status_code} \t- \t{duration_ms:.2f}ms"
        )
        return response
    
class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith('/api/'):
            return self.get_response(request)
        
        tenant_id = request.headers.get('X-Tenant-ID')
        if not tenant_id:
            return JsonResponse({'error': 'Missing X-Tenant-ID header'}, status=400)
        
        try:
            tenant = School.objects.get(id=tenant_id)
        except School.DoesNotExist, ValueError:
            return JsonResponse({'error': 'Invalid tenant ID'}, status=404)
        
        if not tenant.is_active:
            return JsonResponse({'error': 'The School is currently inactive'}, status=403)
        
        if request.user.is_authenticated:
            if not TenantUser.objects.filter(user=request.user, school=tenant).exists():
                return JsonResponse({'error': 'Unauthorized to access this School'}, status=403)
            
        request.tenant = tenant
        return self.get_response(request)
        

        
        
