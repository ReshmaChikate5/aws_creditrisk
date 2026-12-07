-- 1. Class balance

select target, count(*) as applicants, count(*)*1.0/sum(count(*)) over () as share
from application_train group by target;

--2. Default rate by income type (which segments are riskier?)
select name_income_type, count(*) as n, avg(target) as default_rate
from application_train group by 1 order by n desc;

--3. How many applicants have bureau history and how many have none?
select count(distinct a.sk_id_curr) as applicants,
 count(distinct b.sk_id_curr) as with_bureau
 from application_train a left join bureau b on a.sk_id_curr=b.sk_id_curr;

--4. Rows per applicant in each history table
select count(*)*1.0/count(distinct sk_id_curr) as rows_per_applicant
from installments_payments;