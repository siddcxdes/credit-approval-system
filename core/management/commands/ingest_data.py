from django.core.management.base import BaseCommand
from core.models import Customer, Loan
import openpyxl
from datetime import datetime


class Command(BaseCommand):

    def handle(self, *args, **kwargs):
        self.ingest_customers()
        self.ingest_loans()

    def ingest_customers(self):
        wb = openpyxl.load_workbook('data/customer_data.xlsx')
        ws = wb.active

        for row in ws.iter_rows(min_row=2, values_only=True):
            if not any(row):
                continue

            customer_id, first_name, last_name, age, phone_number, monthly_salary, approved_limit = row

            if not customer_id or not first_name:
                continue

            Customer.objects.get_or_create(
                customer_id=customer_id,
                defaults={
                    'first_name': first_name,
                    'last_name': last_name if last_name else '',
                    'age': age if age else 0,
                    'phone_number': phone_number if phone_number else 0,
                    'monthly_salary': monthly_salary if monthly_salary else 0,
                    'approved_limit': approved_limit if approved_limit else 0,
                    'current_debt': 0
                }
            )

    def ingest_loans(self):
        wb = openpyxl.load_workbook('data/loan_data.xlsx')
        ws = wb.active

        for row in ws.iter_rows(min_row=2, values_only=True):
            customer_id, loan_id, loan_amount, tenure, interest_rate, monthly_repayment, emis_paid_on_time, start_date, end_date = row

            try:
                customer = Customer.objects.get(customer_id=customer_id)
            except Customer.DoesNotExist:
                continue

            if isinstance(start_date, str):
                start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            elif hasattr(start_date, 'date'):
                start_date = start_date.date()

            if isinstance(end_date, str):
                end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
            elif hasattr(end_date, 'date'):
                end_date = end_date.date()

            Loan.objects.get_or_create(
                loan_id=loan_id,
                defaults={
                    'customer': customer,
                    'loan_amount': loan_amount if loan_amount else 0,
                    'tenure': tenure if tenure else 0,
                    'interest_rate': interest_rate if interest_rate else 0,
                    'monthly_repayment': monthly_repayment if monthly_repayment else 0,
                    'emis_paid_on_time': emis_paid_on_time if emis_paid_on_time else 0,
                    'start_date': start_date,
                    'end_date': end_date
                }
            )