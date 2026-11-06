from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Create Manager and Sales groups with assigned permissions."

    def handle(self, *args, **options):
        # 1. Manager Group
        manager_group, _ = Group.objects.get_or_create(name="Manager")
        manager_apps = ["inventory", "cms", "leads", "blog", "seo", "core"]
        manager_content_types = ContentType.objects.filter(app_label__in=manager_apps)
        manager_perms = Permission.objects.filter(
            content_type__in=manager_content_types
        )
        manager_group.permissions.set(manager_perms)

        # 2. Sales Group
        sales_group, _ = Group.objects.get_or_create(name="Sales")
        sales_perms_codenames = [
            "view_car",
            "change_car",
            "view_carimage",
            "view_carspec",
            "view_lead",
            "change_lead",
            "view_sellcarphoto",
            "view_brand",
            "view_carmodel",
            "view_bodytype",
        ]
        sales_perms = Permission.objects.filter(codename__in=sales_perms_codenames)
        sales_group.permissions.set(sales_perms)

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully set up groups: 'Manager' ({manager_perms.count()} permissions) "
                f"and 'Sales' ({sales_perms.count()} permissions)."
            )
        )
