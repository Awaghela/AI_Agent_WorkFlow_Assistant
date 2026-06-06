from app.database import clear_seed_data, insert_dependencies, insert_documents

DOCUMENTS = [
    {
        "title": "orders_raw workflow documentation",
        "doc_type": "workflow_doc",
        "content": "orders_raw ingests ecommerce order events from Kafka into the warehouse every hour. Required fields are order_id, user_id, order_timestamp, order_total, status, and region. Downstream consumers include customer_metrics, daily_revenue, and marketing_attribution.",
    },
    {
        "title": "payments_daily workflow documentation",
        "doc_type": "workflow_doc",
        "content": "payments_daily aggregates payment gateway records by day and payment method. It depends on payment_events_raw and is used by customer_metrics and daily_revenue. The workflow validates payment_id uniqueness and reconciles payment totals against gateway summaries.",
    },
    {
        "title": "users_cleaned workflow documentation",
        "doc_type": "workflow_doc",
        "content": "users_cleaned standardizes user profile data, removes duplicate users, and normalizes signup dates. It is an upstream dependency for customer_metrics and churn_model_features.",
    },
    {
        "title": "customer_metrics workflow documentation",
        "doc_type": "workflow_doc",
        "content": "customer_metrics calculates customer-level KPIs including total spend, order count, refund rate, last purchase date, and customer lifetime value. It depends on orders_raw, users_cleaned, and payments_daily.",
    },
    {
        "title": "daily_revenue workflow documentation",
        "doc_type": "workflow_doc",
        "content": "daily_revenue computes net revenue by date, region, and payment method. It depends on orders_raw and payments_daily. Business dashboards depend on this workflow before the 8 AM reporting refresh.",
    },
    {
        "title": "churn_model_features workflow documentation",
        "doc_type": "workflow_doc",
        "content": "churn_model_features builds ML features for churn prediction. It depends on customer_metrics, users_cleaned, and support_tickets. Feature freshness should be below 24 hours.",
    },
    {
        "title": "marketing_attribution workflow documentation",
        "doc_type": "workflow_doc",
        "content": "marketing_attribution joins campaign clicks with orders_raw to estimate campaign-driven revenue. It depends on campaign_clicks and orders_raw.",
    },
    {
        "title": "inventory_forecast workflow documentation",
        "doc_type": "workflow_doc",
        "content": "inventory_forecast predicts stock needs using inventory_snapshots, orders_raw, and supplier_lead_times. It runs daily after orders_raw completes.",
    },
    {
        "title": "customer_metrics latest failure log",
        "doc_type": "pipeline_log",
        "content": "2026-06-03 02:14:21 ERROR customer_metrics failed during transform step. Column order_id not found in upstream table orders_raw. Schema version changed from v12 to v13. Last successful run was 2026-06-02 02:11:03.",
    },
    {
        "title": "orders_raw schema migration log",
        "doc_type": "pipeline_log",
        "content": "2026-06-03 01:42:10 WARN orders_raw deployed schema v13. Field order_id was renamed to id by ingestion job ecommerce_orders_ingestor. Backward compatibility view was not refreshed.",
    },
    {
        "title": "daily_revenue downstream warning log",
        "doc_type": "pipeline_log",
        "content": "2026-06-03 03:05:44 WARN daily_revenue completed with stale input. orders_raw freshness check failed but workflow used previous successful partition due to fallback mode.",
    },
    {
        "title": "payments_daily duplicate payment issue",
        "doc_type": "pipeline_log",
        "content": "2026-06-02 04:23:12 ERROR payments_daily validation failed. Duplicate payment_id values detected for gateway stripe in partition 2026-06-01. Workflow stopped before publishing final table.",
    },
    {
        "title": "churn_model_features upstream failure log",
        "doc_type": "pipeline_log",
        "content": "2026-06-03 05:12:11 ERROR churn_model_features failed because upstream customer_metrics was unavailable. Feature generation skipped to prevent stale model inputs.",
    },
    {
        "title": "Incident INC-102 schema mismatch",
        "doc_type": "incident",
        "content": "INC-102: customer_metrics failed due to upstream schema mismatch in orders_raw. Root cause was an ingestion change that renamed order_id to id without downstream migration. Fix was to add a compatibility alias and deploy schema contract checks.",
    },
    {
        "title": "Incident INC-088 duplicate payments",
        "doc_type": "incident",
        "content": "INC-088: payments_daily failed because payment gateway retry events created duplicate payment_id records. Fix was deduplication by payment_id and latest event timestamp before aggregation.",
    },
    {
        "title": "Incident INC-076 stale revenue dashboard",
        "doc_type": "incident",
        "content": "INC-076: daily_revenue published stale results after orders_raw arrived late. Fix was to block publish when upstream freshness exceeds threshold and notify dashboard owners.",
    },
    {
        "title": "Validation rules for orders_raw",
        "doc_type": "validation_rule",
        "content": "orders_raw must contain non-null order_id, user_id, order_timestamp, and order_total. Row count should not drop more than 25 percent compared with the previous successful partition. Schema changes require compatibility aliases.",
    },
    {
        "title": "Validation rules for customer_metrics",
        "doc_type": "validation_rule",
        "content": "customer_metrics must have one row per user_id, non-null total_spend, non-negative order_count, and last_purchase_date not later than the pipeline run date. Row count should not drop more than 20 percent.",
    },
    {
        "title": "Validation rules for daily_revenue",
        "doc_type": "validation_rule",
        "content": "daily_revenue must reconcile net revenue with payments_daily within 0.5 percent. Required dimensions are revenue_date, region, and payment_method. Null revenue_date values are not allowed.",
    },
]

DEPENDENCIES = [
    {"workflow_name": "customer_metrics", "upstream_name": "orders_raw"},
    {"workflow_name": "customer_metrics", "upstream_name": "users_cleaned"},
    {"workflow_name": "customer_metrics", "upstream_name": "payments_daily"},
    {"workflow_name": "daily_revenue", "upstream_name": "orders_raw"},
    {"workflow_name": "daily_revenue", "upstream_name": "payments_daily"},
    {"workflow_name": "churn_model_features", "upstream_name": "customer_metrics"},
    {"workflow_name": "churn_model_features", "upstream_name": "users_cleaned"},
    {"workflow_name": "churn_model_features", "upstream_name": "support_tickets"},
    {"workflow_name": "marketing_attribution", "upstream_name": "orders_raw"},
    {"workflow_name": "marketing_attribution", "upstream_name": "campaign_clicks"},
    {"workflow_name": "inventory_forecast", "upstream_name": "orders_raw"},
    {"workflow_name": "inventory_forecast", "upstream_name": "inventory_snapshots"},
    {"workflow_name": "inventory_forecast", "upstream_name": "supplier_lead_times"},
]


def seed_database() -> None:
    clear_seed_data()
    insert_documents(DOCUMENTS)
    insert_dependencies(DEPENDENCIES)
