{#
  Small home-made generic tests, so the project needs no packages (works offline).
  A test passes when its query returns zero rows.
  dbt_utils has richer versions (accepted_range, unique_combination_of_columns)
  if you later want `dbt deps`.
#}

{% test value_between(model, column_name, min_value, max_value) %}
select {{ column_name }}
from {{ model }}
where {{ column_name }} < {{ min_value }} or {{ column_name }} > {{ max_value }}
{% endtest %}


{% test unique_combination(model, columns) %}
select {{ columns | join(', ') }}, count(*) as n
from {{ model }}
group by {{ columns | join(', ') }}
having count(*) > 1
{% endtest %}


{# Fails on an empty model: stubs return zero rows until they are written. #}
{% test not_empty(model) %}
select 'model has no rows' as problem
where (select count(*) from {{ model }}) = 0
{% endtest %}
