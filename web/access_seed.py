from django.core.management.base import BaseCommand
from django.db import transaction

from web.models import AppPermission, Role


ALL_PERMISSION_DEFINITIONS = [
    # =====================================================
    # DASHBOARD
    # =====================================================
    {"code": "dashboard.view", "name": "View dashboard/home", "module": "dashboard"},

    # =====================================================
    # USERS / STAFF / VENDORS
    # =====================================================
    {"code": "users.view", "name": "View users/staff/vendors list", "module": "users"},
    {"code": "users.create", "name": "Create users/staff/vendors", "module": "users"},
    {"code": "users.update", "name": "Update users/staff/vendors", "module": "users"},
    {"code": "users.delete", "name": "Delete users/staff/vendors", "module": "users"},
    {"code": "users.roles.assign", "name": "Assign roles to users", "module": "users"},
    {"code": "users.permissions.assign", "name": "Assign direct permissions to users", "module": "users"},

    # =====================================================
    # SETTINGS - ROLES
    # =====================================================
    {"code": "roles.view", "name": "View roles", "module": "settings"},
    {"code": "roles.create", "name": "Create roles", "module": "settings"},
    {"code": "roles.update", "name": "Update roles", "module": "settings"},
    {"code": "roles.delete", "name": "Delete roles", "module": "settings"},

    # =====================================================
    # SETTINGS - PERMISSIONS
    # =====================================================
    {"code": "permissions.view", "name": "View permissions", "module": "settings"},
    {"code": "permissions.create", "name": "Create permissions", "module": "settings"},
    {"code": "permissions.update", "name": "Update permissions", "module": "settings"},
    {"code": "permissions.delete", "name": "Delete permissions", "module": "settings"},

    # =====================================================
    # PROFILE
    # =====================================================
    {"code": "profile.change_password", "name": "Change own password", "module": "profile"},

    # =====================================================
    # CONTACTS
    # =====================================================
    {"code": "contacts.view", "name": "View contact messages", "module": "contacts"},
    {"code": "contacts.delete", "name": "Delete contact messages", "module": "contacts"},

    # =====================================================
    # DEVELOPER / INFO
    # =====================================================
    {"code": "developer.view", "name": "View developer information page", "module": "developer"},

    # =====================================================
    # FARMERS
    # =====================================================
    {"code": "farmers.view", "name": "View farmers", "module": "farmers"},
    {"code": "farmers.create", "name": "Create farmers", "module": "farmers"},
    {"code": "farmers.update", "name": "Update farmers", "module": "farmers"},
    {"code": "farmers.delete", "name": "Delete farmers", "module": "farmers"},

    # =====================================================
    # ASSETS
    # =====================================================
    {"code": "assets.view", "name": "View asset summaries/history", "module": "assets"},
    {"code": "assets.create", "name": "Create assets", "module": "assets"},
    {"code": "assets.update", "name": "Update assets", "module": "assets"},
    {"code": "assets.delete", "name": "Delete assets", "module": "assets"},
    {"code": "assets.remove", "name": "Remove assets", "module": "assets"},
    {"code": "assets.summary.update", "name": "Update aggregated asset stock", "module": "assets"},
    {"code": "assets.summary.delete", "name": "Delete aggregated asset stock", "module": "assets"},
    {"code": "assets.view_removed", "name": "View removed assets", "module": "assets"},

    # =====================================================
    # PURCHASES
    # =====================================================
    {"code": "purchases.view", "name": "View purchases", "module": "purchases"},
    {"code": "purchases.create", "name": "Create purchases", "module": "purchases"},
    {"code": "purchases.pay", "name": "Mark purchase paid", "module": "purchases"},
    {"code": "purchases.cancel", "name": "Cancel purchase", "module": "purchases"},
    {"code": "purchases.print", "name": "Print purchase", "module": "purchases"},
    {"code": "purchases.reports.view", "name": "View purchase reports", "module": "purchases"},
    {"code": "purchases.reports.export", "name": "Export purchase reports", "module": "purchases"},

    # =====================================================
    # MONEY IN
    # =====================================================
    {"code": "money.in.create", "name": "Record money in", "module": "money"},
    {"code": "money.in.view", "name": "View money in", "module": "money"},
    {"code": "money.in.update", "name": "Update money in", "module": "money"},
    {"code": "money.in.delete", "name": "Delete money in", "module": "money"},

    # =====================================================
    # MONEY OUT
    # =====================================================
    {"code": "money.out.create", "name": "Record money out", "module": "money"},
    {"code": "money.out.view", "name": "View money out", "module": "money"},
    {"code": "money.out.update", "name": "Update money out", "module": "money"},
    {"code": "money.out.delete", "name": "Delete money out", "module": "money"},

    # =====================================================
    # SALARY
    # =====================================================
    {"code": "salary.create", "name": "Record salary payment", "module": "salary"},
    {"code": "salary.view", "name": "View salary payments", "module": "salary"},
    {"code": "salary.update", "name": "Update salary payment", "module": "salary"},
    {"code": "salary.delete", "name": "Delete salary payment", "module": "salary"},

    # =====================================================
    # MONEY REQUESTS
    # =====================================================
    {"code": "money.request.create", "name": "Create money request", "module": "money_requests"},
    {"code": "money.request.view", "name": "View all money requests", "module": "money_requests"},
    {"code": "money.request.my", "name": "View my money requests", "module": "money_requests"},
    {"code": "money.request.update", "name": "Update money request", "module": "money_requests"},
    {"code": "money.request.delete", "name": "Delete money request", "module": "money_requests"},
    {"code": "money.request.manage", "name": "Manage money request status", "module": "money_requests"},

    # =====================================================
    # LEGACY PRODUCTS
    # =====================================================
    {"code": "products_legacy.create", "name": "Create legacy product entry", "module": "legacy_products"},
    {"code": "products_legacy.view", "name": "View legacy product entries", "module": "legacy_products"},
    {"code": "products_legacy.update", "name": "Update legacy product entry", "module": "legacy_products"},
    {"code": "products_legacy.delete", "name": "Delete legacy product entry", "module": "legacy_products"},
    {"code": "products_legacy.review", "name": "Review legacy product entry", "module": "legacy_products"},

    # =====================================================
    # LEGACY MATERIALS
    # =====================================================
    {"code": "materials_legacy.create", "name": "Create legacy material entry", "module": "legacy_materials"},
    {"code": "materials_legacy.view", "name": "View legacy material entries", "module": "legacy_materials"},
    {"code": "materials_legacy.update", "name": "Update legacy material entry", "module": "legacy_materials"},
    {"code": "materials_legacy.delete", "name": "Delete legacy material entry", "module": "legacy_materials"},
    {"code": "materials_legacy.review", "name": "Review legacy material entry", "module": "legacy_materials"},

    # =====================================================
    # STOCK
    # =====================================================
    {"code": "stock.add", "name": "Add finished stock", "module": "stock"},
    {"code": "stock.remove", "name": "Remove finished stock", "module": "stock"},
    {"code": "stock.view", "name": "View current stock", "module": "stock"},
    {"code": "stock.update", "name": "Update stock", "module": "stock"},
    {"code": "stock.delete", "name": "Delete stock", "module": "stock"},
    {"code": "stock.view_additions", "name": "View stock additions", "module": "stock"},
    {"code": "stock.view_removals", "name": "View stock removals", "module": "stock"},

    # =====================================================
    # PRODUCT BUY / FARMER PRODUCT SUBMISSIONS
    # =====================================================
    {"code": "product_buy.view", "name": "View farmer product submissions", "module": "product_buy"},
    {"code": "product_buy.update", "name": "Update farmer product submission", "module": "product_buy"},
    {"code": "product_buy.delete", "name": "Delete farmer product submission", "module": "product_buy"},
    {"code": "product_buy.review", "name": "Review farmer product submission", "module": "product_buy"},

    # =====================================================
    # PRODUCT CATALOG
    # =====================================================
    {"code": "products.view", "name": "View product catalog", "module": "products"},
    {"code": "products.create", "name": "Create product catalog item", "module": "products"},
    {"code": "products.update", "name": "Update product catalog item", "module": "products"},
    {"code": "products.delete", "name": "Delete product catalog item", "module": "products"},

    # =====================================================
    # PRODUCT ADDITIONS
    # =====================================================
    {"code": "products.additions.view", "name": "View product additions", "module": "products"},
    {"code": "products.additions.create", "name": "Create product addition", "module": "products"},
    {"code": "products.additions.approve", "name": "Approve product addition", "module": "products"},
    {"code": "products.additions.delete", "name": "Delete product addition", "module": "products"},

    # =====================================================
    # CUSTOMERS
    # =====================================================
    {"code": "customers.view", "name": "View customers", "module": "customers"},
    {"code": "customers.create", "name": "Create customers", "module": "customers"},
    {"code": "customers.update", "name": "Update customers", "module": "customers"},
    {"code": "customers.delete", "name": "Delete customers", "module": "customers"},

    # =====================================================
    # ORDERS
    # =====================================================
    {"code": "orders.view", "name": "View orders", "module": "orders"},
    {"code": "orders.create", "name": "Create orders", "module": "orders"},
    {"code": "orders.pay", "name": "Mark order paid", "module": "orders"},
    {"code": "orders.cancel_paid", "name": "Cancel paid order", "module": "orders"},
    {"code": "orders.documents.view", "name": "View order documents", "module": "orders"},

    # =====================================================
    # SALES REPORTS
    # =====================================================
    {"code": "sales.reports.view", "name": "View sales reports", "module": "sales"},
    {"code": "sales.reports.export", "name": "Export sales reports", "module": "sales"},

    # =====================================================
    # LABELS / QR CODES
    # =====================================================
    {"code": "labels.create", "name": "Create QR labels", "module": "labels"},
    {"code": "labels.view", "name": "View QR labels", "module": "labels"},
    {"code": "labels.delete", "name": "Delete QR labels", "module": "labels"},

    # =====================================================
    # MATERIAL CATALOG
    # =====================================================
    {"code": "materials.view", "name": "View material catalog", "module": "materials"},
    {"code": "materials.create", "name": "Create material catalog item", "module": "materials"},
    {"code": "materials.update", "name": "Update material catalog item", "module": "materials"},
    {"code": "materials.seed", "name": "Seed default materials", "module": "materials"},

    # =====================================================
    # MATERIAL RECEIPTS
    # =====================================================
    {"code": "materials.receipts.view", "name": "View material receipts", "module": "materials"},
    {"code": "materials.receipts.create", "name": "Create material receipt", "module": "materials"},
    {"code": "materials.receipts.approve", "name": "Approve/reject material receipt", "module": "materials"},

    # =====================================================
    # MATERIAL REQUISITIONS
    # =====================================================
    {"code": "materials.requisitions.view", "name": "View material requisitions", "module": "materials"},
    {"code": "materials.requisitions.create", "name": "Create material requisition", "module": "materials"},
    {"code": "materials.requisitions.approve", "name": "Approve/reject material requisition", "module": "materials"},

    # =====================================================
    # PARTIES
    # =====================================================
    {"code": "parties.view", "name": "View parties", "module": "parties"},
    {"code": "parties.create", "name": "Create parties", "module": "parties"},
    {"code": "parties.update", "name": "Update parties", "module": "parties"},

    # =====================================================
    # LOANS
    # =====================================================
    {"code": "loans.view", "name": "View loans", "module": "loans"},
    {"code": "loans.create", "name": "Create loan/borrow-lend entry", "module": "loans"},

    # =====================================================
    # REPAYMENTS
    # =====================================================
    {"code": "repayments.view", "name": "View repayments", "module": "repayments"},
    {"code": "repayments.create", "name": "Create repayment entry", "module": "repayments"},
]


def get_all_codes():
    return [item["code"] for item in ALL_PERMISSION_DEFINITIONS]


def only_existing(codes):
    existing = set(get_all_codes())
    return [code for code in codes if code in existing]


ALL_CODES = get_all_codes()


DEFAULT_ROLE_PERMISSIONS = {
    # CEO / OWNER
    "CEO": ALL_CODES,

    # MANAGER
    "Manager": [
        code for code in ALL_CODES
        if code not in {
            "roles.delete",
            "permissions.delete",
        }
    ],

    # FINANCE OFFICER
    "Finance Officer": only_existing([
        "dashboard.view",
        "profile.change_password",

        "money.in.create",
        "money.in.view",
        "money.in.update",
        "money.in.delete",

        "money.out.create",
        "money.out.view",
        "money.out.update",
        "money.out.delete",

        "salary.create",
        "salary.view",
        "salary.update",
        "salary.delete",

        "money.request.create",
        "money.request.view",
        "money.request.my",
        "money.request.update",
        "money.request.delete",
        "money.request.manage",

        "purchases.view",
        "purchases.pay",
        "purchases.cancel",
        "purchases.print",
        "purchases.reports.view",
        "purchases.reports.export",

        "orders.view",
        "orders.pay",
        "orders.cancel_paid",
        "orders.documents.view",

        "sales.reports.view",
        "sales.reports.export",

        "customers.view",

        "parties.view",
        "parties.create",
        "parties.update",

        "loans.view",
        "loans.create",

        "repayments.view",
        "repayments.create",
    ]),

    # COLLECTION OFFICER
    "Collection Officer": only_existing([
        "dashboard.view",
        "profile.change_password",

        "farmers.view",
        "farmers.create",
        "farmers.update",

        "purchases.view",
        "purchases.create",
        "purchases.print",
        "purchases.reports.view",

        "product_buy.view",
        "product_buy.update",
        "product_buy.review",

        "materials.view",
        "materials.receipts.view",
        "materials.receipts.create",
        "materials.requisitions.view",
        "materials.requisitions.create",
    ]),

    # STORE KEEPER
    "Store Keeper": only_existing([
        "dashboard.view",
        "profile.change_password",

        "stock.add",
        "stock.remove",
        "stock.view",
        "stock.update",
        "stock.view_additions",
        "stock.view_removals",

        "products.view",
        "products.create",
        "products.update",
        "products.additions.view",
        "products.additions.create",

        "materials.view",
        "materials.create",
        "materials.update",
        "materials.seed",
        "materials.receipts.view",
        "materials.receipts.create",
        "materials.receipts.approve",
        "materials.requisitions.view",
        "materials.requisitions.create",
        "materials.requisitions.approve",

        "assets.view",
        "assets.create",
        "assets.update",
        "assets.remove",
        "assets.view_removed",

        "labels.create",
        "labels.view",
        "labels.delete",
    ]),

    # MARKETING OFFICER
    "Marketing Officer": only_existing([
        "dashboard.view",
        "profile.change_password",

        "customers.view",
        "customers.create",
        "customers.update",

        "orders.view",
        "orders.create",
        "orders.documents.view",

        "products.view",
        "sales.reports.view",

        "labels.view",
    ]),

    # FACTORY MANAGER
    "Factory Manager": only_existing([
        "dashboard.view",
        "profile.change_password",

        "stock.add",
        "stock.remove",
        "stock.view",
        "stock.update",
        "stock.view_additions",
        "stock.view_removals",

        "products.view",
        "products.create",
        "products.update",
        "products.additions.view",
        "products.additions.create",
        "products.additions.approve",
        "products.additions.delete",

        "materials.view",
        "materials.create",
        "materials.update",
        "materials.receipts.view",
        "materials.receipts.create",
        "materials.receipts.approve",
        "materials.requisitions.view",
        "materials.requisitions.create",
        "materials.requisitions.approve",

        "products_legacy.view",
        "products_legacy.create",
        "products_legacy.update",
        "products_legacy.review",

        "materials_legacy.view",
        "materials_legacy.create",
        "materials_legacy.update",
        "materials_legacy.review",
    ]),

    # BEE KEEPER
    "Bee Keeper": only_existing([
        "dashboard.view",
        "profile.change_password",

        "farmers.view",
        "farmers.create",
        "farmers.update",

        "product_buy.view",
        "product_buy.update",
        "product_buy.review",

        "purchases.view",
        "purchases.create",
        "purchases.print",
    ]),

    # VENDORS
    "Vendors": only_existing([
        "dashboard.view",
        "profile.change_password",

        "product_buy.view",
        "product_buy.update",

        "products.view",
        "materials.view",

        "money.request.create",
        "money.request.my",
    ]),

    # CUSTOMER
    "Customer": only_existing([
        "dashboard.view",
        "profile.change_password",

        "products.view",
        "orders.view",
        "orders.documents.view",

        "money.request.create",
        "money.request.my",
    ]),
}


ROLE_DESCRIPTIONS = {
    "CEO": "Full system access. This role can manage all modules, roles and permissions.",
    "Manager": "General management access with broad operational permissions.",
    "Finance Officer": "Handles money, salary, reports, purchases payment, sales and finance records.",
    "Collection Officer": "Handles farmers, purchases collection and related field operations.",
    "Store Keeper": "Handles stock, products, materials, labels and store assets.",
    "Marketing Officer": "Handles customers, orders, sales and product visibility.",
    "Factory Manager": "Handles factory stock, production products, materials and approvals.",
    "Bee Keeper": "Handles farmers, beekeeping collection and farmer product submissions.",
    "Vendors": "Vendor access for vendor-related system actions.",
    "Customer": "Customer access for limited order/product visibility.",
}


class Command(BaseCommand):
    help = "Seed AppPermission and Role records based on current views.py permission codes."

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset-role-perms",
            action="store_true",
            help="Reset role permissions to the defaults defined in this seed command.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        reset_role_perms = options["reset_role_perms"]

        created_permissions = 0
        updated_permissions = 0
        permission_objects = {}

        self.stdout.write(self.style.WARNING("Seeding permissions..."))

        for index, data in enumerate(ALL_PERMISSION_DEFINITIONS, start=1):
            permission, created = AppPermission.objects.update_or_create(
                code=data["code"],
                defaults={
                    "name": data.get("name", data["code"]),
                    "module": data.get("module", "general"),
                    "description": data.get("description", ""),
                    "is_active": data.get("is_active", True),
                    "sort_order": data.get("sort_order", index),
                },
            )

            permission_objects[data["code"]] = permission

            if created:
                created_permissions += 1
            else:
                updated_permissions += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Permissions done. Created: {created_permissions}, Updated: {updated_permissions}"
            )
        )

        created_roles = 0
        updated_roles = 0

        self.stdout.write(self.style.WARNING("Seeding roles/designations..."))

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

            valid_permissions = []
            missing_codes = []

            for code in permission_codes:
                permission = permission_objects.get(code)
                if permission:
                    valid_permissions.append(permission)
                else:
                    missing_codes.append(code)

            if created or reset_role_perms:
                role.permissions.set(valid_permissions)

            if missing_codes:
                self.stdout.write(
                    self.style.WARNING(
                        f"Role '{role_name}' has missing permission codes: {', '.join(missing_codes)}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Roles done. Created: {created_roles}, Updated: {updated_roles}"
            )
        )

        self.stdout.write(self.style.SUCCESS("Access seed completed successfully."))
        self.stdout.write("")
        self.stdout.write(self.style.WARNING("Commands:"))
        self.stdout.write("python manage.py seed_access")
        self.stdout.write("python manage.py seed_access --reset-role-perms")