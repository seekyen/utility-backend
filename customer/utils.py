from datetime import datetime


def generate_customer_info_no(model, prefix='SJW'):
    now = datetime.now()
    year = now.strftime('%Y')
    month = now.strftime('%m')
    pattern = f'{prefix}{year}{month}'
    last = model.objects.filter(customer_info_no__startswith=pattern).order_by('customer_info_no').last()
    if not last:
        seq = 1
    else:
        try:
            seq = int(last.customer_info_no[len(pattern):]) + 1
        except ValueError:
            seq = model.objects.filter(customer_info_no__startswith=pattern).count() + 1
    return f'{pattern}{str(seq).zfill(4)}'
