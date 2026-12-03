-- macros/generate_date_range.sql
-- Jinja macro to dynamically generate a date series for backfills (DuckDB dialect)

{% macro generate_date_range(start_date, end_date) %}
    SELECT CAST(d AS DATE) AS date_day
    FROM range(
        DATE '{{ start_date }}',
        DATE '{{ end_date }}' + INTERVAL 1 DAY,
        INTERVAL 1 DAY
    ) AS t(d)
{% endmacro %}
