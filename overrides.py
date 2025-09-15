# overrides.py
# Map (table_name, column_name) -> (parent_table_name, parent_column_name)
# Use the exact table and column names as in your DB.

OVERRIDE_PARENT = {
    # Example: user_details_dimension.default_group_id should reference group_details_dimension.group_id
    ("user_details_dimension", "default_group_id"): ("group_details_dimension", "group_id"),

    # host_name in a fact table should be chosen from host_details_dimension.host_name (if no FK exists)
    ("process_fact_table", "host_name"): ("host_details_dimension", "host_name"),
    ("license_fact_table", "host_name"): ("host_details_dimension", "host_name"),

    # If usage_id should pick values from license_transaction or office_time_calculation, pick one
    # Example: token_based_user_fact_table.usage_id → pick from license_transaction.usage_id
    ("token_based_user_fact_table", "usage_id"): ("license_transaction", "usage_id"),

    # Add other custom mappings here as needed
}

def get_override_parent(table_name, column_name):
    return OVERRIDE_PARENT.get((table_name, column_name))
