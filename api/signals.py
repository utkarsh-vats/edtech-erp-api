from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Sum
from .models import Payment, FeeInvoice

@receiver(post_save, sender=Payment)
def update_invoice_status(sender, instance, **kwargs):
    invoice = instance.invoice
    total_paid = invoice.payments.aggregate(total=Sum('amount_paid'))['total'] or 0

    if total_paid >= invoice.amount_due:
        invoice.status = 'PAID'
    elif total_paid > 0:
        invoice.status = 'PARTIAL'
    else:
        invoice.status = 'PENDING'

    invoice.save(update_fields=['status'])

@receiver(post_delete, sender=Payment)
def update_invoice_status_on_delete(sender, instance, **kwargs):
    try:
        invoice = instance.invoice
        total_paid = invoice.payments.aggregate(total=Sum('amount_paid'))['total'] or 0

        if total_paid >= invoice.amount_due:
            invoice.status = 'PAID'
        elif total_paid > 0:
            invoice.status = 'PARTIAL'
        else:
            invoice.status = 'PENDING'

        invoice.save(update_fields=['status'])
        
    except FeeInvoice.DoesNotExist:
        pass





