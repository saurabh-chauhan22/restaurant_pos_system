class Permissions:
    # Common
    LOGIN = "login"

    # Tables
    VIEW_OPEN_TABLES = "view_open_tables"
    MARK_TABLE_STATUS = "mark_table_status"
    #MANAGE_WAITLIST = "manage_waitlist"

    # Orders
    TAKE_ORDER = "take_order"
    MODIFY_ORDER = "modify_order"
    ADD_ORDERS_AFTER_INITIAL = "add_orders_after_initial"
    TRACK_DRINKS_REFILLS = "track_drinks_refills"
    TAKE_PAYMENT = "take_payment"

    # Kitchen (Chef)
    SEE_KITCHEN_ORDERS = "see_kitchen_orders"
    PRIORITIZE_ORDERS = "prioritize_orders"
    MARK_IN_PROGRESS = "mark_in_progress"
    MARK_DONE = "mark_done"

    # Manager/Owner
    ASSIGN_TABLES_TO_WAITERS = "assign_tables_to_waiters"
    ADD_REMOVE_WORKERS = "add_remove_workers"
    MODIFY_MENU = "modify_menu"
    APPROVE_PRICE_CHANGE = "approve_price_change"
    VIEW_DASHBOARD = "view_dashboard"
    CREATE_ACCOUNT = "create_account"

    # Owner
    ADD_REMOVE_MANAGERS = "add_remove_managers"
    VIEW_REPORTS = "view_reports"

    # Admin
    SERVER_MAINTENANCE = "server_maintenance"
