-- Income by day and account. Ask it of ofmanager.db, which python/sync.py makes.
select date(sold_at) as day, account_id, sum(net_cents) / 100.0 as net
from sales
where status in ('done', 'loading') and not deleted
  and kind <> 'chargeback'
group by day, account_id
order by day desc;
