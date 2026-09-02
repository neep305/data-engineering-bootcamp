-- macros/generate_date_range.sql
-- Jinja macro to dynamically generate date series for backfills

{% macro generate_date_range(start_date, end_date) %}
    SELECT date('{{ start_date }}', '+' || seq || ' days') AS date_day
    FROM (
        WITH RECURSIVE cnt(seq) AS (
            SELECT 0
            UNION ALL
            SELECT seq + 1 FROM cnt WHERE seq < (julianday('{{ end_date }}') - julianday('{{ start_date }}'))
        )
        SELECT seq FROM cnt
    )
{% endmacro %}
