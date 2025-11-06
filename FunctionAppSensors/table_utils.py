from azure.data.tables import TableServiceClient, UpdateMode

def update_table(table_conn, table_name, entity):
    client = TableServiceClient.from_connection_string(table_conn)
    table_client = client.get_table_client(table_name)
    table_client.upsert_entity(mode=UpdateMode.MERGE, entity=entity)

def get_latest_feature(table_conn_str, table_name, location, feature_name):
    service_client = TableServiceClient.from_connection_string(table_conn_str)
    table_client = service_client.get_table_client(table_name)

    # Filter: PartitionKey and feature is not null/empty
    filter_str = f"PartitionKey eq '{location}' and {feature_name} ne ''"

    # Query and order by RowKey DESC (ISO + random makes RowKey unique per second)
    entities = table_client.query_entities(query_filter=filter_str)
    # Sorted by RowKey descending (most recent first) — string sort
    sorted_entities = sorted(entities, key=lambda e: e["RowKey"], reverse=True)

    for entity in sorted_entities:
        value = entity.get(feature_name, None)
        if value not in [None, '', 'null']:
            return value
    return None

