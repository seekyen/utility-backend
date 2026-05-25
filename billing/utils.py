from datetime import datetime
from decimal import Decimal


def _compute_stepped_charge(consumption, steps):
    consumption = Decimal(str(consumption))
    if not steps:
        return Decimal('0')

    sorted_steps = sorted(steps, key=lambda s: s.min_cbm)
    total = Decimal('0')

    for i, step in enumerate(sorted_steps):
        step_min = Decimal(str(step.min_cbm))
        step_max = Decimal(str(step.max_cbm))
        rate = Decimal(str(step.rate))

        if consumption < step_min:
            break

        if i == 0:
            # First step is the minimum fixed charge
            total += rate
        else:
            # Per m³ for every cbm above the previous step's max
            baseline = step_min - Decimal('1')
            cbm_in_step = min(consumption, step_max) - baseline
            if cbm_in_step > 0:
                total += cbm_in_step * rate

    return total


def compute_bill_charges(bill):
    from customer.models import Customer
    from config.models import WaterTariff, WaterTariffStep, ChargeTariff, ChargeTariffStep, ChargeType
    from billing.models import WaterBillCharge

    customer = Customer.objects.filter(customer_info_no=bill.customer_info_no).first()
    if not customer:
        return

    consumption = bill.consumption

    water_tariff = WaterTariff.objects.filter(
        main_supply=customer.main_supply,
        project=customer.project,
        classification=customer.classification,
    ).first()
    water_charge = Decimal('0')
    vat_rate = Decimal('0')
    if water_tariff:
        steps = list(WaterTariffStep.objects.filter(tariff_code=water_tariff.code))
        water_charge = _compute_stepped_charge(consumption, steps)
        vat_rate = Decimal(str(water_tariff.vat_rate))

    # compute each charge tariff separately for breakdown
    charge_tariffs = ChargeTariff.objects.filter(
        main_supply=customer.main_supply,
        project=customer.project,
        classification=customer.classification,
    )
    other_charges = Decimal('0')
    oc_penalty_total = Decimal('0')
    WaterBillCharge.objects.filter(bill_no=bill.bill_no).delete()
    for ct in charge_tariffs:
        charge_steps = list(ChargeTariffStep.objects.filter(tariff_code=ct.code))
        charge_amount = _compute_stepped_charge(consumption, charge_steps)
        charge_vat = charge_amount * Decimal(str(ct.vat_rate)) / Decimal('100')
        charge_penalty = charge_amount * Decimal(str(ct.penalty)) / Decimal('100')
        charge_total = charge_amount + charge_vat
        other_charges += charge_total
        oc_penalty_total += charge_penalty

        charge_type_obj = ChargeType.objects.filter(code=ct.charge_type).first()
        WaterBillCharge.objects.create(
            bill_no=bill.bill_no,
            charge_type=ct.charge_type,
            charge_description=charge_type_obj.description if charge_type_obj else ct.charge_type,
            amount=charge_amount,
            vat_amount=charge_vat,
            penalty=charge_penalty,
            total=charge_total,
        )

    vat_amount = water_charge * vat_rate / Decimal('100')
    arrears = Decimal(str(bill.arrears_amount))
    promissory = Decimal(str(bill.promissory_amount))
    discount = Decimal(str(bill.discount_amount))
    advance = Decimal(str(bill.advance_payment))
    paid = Decimal(str(bill.amount_paid))
    penalty_rate = Decimal(str(bill.penalty_rate)) / Decimal('100')

    total_amount_due = water_charge + vat_amount + other_charges + arrears + promissory - discount

    penalty_amount = water_charge * penalty_rate
    oc_penalty = oc_penalty_total
    arr_penalty = arrears * penalty_rate
    total_after_due = total_amount_due + penalty_amount + oc_penalty + arr_penalty

    balance = total_amount_due - advance - paid

    bill.water_charge = water_charge
    bill.other_charges = other_charges
    bill.vat = vat_amount
    bill.total_amount_due = total_amount_due
    bill.penalty_amount = penalty_amount
    bill.oc_penalty = oc_penalty
    bill.arr_penalty = arr_penalty
    bill.total_after_due = total_after_due
    bill.balance = balance
    bill.save()


def generate_billing_period_code(date_start, main_supply='', project='', classification=''):
    from billing.models import BillingPeriod
    prefix = f'BP{date_start.strftime("%Y%m")}'
    last = BillingPeriod.objects.filter(code__startswith=prefix).order_by('code').last()
    if not last:
        seq = 1
    else:
        try:
            seq = int(last.code[len(prefix):]) + 1
        except ValueError:
            seq = BillingPeriod.objects.filter(code__startswith=prefix).count() + 1
    return f'{prefix}{str(seq).zfill(4)}'


def generate_bill_no(model):
    now = datetime.now()
    prefix = f'BILL{now.strftime("%Y%m")}'
    last = model.objects.filter(bill_no__startswith=prefix).order_by('bill_no').last()
    if not last:
        seq = 1
    else:
        try:
            seq = int(last.bill_no[len(prefix):]) + 1
        except ValueError:
            seq = model.objects.filter(bill_no__startswith=prefix).count() + 1
    return f'{prefix}{str(seq).zfill(4)}'


def generate_invoice_no(model):
    now = datetime.now()
    prefix = f'INV-{now.strftime("%Y")}-'
    last = model.objects.filter(invoice_no__startswith=prefix).order_by('invoice_no').last()
    if not last:
        seq = 1
    else:
        try:
            seq = int(last.invoice_no[len(prefix):]) + 1
        except ValueError:
            seq = model.objects.filter(invoice_no__startswith=prefix).count() + 1
    return f'{prefix}{str(seq).zfill(3)}'
