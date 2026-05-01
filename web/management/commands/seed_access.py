from django.core.management.base import BaseCommand
from django.db import transaction

from web.access_seed import ALL_PERMISSION_DEFINITIONS
from web.models import AppPermission, Role


class Command(BaseCommand):
    help = "Seed system permissions and optional roles."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset-role-perms",
            action="store_true",
            help="Reset role permissions if DEFAULT_ROLE_PERMISSIONS exists in web.access_seed.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0
        permission_objects = {}

        self.stdout.write(self.style.WARNING("Seeding permissions..."))

        for idx, item in enumerate(ALL_PERMISSION_DEFINITIONS, start=1):
            permission, created = AppPermission.objects.update_or_create(
                code=item["code"],
                defaults={
                    "name": item.get("name", item["code"]),
                    "module": item.get("module", "general"),
                    "description": item.get("description", ""),
                    "sort_order": item.get("sort_order", idx),
                    "is_active": item.get("is_active", True),
                },
            )

            permission_objects[item["code"]] = permission

            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Permissions completed. Created: {created_count}, Updated: {updated_count}"
            )
        )

        # Optional: kama web/access_seed.py ina DEFAULT_ROLE_PERMISSIONS na ROLE_DESCRIPTIONS,
        # basi seed roles pia.
        try:
            from web.access_seed import DEFAULT_ROLE_PERMISSIONS, ROLE_DESCRIPTIONS
        except ImportError:
            DEFAULT_ROLE_PERMISSIONS = {}
            ROLE_DESCRIPTIONS = {}

        if DEFAULT_ROLE_PERMISSIONS:
            self.stdout.write(self.style.WARNING("Seeding roles/designations..."))

            reset_role_perms = options["reset_role_perms"]
            created_roles = 0
            updated_roles = 0

            for role_name, permission_codes in DEFAULT_ROLE_PERMISSIONS.items():
                role, created = Role.objects.update_or_create(
                    name=role_name,
                    defaults={
                        "description": ROLE_DESCRIPTIONS.get(role_name, ""),
                        "is_active": True,
                    },
                )

                if created:
                    created_roles += 1
                else:
                    updated_roles += 1

                valid_permissions = [
                    permission_objects[code]
                    for code in permission_codes
                    if code in permission_objects
                ]

                if created or reset_role_perms:
                    role.permissions.set(valid_permissions)

            self.stdout.write(
                self.style.SUCCESS(
                    f"Roles completed. Created: {created_roles}, Updated: {updated_roles}"
                )
            )

        self.stdout.write(self.style.SUCCESS("seed_access completed successfully."))