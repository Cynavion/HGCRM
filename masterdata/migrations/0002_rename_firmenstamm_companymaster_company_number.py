from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('masterdata', '0001_initial'),
    ]

    operations = [
        migrations.RenameModel(
            old_name='Firmenstamm',
            new_name='CompanyMaster',
        ),
        migrations.AddField(
            model_name='companymaster',
            name='company_number',
            field=models.CharField(blank=True, default='', max_length=64, verbose_name='Firmennummer'),
        ),
    ]
