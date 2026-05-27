import pathlib
import uuid

from django.db import models
from django_countries.fields import CountryField


def fs_upload_handler(instance, filename):
    """Store company logos under media/firmenstamm/<uuid>.<ext>."""
    fpath = pathlib.Path(filename)
    fpath_system = str(uuid.uuid1())
    return f"firmenstamm/{fpath_system}{fpath.suffix}"


class CompanyMaster(models.Model):
    # Identity
    name = models.CharField(max_length=128, verbose_name='Firmenname')
    company_number = models.CharField(max_length=64, blank=True, default='', verbose_name='Firmennummer')

    # Segmentation cluster — single value, no default; set manually per company.
    CLUSTER_CHOICES = [
        ('sg', 'Siena Garden'),
    ]
    cluster = models.CharField(max_length=2, choices=CLUSTER_CHOICES, verbose_name='Cluster')

    logo = models.FileField(upload_to=fs_upload_handler, blank=True, verbose_name='Logo')

    # Address
    street = models.CharField(max_length=128, blank=True, default='', verbose_name='Straße')
    postcode = models.CharField(max_length=32, blank=True, default='', verbose_name='PLZ')
    city = models.CharField(max_length=128, blank=True, default='', verbose_name='Ort')
    country = CountryField(blank=True, verbose_name='Land')

    # Tax & legal
    tax_number = models.CharField(max_length=64, blank=True, default='', verbose_name='Steuernummer')
    vat_id = models.CharField(max_length=64, blank=True, default='', verbose_name='USt-IdNr')
    commercial_register = models.CharField(max_length=128, blank=True, default='', verbose_name='Handelsregister')
    managing_director = models.CharField(max_length=128, blank=True, default='', verbose_name='Geschäftsführer')

    # Contact
    phone = models.CharField(max_length=64, blank=True, default='', verbose_name='Telefon')
    email = models.EmailField(blank=True, default='', verbose_name='E-Mail')
    website = models.URLField(blank=True, default='', verbose_name='Webseite')

    class Meta:
        ordering = ['name']
        verbose_name = 'Firmenstamm'
        verbose_name_plural = 'Firmenstamm'

    def __str__(self):
        return str(self.name)
