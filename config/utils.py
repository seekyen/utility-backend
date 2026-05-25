def generate_code(model, prefix):
    last = model.objects.filter(code__startswith=prefix).order_by('code').last()
    if not last:
        return f"{prefix}001"
    try:
        last_num = int(last.code[len(prefix):])
        return f"{prefix}{str(last_num + 1).zfill(3)}"
    except ValueError:
        count = model.objects.filter(code__startswith=prefix).count()
        return f"{prefix}{str(count + 1).zfill(3)}"
