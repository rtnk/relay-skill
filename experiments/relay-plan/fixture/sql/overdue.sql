SELECT number, customer, currency, total - paid AS missing
FROM invoices
WHERE due < :day AND total - paid > 0.005
ORDER BY due, number
