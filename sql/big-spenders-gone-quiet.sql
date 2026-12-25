-- Big spenders who went quiet for 30 days. Ask it of ofmanager.db, which python/sync.py makes.
select fan_id, max(fan_name) as name, sum(net_cents) / 100.0 as spent,
  max(sold_at) as last_purchase
from sales
where status in ('done', 'loading') and not deleted
  and kind <> 'chargeback' and fan_id is not null
group by fan_id
having spent > 500 and last_purchase < date('now', '-30 days')
order by spent desc;
