truncate users, categories, transactions restart identity cascade;

insert into users (email, password_hash) values
    ('alice@x.com', 'fakehash_alice'),
    ('bob@x.com',   'fakehash_bob');

insert into categories (user_id, name, type) values
    ((select id from users where email = 'alice@x.com'), 'Food',   'expense'),
    ((select id from users where email = 'alice@x.com'), 'Salary', 'income'),
    ((select id from users where email = 'alice@x.com'), 'Gifts',  'expense'),
    ((select id from users where email = 'bob@x.com'),   'Food',   'expense'),
    ((select id from users where email = 'bob@x.com'),   'Salary', 'income');

\echo 'EXPECT: 2 users, 5 categories (Bob also has Food: same name, different user is allowed)'
select count(*) as users_count from users;
select u.email, c.name, c.type
from categories c join users u on u.id = c.user_id
order by u.email, c.name;


-- =====================================================================
\echo
\echo '=== USERS ==='
-- =====================================================================

\echo 'U1 EXPECT: ERROR, duplicate email in different letter case (unique index on lower(email))'
insert into users (email, password_hash) values ('ALICE@x.com', 'h');

\echo 'U2 EXPECT: ERROR, blank email (empty string)'
insert into users (email, password_hash) values ('', 'h');

\echo 'U3 EXPECT: ERROR, blank email (only spaces)'
insert into users (email, password_hash) values ('   ', 'h');

\echo 'U4 EXPECT: ERROR, email with a leading space'
insert into users (email, password_hash) values (' carol@x.com', 'h');

\echo 'U5 EXPECT: ERROR, NULL email (not-null)'
insert into users (email, password_hash) values (null, 'h');

\echo 'U6 EXPECT: ERROR, empty password_hash'
insert into users (email, password_hash) values ('dave@x.com', '');


-- =====================================================================
\echo
\echo '=== CATEGORIES ==='
-- =====================================================================

\echo 'C1 EXPECT: ERROR, Alice already has Food as an expense'
insert into categories (user_id, name, type)
values ((select id from users where email = 'alice@x.com'), 'Food', 'expense');

\echo 'C2 EXPECT: OK, same name but different type is allowed'
insert into categories (user_id, name, type)
values ((select id from users where email = 'alice@x.com'), 'Food', 'income');

\echo 'C3 EXPECT: ERROR, type is not income or expense'
insert into categories (user_id, name, type)
values ((select id from users where email = 'alice@x.com'), 'Savings', 'saving');

\echo 'C4 EXPECT: ERROR, blank name'
insert into categories (user_id, name, type)
values ((select id from users where email = 'alice@x.com'), '   ', 'expense');

\echo 'C5 EXPECT: ERROR, user 99999 does not exist (foreign key)'
insert into categories (user_id, name, type) values (99999, 'Ghost', 'expense');

\echo 'C6 EXPECT: ERROR, NULL name (not-null)'
insert into categories (user_id, name, type)
values ((select id from users where email = 'alice@x.com'), null, 'expense');


-- =====================================================================
\echo
\echo '=== TRANSACTIONS: valid inserts ==='
-- =====================================================================

\echo 'T1 EXPECT: OK, Alice lunch, expense on her Food (expense) category'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    'Lunch', 250.00, 'expense', '2026-12-03');

\echo 'T2 EXPECT: OK, Alice salary, income on her Salary (income) category'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Salary' and type = 'income'),
    'December salary', 50000.00, 'income', '2026-12-01');

\echo 'T3 EXPECT: OK, amount with 3 decimals is rounded to 2 (10.005 becomes 10.01)'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    'Rounding test', 10.005, 'expense', '2026-12-04');


-- =====================================================================
\echo
\echo '=== TRANSACTIONS: the composite foreign key (the important ones) ==='
-- =====================================================================

\echo 'T4 EXPECT: ERROR (transactions_category_fk), Bob using ALICE''s Food category'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'bob@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    'Stolen category', 100.00, 'expense', '2026-12-03');

\echo 'T5 EXPECT: ERROR (transactions_category_fk), expense transaction on an INCOME category'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Salary' and type = 'income'),
    'Wrong type', 100.00, 'expense', '2026-12-03');

\echo 'T6 EXPECT: ERROR (transactions_category_fk), category id that does not exist'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    99999, 'No such category', 100.00, 'expense', '2026-12-03');


-- =====================================================================
\echo
\echo '=== TRANSACTIONS: column rules ==='
-- =====================================================================

\echo 'T7 EXPECT: ERROR, amount 0 (must be above 0)'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    'Zero', 0, 'expense', '2026-12-03');

\echo 'T8 EXPECT: ERROR, negative amount'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    'Negative', -50, 'expense', '2026-12-03');

\echo 'T9 EXPECT: ERROR, blank title'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    '   ', 10, 'expense', '2026-12-03');

\echo 'T10 EXPECT: ERROR, NULL amount (not-null)'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    'Null amount', null, 'expense', '2026-12-03');

\echo 'T11 EXPECT: ERROR, numeric overflow (NUMERIC(12,2) holds at most 10 digits before the point)'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    'Too big', 99999999999.99, 'expense', '2026-12-03');

\echo 'T12 EXPECT: ERROR, type is not income or expense'
insert into transactions (user_id, category_id, title, amount, type, transaction_date)
values (
    (select id from users where email = 'alice@x.com'),
    (select id from categories
       where user_id = (select id from users where email = 'alice@x.com')
         and name = 'Food' and type = 'expense'),
    'Bad type', 10, 'transfer', '2026-12-03');


-- =====================================================================
\echo
\echo '=== DELETE BEHAVIOUR ==='
-- =====================================================================

\echo 'D1 EXPECT: ERROR, cannot delete a category that still has transactions (NO ACTION)'
delete from categories
where user_id = (select id from users where email = 'alice@x.com')
  and name = 'Food' and type = 'expense';

\echo 'D2 EXPECT: OK, a category with no transactions (Gifts) can be deleted'
delete from categories
where user_id = (select id from users where email = 'alice@x.com')
  and name = 'Gifts' and type = 'expense';

\echo 'D3 inside a transaction: delete Alice, see everything cascade, then ROLLBACK to undo'
begin;
delete from users where email = 'alice@x.com';
\echo 'EXPECT inside the transaction: Alice has 0 categories and 0 transactions'
select
    (select count(*) from categories)  as categories_left,
    (select count(*) from transactions) as transactions_left;
rollback;
\echo 'EXPECT after ROLLBACK: Alice and her rows are back (3 transactions)'
select
    (select count(*) from users)        as users_left,
    (select count(*) from categories)   as categories_left,
    (select count(*) from transactions) as transactions_left;


-- =====================================================================
\echo
\echo '=== FINAL STATE ==='
-- =====================================================================
\echo 'EXPECT: 3 transactions (T1, T2, T3), 4 categories (Gifts deleted, Food income added)'
select t.id, u.email, c.name as category, t.title, t.amount, t.type, t.transaction_date
from transactions t
join users u      on u.id = t.user_id
join categories c on c.id = t.category_id
order by t.id;

\echo
\echo 'Indexes on transactions:'
\d transactions