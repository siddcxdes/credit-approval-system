from .models import Customer, Loan
from datetime import date


def calculate_emi(principal, annual_rate, tenure_months):
    r = annual_rate / (12 * 100)
    n = tenure_months
    emi = principal * r * (1 + r)**n / ((1 + r)**n - 1)
    return round(emi, 2)


def calculate_credit_score(customer):
    loans = Loan.objects.filter(customer=customer)

    if not loans.exists():
        return 50

    total_emis_due = sum(loan.tenure for loan in loans)
    total_emis_paid = sum(loan.emis_paid_on_time for loan in loans)

    if total_emis_due == 0:
        score1 = 0
    else:
        score1 = (total_emis_paid / total_emis_due) * 35

    loan_count = loans.count()
    if loan_count <= 2:
        score2 = 20
    elif loan_count <= 5:
        score2 = 15
    elif loan_count <= 8:
        score2 = 10
    else:
        score2 = 5

    current_year = date.today().year
    loans_this_year = loans.filter(start_date__year=current_year).count()
    if loans_this_year == 0:
        score3 = 20
    elif loans_this_year <= 2:
        score3 = 15
    else:
        score3 = 10

    total_loan_amount = sum(loan.loan_amount for loan in loans)
    if customer.approved_limit == 0:
        score4 = 0
    else:
        ratio = total_loan_amount / customer.approved_limit
        if ratio < 0.3:
            score4 = 25
        elif ratio < 0.5:
            score4 = 20
        elif ratio < 0.7:
            score4 = 15
        elif ratio < 1.0:
            score4 = 10
        else:
            score4 = 5

    if customer.current_debt > customer.approved_limit:
        return 0

    final_score = score1 + score2 + score3 + score4
    return round(final_score)


def check_loan_eligibility(customer_id, loan_amount, interest_rate, tenure):
    try:
        customer = Customer.objects.get(customer_id=customer_id)
    except Customer.DoesNotExist:
        return None

    credit_score = calculate_credit_score(customer)

    active_loans = Loan.objects.filter(customer=customer)
    total_current_emis = sum(loan.monthly_repayment for loan in active_loans)

    if total_current_emis > 0.5 * customer.monthly_salary:
        return {
            "customer_id": customer_id,
            "approval": False,
            "interest_rate": interest_rate,
            "corrected_interest_rate": interest_rate,
            "tenure": tenure,
            "monthly_installment": 0
        }

    approval = False
    corrected_interest_rate = interest_rate

    if credit_score > 50:
        approval = True
        corrected_interest_rate = interest_rate

    elif 30 < credit_score <= 50:
        if interest_rate >= 12:
            approval = True
            corrected_interest_rate = interest_rate
        else:
            approval = True
            corrected_interest_rate = 12

    elif 10 < credit_score <= 30:
        if interest_rate >= 16:
            approval = True
            corrected_interest_rate = interest_rate
        else:
            approval = True
            corrected_interest_rate = 16

    else:
        approval = False
        corrected_interest_rate = interest_rate

    monthly_installment = 0
    if approval:
        monthly_installment = calculate_emi(loan_amount, corrected_interest_rate, tenure)

    return {
        "customer_id": customer_id,
        "approval": approval,
        "interest_rate": interest_rate,
        "corrected_interest_rate": corrected_interest_rate,
        "tenure": tenure,
        "monthly_installment": monthly_installment
    }