from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("services", "0005_servicerequest_comment"),
        ("main", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="story",
            name="service_request",
            field=models.OneToOneField(
                blank=True,
                help_text="Optional link to the originating service request.",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="story",
                to="services.servicerequest",
            ),
        ),
    ]
