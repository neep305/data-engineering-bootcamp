-- Week 01 Exercise 1 정답: 카테고리별 매출 상위 2개 상품 (Top-N per group)
-- 핵심: 윈도우 함수 결과는 같은 SELECT의 WHERE에서 바로 쓸 수 없으므로 CTE로 감싼 뒤 필터링합니다.
WITH ranked_products AS (
    SELECT
        category,
        product_name,
        sales_amount,
        ROW_NUMBER() OVER (PARTITION BY category ORDER BY sales_amount DESC, product_name) AS ranking
    FROM products
)
SELECT category, product_name, sales_amount, ranking
FROM ranked_products
WHERE ranking <= 2
ORDER BY category, ranking;
