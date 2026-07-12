from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("users", "0003_alter_user_id"),
    ]

    operations = [
        migrations.CreateModel(
            name="Story",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=140)),
                (
                    "summary",
                    models.TextField(help_text="Short teaser shown on the homepage story cards."),
                ),
                (
                    "body",
                    models.TextField(help_text="Full story copy for future detail pages."),
                ),
                (
                    "focus_area",
                    models.CharField(
                        blank=True,
                        help_text="Optional highlight such as the space or outcome (e.g. 'Workspace refresh').",
                        max_length=80,
                    ),
                ),
                ("published_at", models.DateField(default=django.utils.timezone.now)),
                ("is_featured", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "customer",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="stories",
                        to="users.customer",
                    ),
                ),
            ],
            options={
                "ordering": ["-published_at", "-id"],
            },
        ),
    ]
