"""
Database information and helper functions.

Contains information about available tables and helpful queries.
"""

# Available tables in the Sample database
AVAILABLE_TABLES = [
    "blueprint_integrity_report",
    "core_diagnostics_log",
    "di_file_registry",
    "override_protocol_matrix",
    "power_subsystems_map",
    "security_event_archive",
    "system_config_index"
]

# Example queries for each table (for hints/help)
TABLE_EXAMPLES = {
    "blueprint_integrity_report": "SELECT * FROM blueprint_integrity_report LIMIT 10;",
    "core_diagnostics_log": "SELECT * FROM core_diagnostics_log ORDER BY id DESC LIMIT 10;",
    "di_file_registry": "SELECT * FROM di_file_registry LIMIT 10;",
    "override_protocol_matrix": "SELECT * FROM override_protocol_matrix LIMIT 10;",
    "power_subsystems_map": "SELECT * FROM power_subsystems_map LIMIT 10;",
    "security_event_archive": "SELECT * FROM security_event_archive ORDER BY id DESC LIMIT 10;",
    "system_config_index": "SELECT * FROM system_config_index LIMIT 10;"
}


def get_table_list_markdown() -> str:
    """Get formatted markdown list of available tables."""
    return "\n".join([f"- `{table}`" for table in AVAILABLE_TABLES])


def get_table_examples_markdown() -> str:
    """Get formatted markdown with example queries."""
    examples = []
    for table, query in TABLE_EXAMPLES.items():
        examples.append(f"**{table}:**\n```sql\n{query}\n```")
    return "\n\n".join(examples)

