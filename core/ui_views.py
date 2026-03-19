from django.shortcuts import render
from .models import Customer, Loan

def dashboard(request):
    customers_count = Customer.objects.count()
    loans_count = Loan.objects.count()
    return render(request, 'core/index.html', {
        'customers_count': customers_count,
        'loans_count': loans_count
    })
