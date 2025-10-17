from rolepermissions.roles import AbstractUserRole
from .permissions import Permissions


class Host(AbstractUserRole):
    available_permissions = {
        Permissions.LOGIN: True,
        Permissions.VIEW_OPEN_TABLES: True,
        Permissions.MARK_TABLE_STATUS: True,
        #Permissions.MANAGE_WAITLIST: True,
    }
    description = "Host role with table management permissions"
    display_name = "Host"


class Waiter(AbstractUserRole):
    available_permissions = {
        **Host.available_permissions,    # waiter can do host tasks too
        Permissions.TAKE_ORDER: True,
        Permissions.MODIFY_ORDER: True,
        Permissions.ADD_ORDERS_AFTER_INITIAL: True,
        Permissions.TRACK_DRINKS_REFILLS: True,
        Permissions.TAKE_PAYMENT: True,
    }
    description = "Waiter role with order and payment permissions"
    display_name = "Waiter"


class Chef(AbstractUserRole):
    available_permissions = {
        Permissions.LOGIN: True,
        Permissions.SEE_KITCHEN_ORDERS: True,
        Permissions.PRIORITIZE_ORDERS: True,
        Permissions.MARK_IN_PROGRESS: True,
        Permissions.MARK_DONE: True,
    }
    description = "Chef role with kitchen permissions"
    display_name = "Chef"


class Manager(AbstractUserRole):
    available_permissions = {
        **Waiter.available_permissions,  # inherits waiter powers
        **Chef.available_permissions,    # inherits chef powers
        Permissions.ASSIGN_TABLES_TO_WAITERS: True,
        Permissions.ADD_REMOVE_WORKERS: True,
        Permissions.MODIFY_MENU: True,
        Permissions.APPROVE_PRICE_CHANGE: True,
        Permissions.VIEW_DASHBOARD: True,
        Permissions.CREATE_ACCOUNT: True,
    }
    description = "Manager with elevated permissions"
    display_name = "Manager"


class Owner(AbstractUserRole):
    available_permissions = {
        **Manager.available_permissions,  # inherits manager powers
        Permissions.ADD_REMOVE_MANAGERS: True,
        Permissions.VIEW_REPORTS: True,
    }
    description = "Owner with all permissions"
    display_name = "Owner"


class Admin(AbstractUserRole):
    available_permissions = {
        **Owner.available_permissions,    # inherits owner powers
        Permissions.SERVER_MAINTENANCE: True,
    }
    description = "Admin with all permissions"
    display_name = "Admin"